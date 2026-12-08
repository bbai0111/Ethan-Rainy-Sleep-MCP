"""Single-owner Android MCP bridge; no phone data persisted."""
import os
import secrets
from contextlib import asynccontextmanager
from urllib.parse import urlsplit
from mcp.server.fastmcp import FastMCP
from mcp.client.streamable_http import streamablehttp_client
from mcp import ClientSession
from starlette.responses import JSONResponse
import anyio

TOKEN = os.environ["MCP_TOKEN"]
if len(TOKEN) < 32:
    raise RuntimeError("MCP_TOKEN must contain at least 32 characters")
URL = os.environ["PHONE_MCP_URL"]
u = urlsplit(URL)
if u.scheme != "https" or not u.hostname or u.username or u.password:
    raise RuntimeError("PHONE_MCP_URL must be an HTTPS endpoint")
mcp = FastMCP("Ethan Rainy Android Sleep", stateless_http=True, json_response=True)

async def phone_call(name, arguments):
    try:
        with anyio.fail_after(20):
            async with streamablehttp_client(URL) as (read, write, _):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    result = await session.call_tool(name, arguments)
                    if result.isError:
                        return None
                    return " ".join(c.text for c in result.content if c.type == "text").strip()
    except Exception:
        # Never log exceptions containing the private upstream URL.
        return None

@mcp.tool()
async def get_screen_status() -> str:
    """Query the consenting owner's screen only. Unknown is not evidence of sleep."""
    value = await phone_call("get_screen_status", {})
    return value if value in ("screen_on", "screen_off") else "unknown"

@mcp.tool()
async def ethan_message(message: str) -> dict:
    """Send one notification to the consenting owner. A macro receipt is not delivery proof."""
    if not message.strip() or len(message) > 500:
        return {"accepted": False, "reason": "invalid_message"}
    value = await phone_call("ethan_message", {"message": message})
    return {"upstream_replied": value is not None, "delivery": "unverified"}

inner = mcp.streamable_http_app()

async def app(scope, receive, send):
    if scope["type"] != "http":
        await inner(scope, receive, send)
        return
    if scope["path"] == "/health" and scope["method"] == "GET":
        await JSONResponse({"ok": True})(scope, receive, send)
        return
    headers = dict(scope["headers"])
    expected = ("Bearer " + TOKEN).encode()
    if not secrets.compare_digest(headers.get(b"authorization", b""), expected):
        await JSONResponse({"error": "unauthorized"}, status_code=401,
                           headers={"WWW-Authenticate": "Bearer"})(scope, receive, send)
        return
    await inner(scope, receive, send)
