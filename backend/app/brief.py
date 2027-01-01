"""Send the customer's brief to the page."""

from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from app.database import get_session
from app.scenario import Brief
from app.sign_in import signed_in

# The check is on the whole router, so a new endpoint here can't forget it.
router = APIRouter(prefix="/api/brief", dependencies=[Depends(signed_in)])


class BriefPage(BaseModel):
    """Exactly what the browser receives. Nothing else can be added by accident."""

    model_config = ConfigDict(from_attributes=True)

    customer_name: str
    job_title: str
    company: str
    about_business: str
    request: str


@router.get("", response_model=BriefPage)
def read_brief(session: Annotated[Session, Depends(get_session)]) -> Brief:
    """Show what the customer asks for. This never reads the hidden facts."""
    return session.get_one(Brief, 1)
