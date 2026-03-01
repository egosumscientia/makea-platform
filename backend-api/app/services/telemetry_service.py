from datetime import datetime, timezone
import logging

from sqlalchemy import select

from app.db.session import AsyncSessionLocal
from app.models.entities import Device, Event, Telemetry
from app.models.enums import DeviceStatus, EventSeverity

logger = logging.getLogger(__name__)


class TelemetryService:
    async def persist_payload(self, client_code: str, device_serial: str, payload: dict) -> None:
        ts_raw = payload.get("ts")
        metrics = payload.get("metrics", {})
        status_raw = str(payload.get("status", "OFFLINE")).upper()

        try:
            ts = datetime.fromisoformat(ts_raw.replace("Z", "+00:00")) if ts_raw else datetime.now(timezone.utc)
        except ValueError:
            ts = datetime.now(timezone.utc)

        try:
            status = DeviceStatus(status_raw)
        except ValueError:
            status = DeviceStatus.offline

        async with AsyncSessionLocal() as session:
            device_result = await session.execute(select(Device).where(Device.serial_number == device_serial))
            device = device_result.scalar_one_or_none()
            if not device:
                logger.warning("Unknown device serial in telemetry", extra={"serial": device_serial, "client": client_code})
                return

            telemetry = Telemetry(
                device_id=device.id,
                ts=ts,
                status=status,
                metrics=metrics,
                raw_payload=payload,
            )
            device.last_seen = datetime.now(timezone.utc)
            device.status = status
            event = Event(
                project_id=device.project_id,
                device_id=device.id,
                severity=EventSeverity.info if status == DeviceStatus.ok else EventSeverity.warning,
                event_type="telemetry_ingested",
                message=f"Telemetry received from {device.serial_number}",
                payload={"status": status.value, "metrics": metrics},
            )

            session.add(telemetry)
            session.add(event)
            await session.commit()


telemetry_service = TelemetryService()
