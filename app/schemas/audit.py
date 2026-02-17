from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from app.models.audit import AuditStatus


class AuditCreate(BaseModel):
    project_name: str = Field(min_length=2, max_length=200)
    technical_debt: str = Field(min_length=10, max_length=20000)
    file_list: list[str] = Field(default_factory=list)
    dependency_list: list[str] = Field(default_factory=list)


class AuditUpdate(BaseModel):
    notes: str | None = Field(default=None, max_length=20000)
    status: AuditStatus | None = None


class AuditResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    project_name: str
    technical_debt: str
    file_list: list[str]
    dependency_list: list[str]
    notes: str | None
    status: AuditStatus
    report_data: dict[str, Any] | None
    created_at: datetime
    updated_at: datetime
