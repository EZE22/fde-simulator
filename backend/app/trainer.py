"""Let trainers manage the invite list."""

from datetime import datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from app.database import get_session
from app.emails import Email
from app.invites import Invite, Role, add_invite, list_invites, remove_invite
from app.sign_in import TrainerOnly, trainer_only

# The check is on the whole router, so a new endpoint here can't forget it.
router = APIRouter(prefix="/api/invites", dependencies=[Depends(trainer_only)])

DatabaseSession = Annotated[Session, Depends(get_session)]


class NewInvite(BaseModel):
    """What a trainer sends to invite someone."""

    email: Email
    role: Role


class InvitedPerson(BaseModel):
    """What a trainer sees about each person."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    email: str
    role: Role
    invited_at: datetime


@router.get("", response_model=list[InvitedPerson])
def read_invites(session: DatabaseSession) -> list[Invite]:
    """Show everyone on the list."""
    return list_invites(session)


@router.post("", status_code=204)
def create_invite(new: NewInvite, session: DatabaseSession) -> None:
    """Invite someone. This doesn't create their Firebase account."""
    if not add_invite(session, new.email, new.role):
        raise HTTPException(409, "They are already on the list.")


@router.delete("/{invite_id}", status_code=204)
def delete_invite(
    invite_id: UUID, person: TrainerOnly, session: DatabaseSession
) -> None:
    """Remove someone, which blocks their very next request."""
    # Otherwise the last trainer could lock everyone out by accident.
    if invite_id == person.id:
        raise HTTPException(409, "You can't remove yourself.")
    remove_invite(session, invite_id)
