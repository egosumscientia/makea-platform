from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps import get_current_user, require_roles
from app.db.session import get_db
from app.models.entities import Device, Project, Ticket, TicketComment, User
from app.models.enums import RoleName
from app.schemas.tickets import TicketCommentCreate, TicketCommentOut, TicketCreate, TicketOut

router = APIRouter()


@router.get("", response_model=list[TicketOut])
async def list_tickets(
    db: AsyncSession = Depends(get_db),
    _: object = Depends(require_roles(RoleName.admin, RoleName.technician, RoleName.viewer)),
) -> list[TicketOut]:
    result = await db.execute(select(Ticket).order_by(Ticket.created_at.desc()))
    return list(result.scalars().all())


@router.post("", response_model=TicketOut, status_code=status.HTTP_201_CREATED)
async def create_ticket(
    payload: TicketCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    _: object = Depends(require_roles(RoleName.admin, RoleName.technician)),
) -> TicketOut:
    project = await db.execute(select(Project).where(Project.id == payload.project_id))
    if not project.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Project not found")

    if payload.device_id:
        device = await db.execute(select(Device).where(Device.id == payload.device_id))
        if not device.scalar_one_or_none():
            raise HTTPException(status_code=404, detail="Device not found")

    ticket = Ticket(
        project_id=payload.project_id,
        device_id=payload.device_id,
        title=payload.title,
        description=payload.description,
        priority=payload.priority,
        created_by=current_user.id,
    )
    db.add(ticket)
    await db.commit()
    await db.refresh(ticket)
    return ticket


@router.post("/{ticket_id}/comments", response_model=TicketCommentOut, status_code=status.HTTP_201_CREATED)
async def create_ticket_comment(
    ticket_id: str,
    payload: TicketCommentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    _: object = Depends(require_roles(RoleName.admin, RoleName.technician, RoleName.viewer)),
) -> TicketCommentOut:
    ticket_result = await db.execute(select(Ticket).where(Ticket.id == ticket_id))
    ticket = ticket_result.scalar_one_or_none()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    comment = TicketComment(ticket_id=ticket_id, user_id=current_user.id, comment=payload.comment)
    db.add(comment)
    await db.commit()
    await db.refresh(comment)
    return comment
