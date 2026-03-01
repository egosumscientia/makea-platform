from app.schemas.common import TimestampedModel
from pydantic import BaseModel


class ClientCreate(BaseModel):
    name: str
    code: str
    industry: str | None = None
    contact_email: str | None = None
    contact_phone: str | None = None


class ClientUpdate(BaseModel):
    name: str
    industry: str | None = None
    contact_email: str | None = None
    contact_phone: str | None = None


class ClientOut(TimestampedModel):
    id: str
    name: str
    code: str
    industry: str | None
    contact_email: str | None
    contact_phone: str | None
