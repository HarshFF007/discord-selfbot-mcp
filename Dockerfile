FROM python:3.12-slim

# git: needed to install the pinned upstream commit.
# libffi-dev + gcc: voice support (PyNaCl) build/runtime deps on Linux.
RUN apt-get update \
 && apt-get install -y --no-install-recommends git libffi-dev gcc \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY gateway.py start.sh ./
RUN chmod +x start.sh

# Render sets $PORT; the gateway binds it. The MCP server stays on
# loopback 7781 inside the container and is never exposed directly.
CMD ["./start.sh"]
