import asyncio
import os
from pathlib import Path

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from app.executor import execute_job
from app.models import ParamDefinition
from app.plugin_registry import PluginRegistry
from app.schemas import (
    CrawlerInfoSchema,
    CreateJobRequest,
    JobStatusResponse,
    ParamDefinitionSchema,
)
from app.task_manager import TaskManager

# ---------------------------------------------------------------------------
# Application setup
# ---------------------------------------------------------------------------

app = FastAPI(title="CrawlerKit API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

registry = PluginRegistry()
task_manager = TaskManager()

RESULTS_DIR = os.environ.get("RESULTS_DIR", "/app/results")


# ---------------------------------------------------------------------------
# Startup: register plugins
# ---------------------------------------------------------------------------

@app.on_event("startup")
async def startup_event() -> None:
    import logging
    _logger = logging.getLogger(__name__)
    os.makedirs(RESULTS_DIR, exist_ok=True)
    try:
        from app.plugins.zhihu_plugin import ZhihuCrawlerPlugin
        registry.register(ZhihuCrawlerPlugin())
        _logger.info("已注册插件：ZhihuCrawlerPlugin")
    except Exception as exc:
        _logger.error("注册 ZhihuCrawlerPlugin 失败：%s", exc, exc_info=True)


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------

def _param_def_to_schema(p: ParamDefinition) -> ParamDefinitionSchema:
    return ParamDefinitionSchema(
        name=p.name,
        label=p.label,
        type=p.type,
        required=p.required,
        default=p.default,
        min=p.min,
        max=p.max,
        options=p.options,
    )


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.get("/api/crawlers", response_model=list[CrawlerInfoSchema])
async def list_crawlers() -> list[CrawlerInfoSchema]:
    return [
        CrawlerInfoSchema(
            name=plugin.name,
            label=plugin.label,
            description=plugin.description,
            params=[_param_def_to_schema(p) for p in plugin.params],
        )
        for plugin in registry.list_all()
    ]


@app.post("/api/jobs")
async def create_job(request: CreateJobRequest) -> dict[str, str]:
    plugin = registry.get(request.crawler_name)
    if plugin is None:
        raise HTTPException(status_code=400, detail=f"Unknown crawler: {request.crawler_name}")

    # Validate cookie
    cookie = request.params.get("cookie", "")
    if not cookie or not str(cookie).strip():
        raise HTTPException(status_code=400, detail="params.cookie is required and must not be empty")

    # Validate count
    count = request.params.get("count")
    if count is not None:
        try:
            count_int = int(count)
        except (TypeError, ValueError):
            raise HTTPException(status_code=400, detail="params.count must be an integer")
        if not (1 <= count_int <= 500):
            raise HTTPException(status_code=400, detail="params.count must be between 1 and 500")

    job = await task_manager.create_job(request.crawler_name, request.params)
    asyncio.create_task(
        execute_job(job, task_manager, plugin, RESULTS_DIR)
    )
    return {"job_id": job.job_id}


@app.get("/api/jobs/{job_id}", response_model=JobStatusResponse)
async def get_job_status(job_id: str) -> JobStatusResponse:
    job = await task_manager.get_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail=f"Job not found: {job_id}")

    result_filename: str | None = None
    if job.result_path:
        result_filename = Path(job.result_path).name

    return JobStatusResponse(
        job_id=job.job_id,
        status=job.status,
        progress=job.progress,
        error_message=job.error_message,
        result_filename=result_filename,
    )


_CONTENT_TYPES: dict[str, str] = {
    ".csv": "text/csv",
    ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
}


@app.get("/api/jobs/{job_id}/download")
async def download_result(job_id: str) -> FileResponse:
    job = await task_manager.get_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail=f"Job not found: {job_id}")

    if not job.result_path or not Path(job.result_path).is_file():
        raise HTTPException(status_code=404, detail="Result file not found")

    file_path = Path(job.result_path)
    suffix = file_path.suffix.lower()
    media_type = _CONTENT_TYPES.get(suffix, "application/octet-stream")

    return FileResponse(
        path=str(file_path),
        media_type=media_type,
        filename=file_path.name,
        headers={
            "Content-Disposition": f'attachment; filename="{file_path.name}"',
        },
    )


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=False)
