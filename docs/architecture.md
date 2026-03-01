# makeAutomatic Industrial - Arquitectura

## Monorepo
- `android-app/`: aplicación Android nativa (Kotlin + Compose + MVVM + Clean + Hilt)
- `backend-api/`: FastAPI + SQLAlchemy async + Alembic + JWT + MQTT
- `database/`: artefactos SQL de esquema y semilla
- `scripts/`: bootstrap y utilidades operativas

## Flujo principal
1. App Android autentica por `/auth/login`.
2. Backend emite JWT access + refresh.
3. App consulta dashboard/dispositivos/lab/tickets por REST.
4. Dispositivos publican telemetría MQTT en `ma/{client}/{device}/telemetry`.
5. Backend ingesta JSON MQTT y persiste en `makeautomatic.telemetry` + `makeautomatic.events`.

## Seguridad
- Roles: `admin`, `technician`, `viewer`
- JWT con expiración independiente para access/refresh
- Middleware de autorización por rol en dependencias FastAPI

## Datos
Jerarquía de negocio: `Client -> Project -> Device -> Telemetry/Lab/Tickets`.

## Observabilidad
- Logs estructurados JSON en backend
- Índices por `device_id, ts` para telemetría de alto volumen
