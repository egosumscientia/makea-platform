from datetime import datetime
from pydantic import BaseModel, Field


class DeviceCreate(BaseModel):
    project_id: str
    site_id: str | None = None
    name: str
    serial_number: str
    type: str
    metadata_json: dict | None = None


class DeviceOut(BaseModel):
    id: str
    project_id: str
    site_id: str | None
    name: str
    serial_number: str
    type: str
    status: str
    last_seen: datetime | None
    metadata_json: dict | None
    created_at: datetime
    updated_at: datetime


class TelemetryOut(BaseModel):
    id: str
    device_id: str
    ts: datetime
    status: str
    metrics: dict


class CommandCreate(BaseModel):
    command_type: str = Field(description="on/off/setpoint/restart")
    payload: dict = Field(default_factory=dict)


class CommandOut(BaseModel):
    id: str
    device_id: str
    issued_by: str | None
    command_type: str
    payload: dict
    status: str
    issued_at: datetime
