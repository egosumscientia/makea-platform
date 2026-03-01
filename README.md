# makea-platform

Plataforma industrial integral para makeAutomatic: Android nativo + backend FastAPI + PostgreSQL + MQTT en monorepo.

## Estructura
```text
makea-platform/
├── android-app/
├── backend-api/
├── database/
├── docs/
├── scripts/
└── README.md
```

## Características implementadas
- Autenticación JWT (access + refresh)
- Roles y autorización: `admin`, `technician`, `viewer`
- Dashboard industrial (KPIs + timeline)
- Gestión IoT de dispositivos con comandos remotos
- Ingesta MQTT real a PostgreSQL
- Telemetría histórica indexada por dispositivo y timestamp
- Módulo de laboratorio electrónico con exportación CSV
- Sistema de tickets técnicos con comentarios
- Jerarquía de negocio: cliente -> proyecto -> sitio -> dispositivo

## Levantar entorno (Linux/macOS)

### Opción A: Docker Compose (recomendada)
```bash
cd makea-platform
cp backend-api/.env.example backend-api/.env
docker compose up -d --build
```

### Opción B: servicios locales
```bash
cd makea-platform
cp backend-api/.env.example backend-api/.env
./scripts/bootstrap.sh
./scripts/run-backend.sh
```

## Crear usuario administrador inicial
```bash
cd makea-platform
python3 scripts/create-admin.py
```
Credenciales iniciales:
- email: `admin@makeautomatic.local`
- password: `ChangeMe123!`

## Endpoints core
- `POST /auth/login`
- `POST /auth/refresh`
- `GET /me`
- `GET/POST /clients`
- `GET/PUT/DELETE /clients/{id}`
- `GET/POST /projects`
- `GET /projects/{id}`
- `GET/POST /devices`
- `GET /devices/{id}`
- `GET /devices/{id}/telemetry`
- `POST /devices/{id}/commands`
- `GET/POST /lab/tests`
- `GET /lab/tests/{id}`
- `GET /lab/tests/export/csv`
- `GET/POST /tickets`
- `POST /tickets/{id}/comments`

## Variables de entorno
Ver `backend-api/.env.example`.

## Base de datos
- Esquema dedicado: `makeautomatic`
- Migraciones: `backend-api/alembic/versions/20260301_0001_initial_schema.py`
- SQL soporte: `database/schema.sql`, `database/seed.sql`

## Nota de producción
Antes de desplegar, cambia `JWT_SECRET_KEY`, credenciales de DB y credenciales MQTT.
