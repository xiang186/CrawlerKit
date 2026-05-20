from typing import Any

from pydantic import BaseModel

from app.models import JobStatus


class ParamDefinitionSchema(BaseModel):
    name: str
    label: str
    type: str
    required: bool
    default: Any = None
    min: int | None = None
    max: int | None = None
    options: list[str] | None = None


class CrawlerInfoSchema(BaseModel):
    name: str
    label: str
    description: str
    params: list[ParamDefinitionSchema]


class CreateJobRequest(BaseModel):
    crawler_name: str
    params: dict[str, Any]


class JobStatusResponse(BaseModel):
    job_id: str
    status: JobStatus
    progress: int
    error_message: str | None = None
    result_filename: str | None = None
