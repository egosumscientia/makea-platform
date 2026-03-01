import enum


class RoleName(str, enum.Enum):
    admin = "admin"
    technician = "technician"
    viewer = "viewer"


class DeviceStatus(str, enum.Enum):
    ok = "OK"
    warning = "WARNING"
    error = "ERROR"
    offline = "OFFLINE"


class CommandStatus(str, enum.Enum):
    queued = "queued"
    sent = "sent"
    ack = "ack"
    failed = "failed"


class EventSeverity(str, enum.Enum):
    info = "info"
    warning = "warning"
    critical = "critical"


class TicketStatus(str, enum.Enum):
    open = "open"
    in_progress = "in_progress"
    closed = "closed"


class TicketPriority(str, enum.Enum):
    low = "low"
    medium = "medium"
    high = "high"
    urgent = "urgent"
