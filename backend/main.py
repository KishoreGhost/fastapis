from __future__ import annotations

import os
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from database import AsyncSessionLocal, Base, engine, get_db_session, wait_for_database
from models import Audit, AuditStatus, User
from schemas import AuditCreate, AuditOut, HealthResponse
from services.ai_audit import AIAuditService


api = FastAPI(title="DevAudit Pro API", version="1.0.0")
ai_service = AIAuditService()

frontend_origin = os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")
api.add_middleware(
    CORSMiddleware,
    allow_origins=[frontend_origin, "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@api.on_event("startup")
async def startup_event() -> None:
    await wait_for_database()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as session:
        demo_email = os.getenv("DEMO_USER_EMAIL", "demo@devaudit.pro")
        existing = await session.execute(select(User).where(User.email == demo_email))
        user = existing.scalar_one_or_none()
        if user is None:
            session.add(User(email=demo_email, full_name="Demo User"))
            await session.commit()


@api.get("/health", response_model=HealthResponse)
async def health_check(db: Annotated[AsyncSession, Depends(get_db_session)]) -> HealthResponse:
    try:
        await db.execute(text("SELECT 1"))
        return HealthResponse(status="ok", database="connected")
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Database unavailable: {exc}",
        ) from exc


@api.post("/audits", response_model=AuditOut, status_code=status.HTTP_201_CREATED)
async def create_audit(
    payload: AuditCreate,
    db: Annotated[AsyncSession, Depends(get_db_session)],
) -> AuditOut:
    demo_email = os.getenv("DEMO_USER_EMAIL", "demo@devaudit.pro")
    result = await db.execute(select(User).where(User.email == demo_email))
    user = result.scalar_one_or_none()
    if user is None:
        raise HTTPException(status_code=500, detail="Demo user not initialized")

    audit = Audit(
        user_id=user.id,
        project_name=payload.project_name,
        repo_url_or_path=str(payload.repo_url_or_path),
        tech_stack=payload.tech_stack,
        project_description=payload.project_description,
        status=AuditStatus.PROCESSING,
    )
    db.add(audit)
    await db.commit()
    await db.refresh(audit)

    try:
        report = await ai_service.generate_report(
            project_name=audit.project_name,
            tech_stack=audit.tech_stack,
            project_description=audit.project_description,
        )
        audit.report_data = report
        audit.status = AuditStatus.COMPLETED
    except Exception:  # noqa: BLE001
        audit.status = AuditStatus.FAILED
        audit.report_data = {"summary": "AI analysis failed", "risks": [], "opportunities": []}

    await db.commit()
    await db.refresh(audit)
    return audit


@api.get("/audits", response_model=list[AuditOut])
async def list_audits(
    db: Annotated[AsyncSession, Depends(get_db_session)],
) -> list[AuditOut]:
    result = await db.execute(select(Audit).order_by(Audit.created_at.desc()))
    return list(result.scalars().all())


@api.get("/audits/stats")
async def audit_stats(db: Annotated[AsyncSession, Depends(get_db_session)]) -> dict[str, float | int]:
    total_result = await db.execute(select(func.count(Audit.id)))
    total = int(total_result.scalar_one() or 0)

    audits_result = await db.execute(select(Audit.report_data, Audit.status))
    rows = audits_result.all()

    security_scores: list[int] = []
    pending_issues_total = 0
    for report_data, status_value in rows:
        if status_value != AuditStatus.COMPLETED or not report_data:
            continue
        metrics = report_data.get("metrics", {})
        security_score = metrics.get("security_score")
        pending_issues = metrics.get("pending_issues")
        if isinstance(security_score, int):
            security_scores.append(security_score)
        if isinstance(pending_issues, int):
            pending_issues_total += pending_issues

    average_security = round(sum(security_scores) / len(security_scores), 2) if security_scores else 0.0
    return {
        "total_audits": total,
        "average_security_score": average_security,
        "pending_issues": pending_issues_total,
    }
