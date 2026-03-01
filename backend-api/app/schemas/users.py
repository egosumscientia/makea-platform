from datetime import datetime

from pydantic import EmailStr

from app.schemas.common import APIModel


class UserMe(APIModel):
    id: str
    email: EmailStr
    full_name: str | None
    is_active: bool
    roles: list[str]
    last_login: datetime | None
