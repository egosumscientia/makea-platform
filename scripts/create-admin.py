#!/usr/bin/env python3
from __future__ import annotations

import asyncio
import pathlib
import sys
from uuid import uuid4

from sqlalchemy import select

ROOT = pathlib.Path(__file__).resolve().parents[1]
BACKEND = ROOT / "backend-api"
sys.path.append(str(BACKEND))

from app.core.security import get_password_hash
from app.db.session import AsyncSessionLocal
from app.models.entities import Role, User, UserRole
from app.models.enums import RoleName

EMAIL = "admin@makeautomatic.local"
PASSWORD = "ChangeMe123!"


async def main() -> None:
    async with AsyncSessionLocal() as session:
        existing = await session.execute(select(User).where(User.email == EMAIL))
        if existing.scalar_one_or_none():
            print("Admin user already exists")
            return

        admin_role_result = await session.execute(select(Role).where(Role.name == RoleName.admin))
        admin_role = admin_role_result.scalar_one_or_none()
        if not admin_role:
            admin_role = Role(id=str(uuid4()), name=RoleName.admin, description="Full access")
            session.add(admin_role)
            await session.flush()

        user = User(
            id=str(uuid4()),
            email=EMAIL,
            full_name="Platform Admin",
            password_hash=get_password_hash(PASSWORD),
            is_active=True,
        )
        session.add(user)
        await session.flush()

        session.add(UserRole(user_id=user.id, role_id=admin_role.id))
        await session.commit()
        print(f"Admin user created: {EMAIL}")


if __name__ == "__main__":
    asyncio.run(main())
