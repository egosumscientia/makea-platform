from datetime import date
from pydantic import BaseModel

from app.schemas.common import TimestampedModel


class ProjectCreate(BaseModel):
    client_id: str
    name: str
    description: str | None = None
    status: str = "active"
    start_date: date | None = None
    end_date: date | None = None


class ProjectOut(TimestampedModel):
    id: str
    client_id: str
    name: str
    description: str | None
    status: str
    start_date: date | None
    end_date: date | None
