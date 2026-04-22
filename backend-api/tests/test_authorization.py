import pytest
from fastapi import HTTPException

from app.api.v1.deps import require_roles
from app.models.enums import RoleName


class Role:
    def __init__(self, name: RoleName) -> None:
        self.name = name


class User:
    def __init__(self, roles: list[RoleName]) -> None:
        self.roles = [Role(role) for role in roles]


@pytest.mark.asyncio
async def test_require_roles_accepts_matching_role() -> None:
    dependency = require_roles(RoleName.admin, RoleName.technician)
    user = User([RoleName.technician])

    assert await dependency(user) is user


@pytest.mark.asyncio
async def test_require_roles_rejects_missing_role() -> None:
    dependency = require_roles(RoleName.admin)
    user = User([RoleName.viewer])

    with pytest.raises(HTTPException) as exc:
        await dependency(user)

    assert exc.value.status_code == 403
