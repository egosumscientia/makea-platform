from datetime import datetime
from uuid import uuid4

from sqlalchemy import Boolean, Date, DateTime, Enum, Float, ForeignKey, Integer, JSON, String, Text, UniqueConstraint, Index
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.config import settings
from app.db.base import Base, TimestampCreated, TimestampUpdated
from app.models.enums import CommandStatus, DeviceStatus, EventSeverity, RoleName, TicketPriority, TicketStatus

SCHEMA = settings.database_schema


class Role(Base):
    __tablename__ = "roles"
    __table_args__ = {"schema": SCHEMA}

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=lambda: str(uuid4()))
    name: Mapped[RoleName] = mapped_column(Enum(RoleName, name="role_name", schema=SCHEMA), unique=True, nullable=False)
    description: Mapped[str | None] = mapped_column(String(255))


class User(Base):
    __tablename__ = "users"
    __table_args__ = (UniqueConstraint("email", name="uq_users_email"), {"schema": SCHEMA})

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=lambda: str(uuid4()))
    email: Mapped[str] = mapped_column(String(255), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[str | None] = mapped_column(String(255))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    last_login: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[TimestampCreated]
    updated_at: Mapped[TimestampUpdated]

    roles: Mapped[list["Role"]] = relationship("Role", secondary=f"{SCHEMA}.user_roles", lazy="selectin")


class UserRole(Base):
    __tablename__ = "user_roles"
    __table_args__ = {"schema": SCHEMA}

    user_id: Mapped[str] = mapped_column(ForeignKey(f"{SCHEMA}.users.id", ondelete="CASCADE"), primary_key=True)
    role_id: Mapped[str] = mapped_column(ForeignKey(f"{SCHEMA}.roles.id", ondelete="CASCADE"), primary_key=True)


class Client(Base):
    __tablename__ = "clients"
    __table_args__ = (UniqueConstraint("code", name="uq_clients_code"), {"schema": SCHEMA})

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=lambda: str(uuid4()))
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    code: Mapped[str] = mapped_column(String(50), nullable=False)
    industry: Mapped[str | None] = mapped_column(String(120))
    contact_email: Mapped[str | None] = mapped_column(String(255))
    contact_phone: Mapped[str | None] = mapped_column(String(30))
    created_at: Mapped[TimestampCreated]
    updated_at: Mapped[TimestampUpdated]


class Project(Base):
    __tablename__ = "projects"
    __table_args__ = (Index("ix_projects_client_id", "client_id"), {"schema": SCHEMA})

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=lambda: str(uuid4()))
    client_id: Mapped[str] = mapped_column(ForeignKey(f"{SCHEMA}.clients.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(50), default="active", nullable=False)
    start_date: Mapped[datetime | None] = mapped_column(Date)
    end_date: Mapped[datetime | None] = mapped_column(Date)
    created_at: Mapped[TimestampCreated]
    updated_at: Mapped[TimestampUpdated]


class Site(Base):
    __tablename__ = "sites"
    __table_args__ = (Index("ix_sites_project_id", "project_id"), {"schema": SCHEMA})

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=lambda: str(uuid4()))
    project_id: Mapped[str] = mapped_column(ForeignKey(f"{SCHEMA}.projects.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    address: Mapped[str | None] = mapped_column(String(255))
    timezone: Mapped[str] = mapped_column(String(100), default="UTC", nullable=False)
    created_at: Mapped[TimestampCreated]
    updated_at: Mapped[TimestampUpdated]


class Device(Base):
    __tablename__ = "devices"
    __table_args__ = (
        UniqueConstraint("serial_number", name="uq_devices_serial_number"),
        Index("ix_devices_project_id", "project_id"),
        Index("ix_devices_site_id", "site_id"),
        {"schema": SCHEMA},
    )

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=lambda: str(uuid4()))
    project_id: Mapped[str] = mapped_column(ForeignKey(f"{SCHEMA}.projects.id", ondelete="CASCADE"), nullable=False)
    site_id: Mapped[str | None] = mapped_column(ForeignKey(f"{SCHEMA}.sites.id", ondelete="SET NULL"))
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    serial_number: Mapped[str] = mapped_column(String(120), nullable=False)
    type: Mapped[str] = mapped_column(String(80), nullable=False)
    status: Mapped[DeviceStatus] = mapped_column(
        Enum(DeviceStatus, name="device_status", schema=SCHEMA), default=DeviceStatus.offline, nullable=False
    )
    last_seen: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    metadata_json: Mapped[dict | None] = mapped_column(JSONB().with_variant(JSON(), "sqlite"))
    created_at: Mapped[TimestampCreated]
    updated_at: Mapped[TimestampUpdated]


class DeviceKey(Base):
    __tablename__ = "device_keys"
    __table_args__ = (Index("ix_device_keys_device_id", "device_id"), {"schema": SCHEMA})

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=lambda: str(uuid4()))
    device_id: Mapped[str] = mapped_column(ForeignKey(f"{SCHEMA}.devices.id", ondelete="CASCADE"), nullable=False)
    key_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[TimestampCreated]


class Telemetry(Base):
    __tablename__ = "telemetry"
    __table_args__ = (
        Index("ix_telemetry_device_ts", "device_id", "ts"),
        Index("ix_telemetry_ts", "ts"),
        {"schema": SCHEMA},
    )

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=lambda: str(uuid4()))
    device_id: Mapped[str] = mapped_column(ForeignKey(f"{SCHEMA}.devices.id", ondelete="CASCADE"), nullable=False)
    ts: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    status: Mapped[DeviceStatus] = mapped_column(
        Enum(DeviceStatus, name="telemetry_device_status", schema=SCHEMA), nullable=False
    )
    metrics: Mapped[dict] = mapped_column(JSONB().with_variant(JSON(), "sqlite"), nullable=False)
    raw_payload: Mapped[dict | None] = mapped_column(JSONB().with_variant(JSON(), "sqlite"))
    created_at: Mapped[TimestampCreated]


class Command(Base):
    __tablename__ = "commands"
    __table_args__ = (
        Index("ix_commands_device_id", "device_id"),
        Index("ix_commands_issued_by", "issued_by"),
        {"schema": SCHEMA},
    )

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=lambda: str(uuid4()))
    device_id: Mapped[str] = mapped_column(ForeignKey(f"{SCHEMA}.devices.id", ondelete="CASCADE"), nullable=False)
    issued_by: Mapped[str] = mapped_column(ForeignKey(f"{SCHEMA}.users.id", ondelete="SET NULL"), nullable=True)
    command_type: Mapped[str] = mapped_column(String(80), nullable=False)
    payload: Mapped[dict] = mapped_column(JSONB().with_variant(JSON(), "sqlite"), nullable=False)
    status: Mapped[CommandStatus] = mapped_column(
        Enum(CommandStatus, name="command_status", schema=SCHEMA), default=CommandStatus.queued, nullable=False
    )
    issued_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class CommandResult(Base):
    __tablename__ = "command_results"
    __table_args__ = (Index("ix_command_results_command_id", "command_id"), {"schema": SCHEMA})

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=lambda: str(uuid4()))
    command_id: Mapped[str] = mapped_column(ForeignKey(f"{SCHEMA}.commands.id", ondelete="CASCADE"), nullable=False)
    device_id: Mapped[str] = mapped_column(ForeignKey(f"{SCHEMA}.devices.id", ondelete="CASCADE"), nullable=False)
    received_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    success: Mapped[bool] = mapped_column(Boolean, nullable=False)
    response: Mapped[dict | None] = mapped_column(JSONB().with_variant(JSON(), "sqlite"))
    error: Mapped[str | None] = mapped_column(Text)


class Event(Base):
    __tablename__ = "events"
    __table_args__ = (
        Index("ix_events_project_id", "project_id"),
        Index("ix_events_device_id", "device_id"),
        Index("ix_events_created_at", "created_at"),
        {"schema": SCHEMA},
    )

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=lambda: str(uuid4()))
    project_id: Mapped[str] = mapped_column(ForeignKey(f"{SCHEMA}.projects.id", ondelete="CASCADE"), nullable=False)
    device_id: Mapped[str | None] = mapped_column(ForeignKey(f"{SCHEMA}.devices.id", ondelete="SET NULL"))
    severity: Mapped[EventSeverity] = mapped_column(
        Enum(EventSeverity, name="event_severity", schema=SCHEMA), default=EventSeverity.info, nullable=False
    )
    event_type: Mapped[str] = mapped_column(String(100), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    payload: Mapped[dict | None] = mapped_column(JSONB().with_variant(JSON(), "sqlite"))
    created_at: Mapped[TimestampCreated]


class LabTestTemplate(Base):
    __tablename__ = "lab_test_templates"
    __table_args__ = {"schema": SCHEMA}

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=lambda: str(uuid4()))
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    component_type: Mapped[str] = mapped_column(String(100), nullable=False)
    fields_json: Mapped[dict] = mapped_column(JSONB().with_variant(JSON(), "sqlite"), nullable=False)
    created_at: Mapped[TimestampCreated]
    updated_at: Mapped[TimestampUpdated]


class LabTest(Base):
    __tablename__ = "lab_tests"
    __table_args__ = (
        Index("ix_lab_tests_project_id", "project_id"),
        Index("ix_lab_tests_site_id", "site_id"),
        Index("ix_lab_tests_device_id", "device_id"),
        {"schema": SCHEMA},
    )

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=lambda: str(uuid4()))
    project_id: Mapped[str] = mapped_column(ForeignKey(f"{SCHEMA}.projects.id", ondelete="CASCADE"), nullable=False)
    site_id: Mapped[str | None] = mapped_column(ForeignKey(f"{SCHEMA}.sites.id", ondelete="SET NULL"))
    device_id: Mapped[str | None] = mapped_column(ForeignKey(f"{SCHEMA}.devices.id", ondelete="SET NULL"))
    test_type: Mapped[str] = mapped_column(String(120), nullable=False)
    instrument: Mapped[str] = mapped_column(String(200), nullable=False)
    notes: Mapped[str | None] = mapped_column(Text)
    tested_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    created_by: Mapped[str | None] = mapped_column(ForeignKey(f"{SCHEMA}.users.id", ondelete="SET NULL"))
    created_at: Mapped[TimestampCreated]
    updated_at: Mapped[TimestampUpdated]


class LabTestMeasurement(Base):
    __tablename__ = "lab_test_measurements"
    __table_args__ = (Index("ix_lab_test_measurements_lab_test_id", "lab_test_id"), {"schema": SCHEMA})

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=lambda: str(uuid4()))
    lab_test_id: Mapped[str] = mapped_column(ForeignKey(f"{SCHEMA}.lab_tests.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    unit: Mapped[str | None] = mapped_column(String(30))
    value: Mapped[float] = mapped_column(Float, nullable=False)
    sequence: Mapped[int] = mapped_column(Integer, default=1, nullable=False)


class Ticket(Base):
    __tablename__ = "tickets"
    __table_args__ = (
        Index("ix_tickets_project_id", "project_id"),
        Index("ix_tickets_device_id", "device_id"),
        Index("ix_tickets_status", "status"),
        {"schema": SCHEMA},
    )

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=lambda: str(uuid4()))
    project_id: Mapped[str] = mapped_column(ForeignKey(f"{SCHEMA}.projects.id", ondelete="CASCADE"), nullable=False)
    device_id: Mapped[str | None] = mapped_column(ForeignKey(f"{SCHEMA}.devices.id", ondelete="SET NULL"))
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[TicketStatus] = mapped_column(
        Enum(TicketStatus, name="ticket_status", schema=SCHEMA), default=TicketStatus.open, nullable=False
    )
    priority: Mapped[TicketPriority] = mapped_column(
        Enum(TicketPriority, name="ticket_priority", schema=SCHEMA), default=TicketPriority.medium, nullable=False
    )
    created_by: Mapped[str | None] = mapped_column(ForeignKey(f"{SCHEMA}.users.id", ondelete="SET NULL"))
    assigned_to: Mapped[str | None] = mapped_column(ForeignKey(f"{SCHEMA}.users.id", ondelete="SET NULL"))
    closed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[TimestampCreated]
    updated_at: Mapped[TimestampUpdated]


class TicketComment(Base):
    __tablename__ = "ticket_comments"
    __table_args__ = (Index("ix_ticket_comments_ticket_id", "ticket_id"), {"schema": SCHEMA})

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=lambda: str(uuid4()))
    ticket_id: Mapped[str] = mapped_column(ForeignKey(f"{SCHEMA}.tickets.id", ondelete="CASCADE"), nullable=False)
    user_id: Mapped[str | None] = mapped_column(ForeignKey(f"{SCHEMA}.users.id", ondelete="SET NULL"))
    comment: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[TimestampCreated]
