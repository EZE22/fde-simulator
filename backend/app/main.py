"""Create the FastAPI application."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config import load_settings


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Check the settings before the app accepts any requests."""
    app.state.settings = load_settings()
    yield


app = FastAPI(title="FDE Simulator", lifespan=lifespan)


@app.get("/health")
def read_health() -> dict[str, str]:
    """Report that the app is running, so the host knows it can send traffic."""
    return {"status": "ok"}
