
import httpx


class GitHubAPIError(Exception):
    """Raised when the GitHub API returns an error."""


class GitHubClient:
    BASE_URL = "https://api.github.com"

    def __init__(self, token: str):
        if not token:
            raise ValueError("GitHub token is missing.")

        self.headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        }

    async def get(self, endpoint: str, params=None):
        """Send an authenticated GET request to GitHub."""

        async with httpx.AsyncClient(timeout=20.0) as client:
            try:
                response = await client.get(
                    f"{self.BASE_URL}{endpoint}",
                    headers=self.headers,
                    params=params,
                )
            except httpx.RequestError as error:
                raise GitHubAPIError(
                    f"Could not connect to GitHub: {error}"
                ) from error

        if response.status_code == 401:
            raise GitHubAPIError("Invalid or expired GitHub token.")

        if response.status_code == 403:
            raise GitHubAPIError(
                "GitHub access denied. Check token permissions or rate limits."
            )

        if response.status_code == 404:
            raise GitHubAPIError("GitHub resource not found or inaccessible.")

        if response.is_error:
            raise GitHubAPIError(
                f"GitHub API error: HTTP {response.status_code}"
            )

        return response.json()

    async def post(self, endpoint: str, data: dict):
        async with httpx.AsyncClient(timeout=20.0) as client:
            try:
                response = await client.post(
                    f"{self.BASE_URL}{endpoint}",
                    headers=self.headers,
                    json=data,
                )
            except httpx.RequestError as error:
                raise GitHubAPIError(
                    f"Could not connect to GitHub: {error}"
                ) from error

        if response.status_code == 401:
            raise GitHubAPIError("Invalid or expired GitHub token.")
        if response.status_code == 403:
            raise GitHubAPIError(
                "GitHub access denied. Check token permissions or rate limits."
            )
        if response.status_code == 404:
            raise GitHubAPIError("GitHub resource not found or inaccessible.")
        if response.is_error:
            raise GitHubAPIError(
                f"GitHub API error: HTTP {response.status_code} - {response.text}"
            )

        return response.json()
