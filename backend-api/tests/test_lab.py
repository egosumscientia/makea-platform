from datetime import datetime, timezone
from types import SimpleNamespace

from app.api.v1.endpoints.lab import _serialize_csv_rows


def test_serialize_csv_rows_includes_measurements() -> None:
    test = SimpleNamespace(
        id="test-1",
        project_id="project-1",
        test_type="voltage",
        instrument="multimeter",
        tested_at=datetime(2026, 3, 1, 12, 0, tzinfo=timezone.utc),
    )
    measurement = SimpleNamespace(name="Vdc", value=24.3, unit="V")

    csv_content = _serialize_csv_rows([test], {"test-1": [measurement]})

    assert "test_id,project_id,test_type,instrument,tested_at,measurement_name,value,unit" in csv_content
    assert "test-1,project-1,voltage,multimeter,2026-03-01T12:00:00+00:00,Vdc,24.3,V" in csv_content
