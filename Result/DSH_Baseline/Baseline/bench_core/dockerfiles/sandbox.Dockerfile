# Dockerfile for the DSH benchmark sandbox (used by all four local-file cases).
# Build once; every task gets its own throw-away container from this image.
# The image contains the DSH CLI and the general Python data tools the task
# prompts promise. It contains NO benchmark data, gold answers or credentials.
FROM node:24-bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends python3 python3-pip ca-certificates \
    && rm -rf /var/lib/apt/lists/* \
    && ln -sf /usr/bin/python3 /usr/local/bin/python
RUN npm install -g @deepseek-ai/dsh@0.3.0-rc.2 --no-audit --no-fund --loglevel=error \
    && npm cache clean --force
RUN python3 -m pip install --no-cache-dir --break-system-packages \
    pandas numpy pyarrow duckdb openpyxl pyyaml jsonschema pypdf
RUN mkdir -p /workspace /dsh/home /dsh/artifacts
WORKDIR /workspace
