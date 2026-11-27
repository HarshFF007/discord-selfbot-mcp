#!/usr/bin/env python3
"""Authenticated gateway in front of the discord.py-self MCP server.

Why this exists: the upstream MCP server's streamable-HTTP mode only binds
to loopback and has no authentication (by design - it controls a user
account). Render needs a public port, so this gateway:

- listens on 0.0.0.0:$PORT (Render's public port)
- requires header  x-mcp-key: <MCP_ACCESS_KEY>  on every /mcp request
  (fails closed: if MCP_ACCESS_KEY is not set, /mcp is refused entirely)
- forwards to the MCP server on http://127.0.0.1:7781/mcp, rewriting
  Host/Origin to the loopback values its DNS-rebinding protection allows
- GET /health is public and reports only whether a token is configured,
  never any secret value.

No secrets are read from files here; both values come from the Render
environment variables that the account owner sets in the dashboard.
"""
import os

import httpx
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse, StreamingResponse
from starlette.routing import Route

UPSTREAM = "http://127.0.0.1:7781"
ACCESS_KEY = os.environ.get("MCP_ACCESS_KEY", "")

# trust_env=False: the only upstream is localhost; proxy env vars must
# never route (or break) that traffic.
_client = httpx.AsyncClient(timeout=httpx.Timeout(300.0, connect=10.0), trust_env=False)


async def health(_request: Request):
    return JSONResponse(
        {
            "ok": True,
            "service": "discord-selfbot-mcp-gateway",
            "discord_token_set": bool(os.environ.get("DISCORD_TOKEN")),
            "access_key_set": bool(ACCESS_KEY),
        }
    )


async def proxy(request: Request):
    if not ACCESS_KEY:
        return JSONResponse(
            {"error": "MCP_ACCESS_KEY is not set on the server; refusing all MCP requests."},
            status_code=503,
        )
    if request.headers.get("x-mcp-key") != ACCESS_KEY:
        return JSONResponse({"error": "missing or wrong x-mcp-key header"}, status_code=401)

    url = f"{UPSTREAM}{request.url.path}"
    if request.url.query:
        url += f"?{request.url.query}"

    headers = {
        k: v
        for k, v in request.headers.items()
        if k.lower()
        not in ("host", "origin", "x-mcp-key", "content-length", "connection")
    }
    headers["host"] = "127.0.0.1:7781"
    headers["origin"] = "http://127.0.0.1:7781"

    body = await request.body()
    upstream_req = _client.build_request(
        request.method, url, headers=headers, content=body
    )
    try:
        upstream_resp = await _client.send(upstream_req, stream=True)
    except httpx.ConnectError:
        return JSONResponse(
            {"error": "MCP server is not up yet (still starting, or it exited - check logs for DISCORD_TOKEN)."},
            status_code=502,
        )

    async def stream():
        try:
            async for chunk in upstream_resp.aiter_raw():
                yield chunk
        finally:
            await upstream_resp.aclose()

    resp_headers = {
        k: v
        for k, v in upstream_resp.headers.items()
        if k.lower() not in ("content-length", "connection", "transfer-encoding")
    }
    return StreamingResponse(
        stream(), status_code=upstream_resp.status_code, headers=resp_headers
    )


app = Starlette(
    routes=[
        Route("/health", endpoint=health, methods=["GET"]),
        Route("/mcp", endpoint=proxy, methods=["GET", "POST", "DELETE"]),
        Route("/mcp/{path:path}", endpoint=proxy, methods=["GET", "POST", "DELETE"]),
    ]
)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", "10000")))
