"""Create the FastAPI application."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import APIRouter, FastAPI
from pydantic import BaseModel

from app.brief import router as brief_router
from app.config import load_settings
from app.database import create_database_engine
from app.invites import Role
from app.sign_in import SignedIn, create_key_client
from app.trainer import router as trainer_router

# The Docker build puts the finished page here.
PAGE_DIR = Path(__file__).parent.parent / "page"

router = APIRouter()


class Me(BaseModel):
    """What the page needs to know about the person using it."""

    email: str
    role: Role


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Check the settings and the page before the app accepts any requests."""
    settings = load_settings()
    app.state.settings = settings
    app.state.engine = create_database_engine(settings)
    app.state.google_keys = create_key_client()
    # Vite serves the page during development.
    if settings.environment == "production":
        app.frontend("/", directory=PAGE_DIR)
    else:
        app.openapi_url = "/openapi.json"
        app.docs_url = "/docs"
        app.setup()
    yield
    app.state.engine.dispose()


@router.get("/health")
def read_health() -> dict[str, str]:
    """Report that the app is running, so the host knows it can send traffic."""
    return {"status": "ok"}


@router.get("/api/me")
def read_me(person: SignedIn) -> Me:
    """Tell the page who is signed in, so it knows what to show."""
    return Me(email=person.email, role=person.role)


def create_app() -> FastAPI:
    """Build a new app, so each test can start with a clean one."""
    # The docs list every endpoint, so they stay off unless lifespan adds them.
    new_app = FastAPI(
        title="FDE Simulator", lifespan=lifespan, openapi_url=None, docs_url=None
    )
    new_app.include_router(router)
    new_app.include_router(brief_router)
    new_app.include_router(trainer_router)
    return new_app


app = create_app()
