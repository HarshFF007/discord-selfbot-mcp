#!/bin/sh
# Start the MCP server on loopback only, then the public gateway.
# The MCP server exits immediately if DISCORD_TOKEN is not set in the
# Render environment - that is intentional; check the Render logs.
set -e

# stdin must stay OPEN: the MCP server treats stdin EOF as a shutdown
# signal even in HTTP mode (seen live 2026-11-27: logged in to Discord,
# then "No stdin data available, initiating shutdown" and exited).
# tail -f /dev/null never sends EOF, so the server stays up.
tail -f /dev/null | python -m discord_py_self_mcp.main --transport streamable-http --host 127.0.0.1 --port 7781 &
MCP_PID=$!

# Give the MCP server a moment to come up; the gateway answers 502 with a
# clear message until it is reachable, so this is best-effort only.
sleep 5
if ! kill -0 "$MCP_PID" 2>/dev/null; then
  echo "[start] MCP server exited early - most likely DISCORD_TOKEN is not set in Render env vars."
fi

exec python gateway.py
