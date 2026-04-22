from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps import get_current_user, require_roles
from app.db.session import get_db
from app.models.entities import Command, Device, Project, Telemetry, User
from app.models.enums import CommandStatus, DeviceStatus, RoleName
from app.mqtt.client import mqtt_service
from app.schemas.devices import CommandCreate, CommandOut, DeviceCreate, DeviceOut, TelemetryOut

router = APIRouter()


@router.get("", response_model=list[DeviceOut])
async def list_devices(
    db: AsyncSession = Depends(get_db),
    _: object = Depends(require_roles(RoleName.admin, RoleName.technician, RoleName.viewer)),
) -> list[DeviceOut]:
    result = await db.execute(select(Device).order_by(Device.created_at.desc()))
    return list(result.scalars().all())


@router.post("", response_model=DeviceOut, status_code=status.HTTP_201_CREATED)
async def create_device(
    payload: DeviceCreate,
    db: AsyncSession = Depends(get_db),
    _: object = Depends(require_roles(RoleName.admin, RoleName.technician)),
) -> DeviceOut:
    project = await db.execute(select(Project).where(Project.id == payload.project_id))
    if not project.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Project not found")

    existing = await db.execute(select(Device).where(Device.serial_number == payload.serial_number))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Serial number already exists")

    device = Device(**payload.model_dump(), status=DeviceStatus.offline)
    db.add(device)
    await db.commit()
    await db.refresh(device)
    return device


@router.get("/{device_id}", response_model=DeviceOut)
async def get_device(
    device_id: str,
    db: AsyncSession = Depends(get_db),
    _: object = Depends(require_roles(RoleName.admin, RoleName.technician, RoleName.viewer)),
) -> DeviceOut:
    result = await db.execute(select(Device).where(Device.id == device_id))
    device = result.scalar_one_or_none()
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    return device


@router.get("/{device_id}/telemetry", response_model=list[TelemetryOut])
async def get_device_telemetry(
    device_id: str,
    limit: int = 200,
    db: AsyncSession = Depends(get_db),
    _: object = Depends(require_roles(RoleName.admin, RoleName.technician, RoleName.viewer)),
) -> list[TelemetryOut]:
    result = await db.execute(
        select(Telemetry).where(Telemetry.device_id == device_id).order_by(Telemetry.ts.desc()).limit(min(limit, 1000))
    )
    return list(result.scalars().all())


@router.post("/{device_id}/commands", response_model=CommandOut, status_code=status.HTTP_201_CREATED)
async def send_device_command(
    device_id: str,
    payload: CommandCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    _: object = Depends(require_roles(RoleName.admin, RoleName.technician)),
) -> CommandOut:
    result = await db.execute(select(Device).where(Device.id == device_id))
    device = result.scalar_one_or_none()
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    command = Command(
        device_id=device_id,
        issued_by=current_user.id,
        command_type=payload.command_type,
        payload=payload.payload,
        status=CommandStatus.queued,
        issued_at=datetime.now(timezone.utc),
    )
    db.add(command)
    await db.commit()
    await db.refresh(command)

    try:
        published = mqtt_service.publish_command(device.serial_number, command.id, command.command_type, command.payload)
        if published:
            command.status = CommandStatus.sent
    except RuntimeError:
        command.status = CommandStatus.failed

    await db.commit()
    await db.refresh(command)

    return command
