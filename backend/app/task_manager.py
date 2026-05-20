import asyncio
from datetime import datetime

from app.models import CrawlerJob, JobStatus


class TaskManager:
    def __init__(self) -> None:
        self._jobs: dict[str, CrawlerJob] = {}
        self._lock = asyncio.Lock()

    async def create_job(self, crawler_name: str, params: dict) -> CrawlerJob:
        job = CrawlerJob(crawler_name=crawler_name, params=params)
        async with self._lock:
            self._jobs[job.job_id] = job
        return job

    async def get_job(self, job_id: str) -> CrawlerJob | None:
        async with self._lock:
            return self._jobs.get(job_id)

    async def update_status(self, job_id: str, status: JobStatus, **kwargs) -> None:
        async with self._lock:
            job = self._jobs.get(job_id)
            if job is None:
                return
            job.status = status
            for key in ("progress", "result_path", "error_message", "completed_at"):
                if key in kwargs:
                    setattr(job, key, kwargs[key])
            if status in (JobStatus.COMPLETED, JobStatus.FAILED) and job.completed_at is None:
                job.completed_at = kwargs.get("completed_at", datetime.utcnow())
