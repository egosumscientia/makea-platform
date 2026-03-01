from datetime import datetime
from pydantic import BaseModel


class LabMeasurementIn(BaseModel):
    name: str
    unit: str | None = None
    value: float
    sequence: int = 1


class LabMeasurementOut(LabMeasurementIn):
    id: str


class LabTestCreate(BaseModel):
    project_id: str
    site_id: str | None = None
    device_id: str | None = None
    test_type: str
    instrument: str
    notes: str | None = None
    tested_at: datetime
    measurements: list[LabMeasurementIn]


class LabTestOut(BaseModel):
    id: str
    project_id: str
    site_id: str | None
    device_id: str | None
    test_type: str
    instrument: str
    notes: str | None
    tested_at: datetime
    created_by: str | None
    created_at: datetime
    updated_at: datetime
    measurements: list[LabMeasurementOut] = []
