

\# DevBridge



\*\*An MCP-powered GitHub developer assistant built with Python.\*\*



DevBridge connects AI applications to GitHub through the Model Context Protocol (MCP). It exposes GitHub operations as tools that an MCP-compatible client can discover and execute.



\## Features



\- GitHub account information

\- List your repositories

\- List repository issues

\- Create GitHub issues

\- Search GitHub issues

\- Retrieve detailed issue information

\- View recent repository commits

\- Server status resource



\## Tech Stack



\- Python 3.12+

\- Model Context Protocol (MCP)

\- GitHub REST API

\- HTTPX

\- Python-dotenv

\- Pytest



\## Project Structure



```text

DevBridge/

├── devbridge/

│   ├── \_\_init\_\_.py

│   ├── server.py

│   ├── github\_client.py

│   └── .env.example

├── tests/

│   └── test\_server.py

├── .gitignore

├── pyproject.toml

└── README.md

```



\## Setup



\### 1. Clone the repository



```bash

git clone https://github.com/soniyakuchekar71/DevBridge.git

cd DevBridge

```



\### 2. Create a virtual environment



```bash

python -m venv .venv

```



Activate it:



Windows PowerShell:



```powershell

.venv\\Scripts\\Activate.ps1

```



\### 3. Install dependencies



```bash

python -m pip install -e ".\[dev]"

```



\### 4. Configure GitHub authentication



Create a `.env` file inside the `devbridge` directory.



Add:



```env

GITHUB\_TOKEN=your\_github\_token\_here

```



Generate a GitHub token with the minimum permissions required for the operations you want to perform.



Never commit or share your actual token.



\### 5. Run DevBridge



```bash

python -m devbridge.server

```



The server uses STDIO transport for MCP clients.



\## Available MCP Tools



| Tool | Description |

|---|---|

| `server\_status` | Check server status |

| `get\_github\_user` | Retrieve authenticated GitHub user details |

| `list\_repositories` | List GitHub repositories |

| `list\_repository\_issues` | List issues in a repository |

| `create\_github\_issue` | Create a new issue |

| `search\_github\_issues` | Search issues by keyword and state |

| `get\_github\_issue` | Retrieve issue details |

| `list\_recent\_commits` | Retrieve recent repository commits |



\## MCP Inspector



To test the server interactively:



```bash

npx @modelcontextprotocol/inspector

```



Configure the Inspector with:



\- Transport: STDIO

\- Command: Path to your virtual environment's Python executable

\- Arguments: `-m devbridge.server`

\- Working directory: Project directory



Connect and invoke the available tools.



\## Run Tests



```bash

python -m pytest -v

```



\## Security



\- GitHub tokens are stored locally in environment variables.

\- `.env` files are excluded from Git.

\- Input validation is applied to repository names and request limits.

\- GitHub API errors are handled by the client.



\## Future Improvements



\- Pull request management

\- Repository creation

\- Commit analysis

\- More comprehensive automated tests

\- Improved API error handling



\## Author



\*\*Soniya Kuchekar\*\*



GitHub: \[@soniyakuchekar71](https://github.com/soniyakuchekar71)



