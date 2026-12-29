# Exact versions, because a tag can be moved to a different image.
FROM ghcr.io/astral-sh/uv:0.13.10@sha256:a3ea1357342c1a4bf9a0c53a3deb1b55379aefa037338d8113d5771efa01774f AS uv

# Stage 1: build the page. Nothing here reaches the live site except /page/dist.
FROM node:26.15.1-slim@sha256:a74d637856659a6f5bb7e8e815a0c9c0be1901711ae0d0279c1e8a53e8d0c27e AS page
WORKDIR /page
# Copied before the code, so packages are only reinstalled when they change.
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend ./
RUN npm run build

# Stage 2: the image that runs.
FROM python:3.13.18-slim@sha256:8ecf205d1da0963036b80808e1d91b2a92c6eb305ecf9e663b5b4934e33d0f1f
WORKDIR /srv
COPY backend/pyproject.toml backend/uv.lock ./
RUN --mount=from=uv,source=/uv,target=/bin/uv \
    uv sync --locked --no-dev --no-cache --no-python-downloads --compile-bytecode
COPY backend/app ./app
COPY --from=page /page/dist ./page

# If someone breaks into the app, they don't get administrator rights.
RUN useradd --system app
USER app

# Render sends traffic to port 10000 unless told otherwise.
CMD ["/srv/.venv/bin/uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "10000"]
