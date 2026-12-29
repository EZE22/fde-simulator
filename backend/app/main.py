"""Create the FastAPI application."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import APIRouter, FastAPI

from app.config import load_settings

# The Docker build puts the finished page here.
PAGE_DIR = Path(__file__).parent.parent / "page"

router = APIRouter()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Check the settings before the app accepts any requests."""
    app.state.settings = load_settings()
    yield


@router.get("/health")
def read_health() -> dict[str, str]:
    """Report that the app is running, so the host knows it can send traffic."""
    return {"status": "ok"}


def create_app() -> FastAPI:
    """Build a new app, so each test can start with a clean one."""
    new_app = FastAPI(title="FDE Simulator", lifespan=lifespan)
    new_app.include_router(router)
    return new_app


app = create_app()
