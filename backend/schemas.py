from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, HttpUrl

from models import AuditStatus


class AuditCreate(BaseModel):
    project_name: str = Field(min_length=2, max_length=200)
    repo_url_or_path: str | HttpUrl = Field(min_length=3, max_length=500)
    tech_stack: list[str] = Field(default_factory=list)
    project_description: str = Field(min_length=10, max_length=10000)


class AuditOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    project_name: str
    repo_url_or_path: str
    tech_stack: list[str]
    project_description: str
    status: AuditStatus
    report_data: dict[str, Any] | None
    created_at: datetime
    updated_at: datetime


class HealthResponse(BaseModel):
    status: str
    database: str
