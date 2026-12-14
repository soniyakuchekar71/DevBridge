# DevBridge

**An MCP-powered GitHub developer assistant built with Python.**

DevBridge connects AI applications to GitHub through the Model Context Protocol (MCP). It exposes GitHub operations as tools that MCP-compatible clients can discover and execute.

DevBridge supports local STDIO execution and remote Streamable HTTP deployment on Vercel, protected with API-key authentication.

## Features

- Retrieve authenticated GitHub account information
- List GitHub repositories
- List repository issues
- Create GitHub issues
- Search GitHub issues
- Retrieve detailed issue information
- View recent repository commits
- Check server status
- Support local and remote MCP connections
- Secure remote access using API-key authentication

## Tech Stack

- Python 3.12+
- Model Context Protocol (MCP)
- GitHub REST API
- HTTPX
- Python-dotenv
- Pytest
- Vercel

## Project Structure

```text
DevBridge/
├── devbridge/
│   ├── __init__.py
│   ├── server.py
│   └── github_client.py
├── tests/
│   └── test_server.py
├── index.py
├── .env.example
├── .gitignore
├── pyproject.toml
└── README.md
```

## Available MCP Tools

| Tool | Description |
|---|---|
| `server_status` | Check server status |
| `get_github_user` | Retrieve authenticated GitHub user details |
| `list_repositories` | List GitHub repositories |
| `list_repository_issues` | List issues in a repository |
| `create_github_issue` | Create a new GitHub issue |
| `search_github_issues` | Search GitHub issues |
| `get_github_issue` | Retrieve issue details |
| `list_recent_commits` | Retrieve recent repository commits |

## Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/soniyakuchekar71/DevBridge.git
cd DevBridge
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it using Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install -e ".[dev]"
```

### 4. Configure GitHub authentication

Create a `.env` file inside the `devbridge` directory.

Add your GitHub token:

```env
GITHUB_TOKEN=your_github_token_here
```

Use a GitHub token with the minimum permissions required for your operations.

**Never commit or share your actual token.**

### 5. Run DevBridge locally

```bash
python -m devbridge.server
```

The server uses STDIO transport for local MCP clients.

## MCP Inspector — Local Connection

Start the Inspector:

```bash
npx @modelcontextprotocol/inspector
```

Configure the connection:

- Transport: STDIO
- Command: Path to your virtual environment's Python executable
- Arguments: `-m devbridge.server`
- Working directory: DevBridge project directory

Connect to discover and test the available tools.

## Vercel Deployment — Remote Connection

DevBridge is deployed on Vercel using Streamable HTTP transport.

**Production URL:**

https://dev-bridge-smoky.vercel.app

**MCP endpoint:**

https://dev-bridge-smoky.vercel.app/mcp

### Environment Variables

Configure these environment variables in the Vercel project:

| Variable | Purpose |
|---|---|
| `GITHUB_TOKEN` | Authenticates GitHub API requests |
| `DEVBRIDGE_API_KEY` | Protects the remote MCP endpoint |

Add both variables under Vercel Project Settings → Environment Variables.

Keep these values private. Do not commit them to GitHub.

### Connect using MCP Inspector

1. Open MCP Inspector.
2. Add a new server.
3. Select **Streamable HTTP** as the transport.
4. Enter the MCP endpoint:

   `https://dev-bridge-smoky.vercel.app/mcp`

5. Add the HTTP header:

   - Header name: `Authorization`
   - Header value: `Bearer YOUR_DEVBRIDGE_API_KEY`

6. Connect to the server.
7. Open the Tools tab to discover and execute DevBridge tools.

The remote endpoint requires a valid API key. An unauthenticated browser request returning HTTP 401 is expected behavior.

## Run Tests

Run the automated tests:

```bash
python -m pytest -v
```

## Security

- GitHub credentials are stored in environment variables.
- `.env` files are excluded from Git.
- Remote MCP requests require API-key authentication.
- API-key comparison uses constant-time comparison.
- DNS rebinding protection is configured for the HTTP transport.
- Input validation is applied to repository names and request limits.
- GitHub API errors are handled by the client.

## Future Improvements

- Pull request management
- Repository creation
- Commit analysis
- Expanded automated test coverage
- Additional GitHub workflow integrations

## Author

**Soniya Kuchekar**

GitHub: [@soniyakuchekar71](https://github.com/soniyakuchekar71)

Repository: [DevBridge](https://github.com/soniyakuchekar71/DevBridge)
