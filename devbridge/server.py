
import os
import re

from dotenv import load_dotenv
from mcp.server import MCPServer

from devbridge.github_client import GitHubClient

load_dotenv()

mcp = MCPServer(
    "DevBridge",
    version="0.1.0",
    instructions="An AI developer assistant that interacts with GitHub."
)


def get_github_client():
    token = os.getenv("GITHUB_TOKEN")
    if not token:
        raise ValueError("GITHUB_TOKEN is missing. Add it to your .env file.")
    return GitHubClient(token)


def validate_name(value: str, field: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", value):
        raise ValueError(f"Invalid GitHub {field} name.")
    return value


def validate_limit(limit: int) -> int:
    if not 1 <= limit <= 100:
        raise ValueError("Limit must be between 1 and 100.")
    return limit


@mcp.tool()
def server_status() -> dict:
    return {"name": "DevBridge", "status": "ok", "version": "0.1.0"}


@mcp.tool()
async def get_github_user() -> dict:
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
async def list_repositories(limit: int = 10, sort: str = "updated") -> list:
    limit = validate_limit(limit)
    allowed_sorts = {"created", "updated", "pushed", "full_name"}
    if sort not in allowed_sorts:
        raise ValueError("Sort must be created, updated, pushed, or full_name.")

    client = get_github_client()
    repositories = await client.get(
        "/user/repos",
        params={"per_page": limit, "sort": sort, "direction": "desc"}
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
    owner: str, repo: str, limit: int = 10, state: str = "open"
) -> list:
    owner = validate_name(owner, "owner")
    repo = validate_name(repo, "repository")
    limit = validate_limit(limit)

    if state not in {"open", "closed", "all"}:
        raise ValueError("State must be open, closed, or all.")

    client = get_github_client()
    issues = await client.get(
        f"/repos/{owner}/{repo}/issues",
        params={"per_page": limit, "state": state}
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
async def create_github_issue(
    owner: str, repo: str, title: str, body: str = ""
) -> dict:
    owner = validate_name(owner, "owner")
    repo = validate_name(repo, "repository")
    title = title.strip()

    if not title:
        raise ValueError("Issue title cannot be empty.")
    if len(title) > 256:
        raise ValueError("Issue title cannot exceed 256 characters.")

    client = get_github_client()
    issue = await client.post(
        f"/repos/{owner}/{repo}/issues",
        data={"title": title, "body": body}
    )

    return {
        "number": issue["number"],
        "title": issue["title"],
        "state": issue["state"],
        "url": issue["html_url"]
    }


@mcp.tool()
async def search_github_issues(
    query: str, limit: int = 10, state: str = "open"
) -> list:
    query = query.strip()
    if not query:
        raise ValueError("Search query cannot be empty.")

    limit = validate_limit(limit)

    if state not in {"open", "closed", "all"}:
        raise ValueError("State must be open, closed, or all.")

    search_query = f"{query} is:issue"
    if state != "all":
        search_query += f" is:{state}"

    client = get_github_client()
    results = await client.get(
        "/search/issues",
        params={
            "q": search_query,
            "per_page": limit,
            "sort": "created",
            "order": "desc"
        }
    )

    return [
        {
            "number": issue["number"],
            "title": issue["title"],
            "state": issue["state"],
            "repository": issue["repository_url"].split("/repos/")[-1],
            "url": issue["html_url"]
        }
        for issue in results["items"]
    ]


@mcp.tool()
async def get_github_issue(
    owner: str, repo: str, issue_number: int
) -> dict:
    """Get detailed information about a specific GitHub issue."""

    owner = validate_name(owner, "owner")
    repo = validate_name(repo, "repository")

    if issue_number < 1:
        raise ValueError("Issue number must be positive.")

    client = get_github_client()
    issue = await client.get(
        f"/repos/{owner}/{repo}/issues/{issue_number}"
    )

    if "pull_request" in issue:
        raise ValueError("The requested item is a pull request, not an issue.")

    return {
        "number": issue["number"],
        "title": issue["title"],
        "body": issue.get("body"),
        "state": issue["state"],
        "author": issue["user"]["login"],
        "created_at": issue["created_at"],
        "updated_at": issue["updated_at"],
        "url": issue["html_url"]
    }


@mcp.tool()
async def list_recent_commits(
    owner: str, repo: str, limit: int = 10
) -> list:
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
            "author": (
                commit["commit"]["author"]["name"]
                if commit["commit"].get("author")
                else "Unknown"
            ),
            "date": (
                commit["commit"]["author"]["date"]
                if commit["commit"].get("author")
                else None
            ),
            "url": commit["html_url"]
        }
        for commit in commits
    ]


@mcp.resource("devbridge://about")
def about_devbridge() -> str:
    return (
        "DevBridge is an AI-powered developer assistant. "
        "It uses the Model Context Protocol to expose GitHub "
        "operations as tools and resources."
    )


if __name__ == "__main__":
    mcp.run(transport="stdio")
