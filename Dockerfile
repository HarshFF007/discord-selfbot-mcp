FROM python:3.12-slim

# git: needed to install the pinned upstream commit.
# libffi-dev + gcc: voice support (PyNaCl) build/runtime deps on Linux.
# libxcb1/libgl1/libglib2.0-0/libsm6/libxext6/libxrender1: OpenCV (cv2,
# pulled in by hcaptcha-challenger) runtime libs - without libxcb1 the
# MCP process crashes at import with "libxcb.so.1: cannot open shared
# object file" (seen in the first Render deploy log, 2026-11-27).
RUN apt-get update \
 && apt-get install -y --no-install-recommends git libffi-dev gcc \
      libxcb1 libgl1 libglib2.0-0 libsm6 libxext6 libxrender1 \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY gateway.py start.sh ./
RUN chmod +x start.sh

# Render sets $PORT; the gateway binds it. The MCP server stays on
# loopback 7781 inside the container and is never exposed directly.
CMD ["./start.sh"]
