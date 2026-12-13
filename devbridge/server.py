
import os
import re

from dotenv import load_dotenv
from mcp.server import MCPServer

from devbridge.github_client import GitHubClient, GitHubAPIError


# Load environment variables from .env
load_dotenv()

# Create the MCP server
mcp = MCPServer(
    "DevBridge",
    version="0.1.0",
    instructions="An AI developer assistant that interacts with GitHub."
)


def get_github_client():
    """Create a GitHub client using the configured token."""
    token = os.getenv("GITHUB_TOKEN")

    if not token:
        raise ValueError(
            "GITHUB_TOKEN is missing. Add it to your .env file."
        )

    return GitHubClient(token)


def validate_name(value: str, field: str) -> str:
    """Validate GitHub owner and repository names."""
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", value):
        raise ValueError(f"Invalid GitHub {field} name.")

    return value


def validate_limit(limit: int) -> int:
    """Keep API result limits between 1 and 100."""
    if not 1 <= limit <= 100:
        raise ValueError("Limit must be between 1 and 100.")

    return limit


@mcp.tool()
def server_status() -> dict:
    """Check whether the DevBridge MCP server is running."""
    return {
        "name": "DevBridge",
        "status": "ok",
        "version": "0.1.0"
    }


@mcp.tool()
async def get_github_user() -> dict:
    """Get information about the authenticated GitHub user."""
    client = get_github_client()
    user = await client.get("/user")

    return {
        "username": user["login"],
        "name": user.get("name"),
        "public_repositories": user["public_repos"],
        "followers": user["followers"],
        "profile_url": user["html_url"]
    }


@mcp.tool()
async def list_repositories(
    limit: int = 10,
    sort: str = "updated"
) -> list:
    """List repositories accessible to the authenticated GitHub user."""
    limit = validate_limit(limit)

    allowed_sorts = {"created", "updated", "pushed", "full_name"}

    if sort not in allowed_sorts:
        raise ValueError(
            "Sort must be created, updated, pushed, or full_name."
        )

    client = get_github_client()

    repositories = await client.get(
        "/user/repos",
        params={
            "per_page": limit,
            "sort": sort,
            "direction": "desc"
        }
    )

    return [
        {
            "name": repo["name"],
            "full_name": repo["full_name"],
            "description": repo.get("description"),
            "language": repo.get("language"),
            "stars": repo["stargazers_count"],
            "url": repo["html_url"]
        }
        for repo in repositories
    ]


@mcp.tool()
async def list_repository_issues(
    owner: str,
    repo: str,
    limit: int = 10,
    state: str = "open"
) -> list:
    """List issues in a GitHub repository, excluding pull requests."""
    owner = validate_name(owner, "owner")
    repo = validate_name(repo, "repository")
    limit = validate_limit(limit)

    if state not in {"open", "closed", "all"}:
        raise ValueError("State must be open, closed, or all.")

    client = get_github_client()

    issues = await client.get(
        f"/repos/{owner}/{repo}/issues",
        params={
            "per_page": limit,
            "state": state
        }
    )

    return [
        {
            "number": issue["number"],
            "title": issue["title"],
            "state": issue["state"],
            "url": issue["html_url"]
        }
        for issue in issues
        if "pull_request" not in issue
    ]


@mcp.tool()
async def list_recent_commits(
    owner: str,
    repo: str,
    limit: int = 10
) -> list:
    """List recent commits in a GitHub repository."""
    owner = validate_name(owner, "owner")
    repo = validate_name(repo, "repository")
    limit = validate_limit(limit)

    client = get_github_client()

    commits = await client.get(
        f"/repos/{owner}/{repo}/commits",
        params={"per_page": limit}
    )

    return [
        {
            "sha": commit["sha"],
            "message": commit["commit"]["message"],
            "author": commit["commit"]["author"]["name"],
            "date": commit["commit"]["author"]["date"],
            "url": commit["html_url"]
        }
        for commit in commits
    ]


@mcp.resource("devbridge://about")
def about_devbridge() -> str:
    """Get information about the DevBridge project."""
    return (
        "DevBridge is an AI-powered developer assistant. "
        "It uses the Model Context Protocol to expose GitHub "
        "operations as tools and resources."
    )


if __name__ == "__main__":
    mcp.run(transport="stdio")
