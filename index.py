
import os
import secrets

from mcp.server.transport_security import TransportSecuritySettings
from devbridge.server import mcp


# Allow only the actual Vercel deployment hosts.
allowed_hosts = []

for variable in (
    "VERCEL_URL",
    "VERCEL_PROJECT_PRODUCTION_URL",
    "VERCEL_BRANCH_URL",
):
    host = os.getenv(variable)
    if host:
        allowed_hosts.extend([host, f"{host}:443"])

# Local development hosts.
allowed_hosts.extend([
    "localhost:8000",
    "127.0.0.1:8000",
])

security = TransportSecuritySettings(
    enable_dns_rebinding_protection=True,
    allowed_hosts=allowed_hosts,
)

# Stateless HTTP is better suited to serverless deployments.
mcp_app = mcp.streamable_http_app(
    streamable_http_path="/mcp",
    stateless_http=True,
    json_response=True,
    transport_security=security,
)


class ApiKeyMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http" and scope.get("path") in (
            "/mcp",
            "/mcp/",
        ):
            expected_key = os.getenv("DEVBRIDGE_API_KEY")

            if not expected_key:
                status = 503
                message = b"Server authentication is not configured."
            else:
                headers = dict(scope.get("headers", []))
                authorization = headers.get(b"authorization", b"").decode(
                    "latin-1"
                )

                supplied_key = (
                    authorization[7:]
                    if authorization.startswith("Bearer ")
                    else ""
                )

                if not secrets.compare_digest(supplied_key, expected_key):
                    status = 401
                    message = b"Unauthorized."
                else:
                    await self.app(scope, receive, send)
                    return

            await send({
                "type": "http.response.start",
                "status": status,
                "headers": [
                    (b"content-type", b"text/plain; charset=utf-8"),
                ],
            })
            await send({
                "type": "http.response.body",
                "body": message,
            })
            return

        await self.app(scope, receive, send)


app = ApiKeyMiddleware(mcp_app)
