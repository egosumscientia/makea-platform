"""Initial makeautomatic schema

Revision ID: 20260301_0001
Revises:
Create Date: 2026-03-01
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = "20260301_0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

SCHEMA = "makeautomatic"


def upgrade() -> None:
    op.execute(sa.text(f"CREATE SCHEMA IF NOT EXISTS {SCHEMA}"))

    role_name = sa.Enum("admin", "technician", "viewer", name="role_name", schema=SCHEMA)
    device_status = sa.Enum("OK", "WARNING", "ERROR", "OFFLINE", name="device_status", schema=SCHEMA)
    telemetry_device_status = sa.Enum("OK", "WARNING", "ERROR", "OFFLINE", name="telemetry_device_status", schema=SCHEMA)
    command_status = sa.Enum("queued", "sent", "ack", "failed", name="command_status", schema=SCHEMA)
    event_severity = sa.Enum("info", "warning", "critical", name="event_severity", schema=SCHEMA)
    ticket_status = sa.Enum("open", "in_progress", "closed", name="ticket_status", schema=SCHEMA)
    ticket_priority = sa.Enum("low", "medium", "high", "urgent", name="ticket_priority", schema=SCHEMA)

    bind = op.get_bind()
    role_name.create(bind, checkfirst=True)
    device_status.create(bind, checkfirst=True)
    telemetry_device_status.create(bind, checkfirst=True)
    command_status.create(bind, checkfirst=True)
    event_severity.create(bind, checkfirst=True)
    ticket_status.create(bind, checkfirst=True)
    ticket_priority.create(bind, checkfirst=True)

    op.create_table(
        "roles",
        sa.Column("id", postgresql.UUID(as_uuid=False), primary_key=True),
        sa.Column("name", role_name, nullable=False, unique=True),
        sa.Column("description", sa.String(length=255)),
        schema=SCHEMA,
    )

    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=False), primary_key=True),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("full_name", sa.String(length=255)),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("last_login", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("email", name="uq_users_email"),
        schema=SCHEMA,
    )

    op.create_table(
        "user_roles",
        sa.Column("user_id", postgresql.UUID(as_uuid=False), sa.ForeignKey(f"{SCHEMA}.users.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("role_id", postgresql.UUID(as_uuid=False), sa.ForeignKey(f"{SCHEMA}.roles.id", ondelete="CASCADE"), primary_key=True),
        schema=SCHEMA,
    )

    op.create_table(
        "clients",
        sa.Column("id", postgresql.UUID(as_uuid=False), primary_key=True),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("code", sa.String(length=50), nullable=False),
        sa.Column("industry", sa.String(length=120)),
        sa.Column("contact_email", sa.String(length=255)),
        sa.Column("contact_phone", sa.String(length=30)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("code", name="uq_clients_code"),
        schema=SCHEMA,
    )

    op.create_table(
        "projects",
        sa.Column("id", postgresql.UUID(as_uuid=False), primary_key=True),
        sa.Column("client_id", postgresql.UUID(as_uuid=False), sa.ForeignKey(f"{SCHEMA}.clients.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("description", sa.Text()),
        sa.Column("status", sa.String(length=50), nullable=False, server_default="active"),
        sa.Column("start_date", sa.Date()),
        sa.Column("end_date", sa.Date()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        schema=SCHEMA,
    )
    op.create_index("ix_projects_client_id", "projects", ["client_id"], schema=SCHEMA)

    op.create_table(
        "sites",
        sa.Column("id", postgresql.UUID(as_uuid=False), primary_key=True),
        sa.Column("project_id", postgresql.UUID(as_uuid=False), sa.ForeignKey(f"{SCHEMA}.projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("address", sa.String(length=255)),
        sa.Column("timezone", sa.String(length=100), nullable=False, server_default="UTC"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        schema=SCHEMA,
    )
    op.create_index("ix_sites_project_id", "sites", ["project_id"], schema=SCHEMA)

    op.create_table(
        "devices",
        sa.Column("id", postgresql.UUID(as_uuid=False), primary_key=True),
        sa.Column("project_id", postgresql.UUID(as_uuid=False), sa.ForeignKey(f"{SCHEMA}.projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("site_id", postgresql.UUID(as_uuid=False), sa.ForeignKey(f"{SCHEMA}.sites.id", ondelete="SET NULL")),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("serial_number", sa.String(length=120), nullable=False),
        sa.Column("type", sa.String(length=80), nullable=False),
        sa.Column("status", device_status, nullable=False, server_default="OFFLINE"),
        sa.Column("last_seen", sa.DateTime(timezone=True)),
        sa.Column("metadata_json", postgresql.JSONB(astext_type=sa.Text())),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("serial_number", name="uq_devices_serial_number"),
        schema=SCHEMA,
    )
    op.create_index("ix_devices_project_id", "devices", ["project_id"], schema=SCHEMA)
    op.create_index("ix_devices_site_id", "devices", ["site_id"], schema=SCHEMA)

    op.create_table(
        "device_keys",
        sa.Column("id", postgresql.UUID(as_uuid=False), primary_key=True),
        sa.Column("device_id", postgresql.UUID(as_uuid=False), sa.ForeignKey(f"{SCHEMA}.devices.id", ondelete="CASCADE"), nullable=False),
        sa.Column("key_hash", sa.String(length=255), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("expires_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        schema=SCHEMA,
    )
    op.create_index("ix_device_keys_device_id", "device_keys", ["device_id"], schema=SCHEMA)

    op.create_table(
        "telemetry",
        sa.Column("id", postgresql.UUID(as_uuid=False), primary_key=True),
        sa.Column("device_id", postgresql.UUID(as_uuid=False), sa.ForeignKey(f"{SCHEMA}.devices.id", ondelete="CASCADE"), nullable=False),
        sa.Column("ts", sa.DateTime(timezone=True), nullable=False),
        sa.Column("status", telemetry_device_status, nullable=False),
        sa.Column("metrics", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("raw_payload", postgresql.JSONB(astext_type=sa.Text())),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        schema=SCHEMA,
    )
    op.create_index("ix_telemetry_device_ts", "telemetry", ["device_id", "ts"], schema=SCHEMA)
    op.create_index("ix_telemetry_ts", "telemetry", ["ts"], schema=SCHEMA)

    op.create_table(
        "commands",
        sa.Column("id", postgresql.UUID(as_uuid=False), primary_key=True),
        sa.Column("device_id", postgresql.UUID(as_uuid=False), sa.ForeignKey(f"{SCHEMA}.devices.id", ondelete="CASCADE"), nullable=False),
        sa.Column("issued_by", postgresql.UUID(as_uuid=False), sa.ForeignKey(f"{SCHEMA}.users.id", ondelete="SET NULL")),
        sa.Column("command_type", sa.String(length=80), nullable=False),
        sa.Column("payload", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("status", command_status, nullable=False, server_default="queued"),
        sa.Column("issued_at", sa.DateTime(timezone=True), nullable=False),
        schema=SCHEMA,
    )
    op.create_index("ix_commands_device_id", "commands", ["device_id"], schema=SCHEMA)
    op.create_index("ix_commands_issued_by", "commands", ["issued_by"], schema=SCHEMA)

    op.create_table(
        "command_results",
        sa.Column("id", postgresql.UUID(as_uuid=False), primary_key=True),
        sa.Column("command_id", postgresql.UUID(as_uuid=False), sa.ForeignKey(f"{SCHEMA}.commands.id", ondelete="CASCADE"), nullable=False),
        sa.Column("device_id", postgresql.UUID(as_uuid=False), sa.ForeignKey(f"{SCHEMA}.devices.id", ondelete="CASCADE"), nullable=False),
        sa.Column("received_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("success", sa.Boolean(), nullable=False),
        sa.Column("response", postgresql.JSONB(astext_type=sa.Text())),
        sa.Column("error", sa.Text()),
        schema=SCHEMA,
    )
    op.create_index("ix_command_results_command_id", "command_results", ["command_id"], schema=SCHEMA)

    op.create_table(
        "events",
        sa.Column("id", postgresql.UUID(as_uuid=False), primary_key=True),
        sa.Column("project_id", postgresql.UUID(as_uuid=False), sa.ForeignKey(f"{SCHEMA}.projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("device_id", postgresql.UUID(as_uuid=False), sa.ForeignKey(f"{SCHEMA}.devices.id", ondelete="SET NULL")),
        sa.Column("severity", event_severity, nullable=False, server_default="info"),
        sa.Column("event_type", sa.String(length=100), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("payload", postgresql.JSONB(astext_type=sa.Text())),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        schema=SCHEMA,
    )
    op.create_index("ix_events_project_id", "events", ["project_id"], schema=SCHEMA)
    op.create_index("ix_events_device_id", "events", ["device_id"], schema=SCHEMA)
    op.create_index("ix_events_created_at", "events", ["created_at"], schema=SCHEMA)

    op.create_table(
        "lab_test_templates",
        sa.Column("id", postgresql.UUID(as_uuid=False), primary_key=True),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("component_type", sa.String(length=100), nullable=False),
        sa.Column("fields_json", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        schema=SCHEMA,
    )

    op.create_table(
        "lab_tests",
        sa.Column("id", postgresql.UUID(as_uuid=False), primary_key=True),
        sa.Column("project_id", postgresql.UUID(as_uuid=False), sa.ForeignKey(f"{SCHEMA}.projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("site_id", postgresql.UUID(as_uuid=False), sa.ForeignKey(f"{SCHEMA}.sites.id", ondelete="SET NULL")),
        sa.Column("device_id", postgresql.UUID(as_uuid=False), sa.ForeignKey(f"{SCHEMA}.devices.id", ondelete="SET NULL")),
        sa.Column("test_type", sa.String(length=120), nullable=False),
        sa.Column("instrument", sa.String(length=200), nullable=False),
        sa.Column("notes", sa.Text()),
        sa.Column("tested_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_by", postgresql.UUID(as_uuid=False), sa.ForeignKey(f"{SCHEMA}.users.id", ondelete="SET NULL")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        schema=SCHEMA,
    )
    op.create_index("ix_lab_tests_project_id", "lab_tests", ["project_id"], schema=SCHEMA)
    op.create_index("ix_lab_tests_site_id", "lab_tests", ["site_id"], schema=SCHEMA)
    op.create_index("ix_lab_tests_device_id", "lab_tests", ["device_id"], schema=SCHEMA)

    op.create_table(
        "lab_test_measurements",
        sa.Column("id", postgresql.UUID(as_uuid=False), primary_key=True),
        sa.Column("lab_test_id", postgresql.UUID(as_uuid=False), sa.ForeignKey(f"{SCHEMA}.lab_tests.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("unit", sa.String(length=30)),
        sa.Column("value", sa.Float(), nullable=False),
        sa.Column("sequence", sa.Integer(), nullable=False, server_default="1"),
        schema=SCHEMA,
    )
    op.create_index("ix_lab_test_measurements_lab_test_id", "lab_test_measurements", ["lab_test_id"], schema=SCHEMA)

    op.create_table(
        "tickets",
        sa.Column("id", postgresql.UUID(as_uuid=False), primary_key=True),
        sa.Column("project_id", postgresql.UUID(as_uuid=False), sa.ForeignKey(f"{SCHEMA}.projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("device_id", postgresql.UUID(as_uuid=False), sa.ForeignKey(f"{SCHEMA}.devices.id", ondelete="SET NULL")),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("status", ticket_status, nullable=False, server_default="open"),
        sa.Column("priority", ticket_priority, nullable=False, server_default="medium"),
        sa.Column("created_by", postgresql.UUID(as_uuid=False), sa.ForeignKey(f"{SCHEMA}.users.id", ondelete="SET NULL")),
        sa.Column("assigned_to", postgresql.UUID(as_uuid=False), sa.ForeignKey(f"{SCHEMA}.users.id", ondelete="SET NULL")),
        sa.Column("closed_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        schema=SCHEMA,
    )
    op.create_index("ix_tickets_project_id", "tickets", ["project_id"], schema=SCHEMA)
    op.create_index("ix_tickets_device_id", "tickets", ["device_id"], schema=SCHEMA)
    op.create_index("ix_tickets_status", "tickets", ["status"], schema=SCHEMA)

    op.create_table(
        "ticket_comments",
        sa.Column("id", postgresql.UUID(as_uuid=False), primary_key=True),
        sa.Column("ticket_id", postgresql.UUID(as_uuid=False), sa.ForeignKey(f"{SCHEMA}.tickets.id", ondelete="CASCADE"), nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=False), sa.ForeignKey(f"{SCHEMA}.users.id", ondelete="SET NULL")),
        sa.Column("comment", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        schema=SCHEMA,
    )
    op.create_index("ix_ticket_comments_ticket_id", "ticket_comments", ["ticket_id"], schema=SCHEMA)


def downgrade() -> None:
    for table in [
        "ticket_comments",
        "tickets",
        "lab_test_measurements",
        "lab_tests",
        "lab_test_templates",
        "events",
        "command_results",
        "commands",
        "telemetry",
        "device_keys",
        "devices",
        "sites",
        "projects",
        "clients",
        "user_roles",
        "users",
        "roles",
    ]:
        op.drop_table(table, schema=SCHEMA)

    bind = op.get_bind()
    sa.Enum(name="ticket_priority", schema=SCHEMA).drop(bind, checkfirst=True)
    sa.Enum(name="ticket_status", schema=SCHEMA).drop(bind, checkfirst=True)
    sa.Enum(name="event_severity", schema=SCHEMA).drop(bind, checkfirst=True)
    sa.Enum(name="command_status", schema=SCHEMA).drop(bind, checkfirst=True)
    sa.Enum(name="telemetry_device_status", schema=SCHEMA).drop(bind, checkfirst=True)
    sa.Enum(name="device_status", schema=SCHEMA).drop(bind, checkfirst=True)
    sa.Enum(name="role_name", schema=SCHEMA).drop(bind, checkfirst=True)

    op.execute(sa.text(f"DROP SCHEMA IF EXISTS {SCHEMA} CASCADE"))
