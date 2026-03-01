from datetime import datetime
from pydantic import BaseModel


class TicketCreate(BaseModel):
    project_id: str
    device_id: str | None = None
    title: str
    description: str
    priority: str = "medium"


class TicketOut(BaseModel):
    id: str
    project_id: str
    device_id: str | None
    title: str
    description: str
    status: str
    priority: str
    created_by: str | None
    assigned_to: str | None
    closed_at: datetime | None
    created_at: datetime
    updated_at: datetime


class TicketCommentCreate(BaseModel):
    comment: str


class TicketCommentOut(BaseModel):
    id: str
    ticket_id: str
    user_id: str | None
    comment: str
    created_at: datetime
