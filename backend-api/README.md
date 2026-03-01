# Backend API - makeAutomatic Industrial

## Requisitos
- Python 3.11+
- PostgreSQL 14+
- Broker MQTT (Mosquitto recomendado)

## Inicio rápido
```bash
cp .env.example .env
python3 -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install -e .
alembic upgrade head
uvicorn app.main:app --reload
```

## API principal
- Auth: `POST /auth/login`, `POST /auth/refresh`, `GET /me`
- Clients: `GET/POST /clients`, `GET/PUT/DELETE /clients/{id}`
- Projects: `GET/POST /projects`, `GET /projects/{id}`
- Devices: `GET/POST /devices`, `GET /devices/{id}`, `GET /devices/{id}/telemetry`, `POST /devices/{id}/commands`
- Lab: `GET/POST /lab/tests`, `GET /lab/tests/{id}`, `GET /lab/tests/export/csv`
- Tickets: `GET/POST /tickets`, `POST /tickets/{id}/comments`

## MQTT
- Topic base configurable (`MQTT_TOPIC_BASE`)
- Topic esperado: `ma/{client}/{device}/telemetry`
- Payload esperado:
```json
{
  "ts": "2026-03-01T12:30:00Z",
  "metrics": {"temperature": 25.4, "voltage": 220.1},
  "status": "OK"
}
```
