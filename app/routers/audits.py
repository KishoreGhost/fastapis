from __future__ import annotations

import asyncio
import logging
import uuid

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import AsyncSessionLocal, get_async_session
from app.deps.auth import get_current_user
from app.models import Audit, AuditStatus, User
from app.schemas.audit import AuditCreate, AuditResponse, AuditUpdate
from app.services.audit_service import AuditService


logger = logging.getLogger(__name__)
router = APIRouter(prefix="/audits", tags=["audits"])
audit_service = AuditService()


async def process_audit_in_background(audit_id: uuid.UUID) -> None:
    async with AsyncSessionLocal() as bg_session:
        await audit_service.complete_audit(bg_session, audit_id)


@router.post("", response_model=AuditResponse, status_code=status.HTTP_201_CREATED)
async def create_audit(
    payload: AuditCreate,
    background_tasks: BackgroundTasks,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_user),
) -> AuditResponse:
    logger.info("Request object received for /audits: user_id=%s", current_user.id)
    logger.info("Pydantic validation passed for project=%s", payload.project_name)

    audit = Audit(
        user_id=current_user.id,
        project_name=payload.project_name,
        technical_debt=payload.technical_debt,
        file_list=payload.file_list,
        dependency_list=payload.dependency_list,
        status=AuditStatus.PROCESSING,
    )
    session.add(audit)
    await session.commit()
    await session.refresh(audit)
    logger.info("Audit persisted via SQLAlchemy session: audit_id=%s", audit.id)

    try:
        audit.report_data = await asyncio.wait_for(audit_service.build_health_report(audit), timeout=10)
        audit.status = AuditStatus.COMPLETED
        await session.commit()
        await session.refresh(audit)
    except TimeoutError:
        logger.warning("LLM response timeout > 10s for audit_id=%s; moved to background task", audit.id)
        background_tasks.add_task(process_audit_in_background, audit.id)
    except Exception as exc:
        audit.status = AuditStatus.FAILED
        await session.commit()
        raise HTTPException(status_code=500, detail=f"Failed to generate audit report: {exc}") from exc

    logger.info("JSON response ready for audit_id=%s", audit.id)
    return audit


@router.get("", response_model=list[AuditResponse])
async def list_audits(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_user),
) -> list[AuditResponse]:
    query = (
        select(Audit)
        .where(Audit.user_id == current_user.id)
        .order_by(Audit.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    result = await session.execute(query)
    return list(result.scalars().all())


@router.patch("/{audit_id}", response_model=AuditResponse)
async def update_audit(
    audit_id: uuid.UUID,
    payload: AuditUpdate,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_user),
) -> AuditResponse:
    result = await session.execute(
        select(Audit).where(Audit.id == audit_id, Audit.user_id == current_user.id)
    )
    audit = result.scalar_one_or_none()
    if audit is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Audit not found")

    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(audit, field, value)

    await session.commit()
    await session.refresh(audit)
    return audit


@router.delete("/{audit_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_audit(
    audit_id: uuid.UUID,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_user),
) -> None:
    result = await session.execute(
        select(Audit).where(Audit.id == audit_id, Audit.user_id == current_user.id)
    )
    audit = result.scalar_one_or_none()
    if audit is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Audit not found")

    await session.delete(audit)
    await session.commit()
