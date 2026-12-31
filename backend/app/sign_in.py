"""Check who is calling, and what they may do."""

from typing import Annotated

from fastapi import Depends

from app.invites import Invite


def trainer_only() -> Invite:
    """Allow trainers, and nobody else."""
    raise NotImplementedError


TrainerOnly = Annotated[Invite, Depends(trainer_only)]
