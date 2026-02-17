from __future__ import annotations

import asyncio
import random
from typing import Any


class AIAuditService:
    async def generate_report(
        self,
        *,
        project_name: str,
        tech_stack: list[str],
        project_description: str,
    ) -> dict[str, Any]:
        await asyncio.sleep(1.2)

        seed_value = len(project_name) + len(project_description) + len(tech_stack)
        random.seed(seed_value)

        security_score = random.randint(52, 94)
        code_quality_score = random.randint(48, 96)
        pending_issues = max(1, 16 - ((security_score + code_quality_score) // 15))

        risk_level = "Critical"
        if security_score >= 80 and code_quality_score >= 80:
            risk_level = "Optimized"
        elif security_score >= 65 and code_quality_score >= 65:
            risk_level = "Moderate"

        return {
            "summary": f"{project_name} shows a {risk_level.lower()} risk profile.",
            "risks": [
                "Dependency version drift may introduce CVEs.",
                "Inconsistent validation and exception handling increase defect risk.",
            ],
            "opportunities": [
                "Add automated SAST and dependency scanning in CI.",
                "Enforce typed interfaces and contract tests for core modules.",
            ],
            "metrics": {
                "security_score": security_score,
                "code_quality_score": code_quality_score,
                "pending_issues": pending_issues,
                "risk_level": risk_level,
            },
            "breakdown": [
                {"name": "Architecture", "score": random.randint(50, 95)},
                {"name": "Security", "score": security_score},
                {"name": "Testing", "score": random.randint(45, 92)},
                {"name": "Maintainability", "score": code_quality_score},
            ],
        }
