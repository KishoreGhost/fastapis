from __future__ import annotations

import asyncio
import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.audit import Audit, AuditStatus


class AuditService:
    async def build_health_report(self, audit: Audit) -> dict[str, Any]:
        # Simulates an LLM call; replace with OpenAI/Gemini SDK integration.
        await asyncio.sleep(0.2)

        security_score = max(35, 95 - (len(audit.dependency_list) // 2))
        quality_score = max(40, 90 - (len(audit.file_list) // 3))

        return {
            "summary": f"{audit.project_name} has moderate technical debt with improvement potential.",
            "risks": [
                "Unpinned dependencies may introduce supply-chain instability.",
                "Missing static security checks can allow regressions into production.",
            ],
            "opportunities": [
                "Automate dependency updates and vulnerability scanning.",
                "Add CI gates for linting, typing, and test coverage thresholds.",
            ],
            "charts": {
                "code_quality": quality_score,
                "security": security_score,
            },
        }

    async def complete_audit(self, session: AsyncSession, audit_id: uuid.UUID) -> None:
        result = await session.execute(select(Audit).where(Audit.id == audit_id))
        audit = result.scalar_one_or_none()
        if audit is None:
            return

        try:
            report = await self.build_health_report(audit)
            audit.report_data = report
            audit.status = AuditStatus.COMPLETED
        except Exception:
            audit.status = AuditStatus.FAILED

        await session.commit()
