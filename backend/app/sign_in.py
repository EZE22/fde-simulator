"""Check who is calling, and what they may do."""

import logging
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, ValidationError
from sqlalchemy.orm import Session

from app.config import Settings
from app.database import get_session
from app.emails import Email
from app.invites import Invite, find_invite

logger = logging.getLogger(__name__)

# Google's public keys for Firebase tokens, in the format that PyJWT reads.
KEYS_URL = "https://www.googleapis.com/service_accounts/v1/jwk/securetoken@system.gserviceaccount.com"


class Claims(BaseModel):
    """The part of a Firebase token that we use."""

    email: Email


def create_key_client() -> jwt.PyJWKClient:
    """Fetch Google's keys when needed, and remember them for five minutes."""
    return jwt.PyJWKClient(KEYS_URL, lifespan=300, timeout=5)


def read_email(
    request: Request,
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(HTTPBearer())],
) -> str:
    """Check the token the way Firebase's docs say to, and return its email."""
    settings: Settings = request.app.state.settings
    keys: jwt.PyJWKClient = request.app.state.google_keys
    project = settings.firebase_project_id
    token = credentials.credentials
    try:
        claims = jwt.decode(
            token,
            keys.get_signing_key_from_jwt(token),
            algorithms=["RS256"],
            audience=project,
            issuer=f"https://securetoken.google.com/{project}",
            # Our clock and Google's can be a few seconds apart.
            leeway=10,
            options={"require": ["exp", "iat", "sub"]},
        )
        return Claims.model_validate(claims).email
    except jwt.PyJWKClientConnectionError as error:
        logger.error("Can't get Google's keys: %s", type(error).__name__)
        # Our problem, not theirs, so don't tell them to sign in again.
        raise HTTPException(503, "Sign-in is not working. Try again soon.") from None
    except (jwt.PyJWTError, ValidationError) as error:
        # Only the kind of error, because its message can hold part of the token.
        logger.warning("Refused a token: %s", type(error).__name__)
        raise HTTPException(
            401, "Sign in again.", headers={"WWW-Authenticate": "Bearer"}
        ) from None


def signed_in(
    email: Annotated[str, Depends(read_email)],
    session: Annotated[Session, Depends(get_session)],
) -> Invite:
    """Allow anyone who is signed in and on the invite list."""
    # Looked up every time, so removing someone works at once.
    person = find_invite(session, email)
    if person is None:
        raise HTTPException(403, "You are not on the invite list.")
    return person


SignedIn = Annotated[Invite, Depends(signed_in)]


def trainer_only(person: SignedIn) -> Invite:
    """Allow trainers, and nobody else."""
    if person.role != "trainer":
        raise HTTPException(403, "Only trainers can do this.")
    return person


TrainerOnly = Annotated[Invite, Depends(trainer_only)]
