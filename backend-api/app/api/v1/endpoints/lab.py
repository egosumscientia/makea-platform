import csv
import io
from typing import Iterable

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps import get_current_user, require_roles
from app.db.session import get_db
from app.models.entities import LabTest, LabTestMeasurement, Project, User
from app.models.enums import RoleName
from app.schemas.lab import LabMeasurementOut, LabTestCreate, LabTestOut

router = APIRouter()


def _serialize_csv_rows(tests: Iterable[LabTest], measurements_map: dict[str, list[LabTestMeasurement]]) -> str:
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["test_id", "project_id", "test_type", "instrument", "tested_at", "measurement_name", "value", "unit"])
    for test in tests:
        measurements = measurements_map.get(test.id, [])
        if not measurements:
            writer.writerow([test.id, test.project_id, test.test_type, test.instrument, test.tested_at.isoformat(), "", "", ""])
            continue
        for m in measurements:
            writer.writerow([test.id, test.project_id, test.test_type, test.instrument, test.tested_at.isoformat(), m.name, m.value, m.unit or ""])
    return output.getvalue()


@router.get("/tests", response_model=list[LabTestOut])
async def list_lab_tests(
    db: AsyncSession = Depends(get_db),
    _: object = Depends(require_roles(RoleName.admin, RoleName.technician, RoleName.viewer)),
) -> list[LabTestOut]:
    tests_result = await db.execute(select(LabTest).order_by(LabTest.created_at.desc()))
    tests = list(tests_result.scalars().all())
    ids = [test.id for test in tests]

    measurements_map: dict[str, list[LabTestMeasurement]] = {i: [] for i in ids}
    if ids:
        measurements_result = await db.execute(select(LabTestMeasurement).where(LabTestMeasurement.lab_test_id.in_(ids)))
        for measurement in measurements_result.scalars().all():
            measurements_map.setdefault(measurement.lab_test_id, []).append(measurement)

    out: list[LabTestOut] = []
    for test in tests:
        measurements = measurements_map.get(test.id, [])
        measurement_out = [
            LabMeasurementOut(id=m.id, name=m.name, unit=m.unit, value=m.value, sequence=m.sequence) for m in measurements
        ]
        out.append(
            LabTestOut(
                id=test.id,
                project_id=test.project_id,
                site_id=test.site_id,
                device_id=test.device_id,
                test_type=test.test_type,
                instrument=test.instrument,
                notes=test.notes,
                tested_at=test.tested_at,
                created_by=test.created_by,
                created_at=test.created_at,
                updated_at=test.updated_at,
                measurements=measurement_out,
            )
        )
    return out


@router.post("/tests", response_model=LabTestOut, status_code=status.HTTP_201_CREATED)
async def create_lab_test(
    payload: LabTestCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    _: object = Depends(require_roles(RoleName.admin, RoleName.technician)),
) -> LabTestOut:
    project = await db.execute(select(Project).where(Project.id == payload.project_id))
    if not project.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Project not found")

    test = LabTest(
        project_id=payload.project_id,
        site_id=payload.site_id,
        device_id=payload.device_id,
        test_type=payload.test_type,
        instrument=payload.instrument,
        notes=payload.notes,
        tested_at=payload.tested_at,
        created_by=current_user.id,
    )
    db.add(test)
    await db.flush()

    measurements = []
    for measurement in payload.measurements:
        m = LabTestMeasurement(lab_test_id=test.id, **measurement.model_dump())
        db.add(m)
        measurements.append(m)

    await db.commit()
    await db.refresh(test)
    return LabTestOut(
        id=test.id,
        project_id=test.project_id,
        site_id=test.site_id,
        device_id=test.device_id,
        test_type=test.test_type,
        instrument=test.instrument,
        notes=test.notes,
        tested_at=test.tested_at,
        created_by=test.created_by,
        created_at=test.created_at,
        updated_at=test.updated_at,
        measurements=[
            LabMeasurementOut(
                id=m.id,
                name=measurement.name,
                unit=measurement.unit,
                value=measurement.value,
                sequence=measurement.sequence,
            )
            for m, measurement in zip(measurements, payload.measurements)
        ],
    )


@router.get("/tests/{test_id}", response_model=LabTestOut)
async def get_lab_test(
    test_id: str,
    db: AsyncSession = Depends(get_db),
    _: object = Depends(require_roles(RoleName.admin, RoleName.technician, RoleName.viewer)),
) -> LabTestOut:
    result = await db.execute(select(LabTest).where(LabTest.id == test_id))
    test = result.scalar_one_or_none()
    if not test:
        raise HTTPException(status_code=404, detail="Lab test not found")

    measurements_result = await db.execute(select(LabTestMeasurement).where(LabTestMeasurement.lab_test_id == test_id))
    measurements = measurements_result.scalars().all()

    return LabTestOut(
        id=test.id,
        project_id=test.project_id,
        site_id=test.site_id,
        device_id=test.device_id,
        test_type=test.test_type,
        instrument=test.instrument,
        notes=test.notes,
        tested_at=test.tested_at,
        created_by=test.created_by,
        created_at=test.created_at,
        updated_at=test.updated_at,
        measurements=[
            LabMeasurementOut(id=m.id, name=m.name, unit=m.unit, value=m.value, sequence=m.sequence) for m in measurements
        ],
    )


@router.get("/tests/export/csv")
async def export_lab_tests_csv(
    db: AsyncSession = Depends(get_db),
    _: object = Depends(require_roles(RoleName.admin, RoleName.technician, RoleName.viewer)),
) -> StreamingResponse:
    tests_result = await db.execute(select(LabTest).order_by(LabTest.tested_at.desc()))
    tests = list(tests_result.scalars().all())
    ids = [test.id for test in tests]

    measurements_map: dict[str, list[LabTestMeasurement]] = {i: [] for i in ids}
    if ids:
        ms_result = await db.execute(select(LabTestMeasurement).where(LabTestMeasurement.lab_test_id.in_(ids)))
        for m in ms_result.scalars().all():
            measurements_map.setdefault(m.lab_test_id, []).append(m)

    csv_content = _serialize_csv_rows(tests, measurements_map)
    return StreamingResponse(
        iter([csv_content]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=lab_tests.csv"},
    )
