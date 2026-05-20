"""
异步任务执行器：负责在后台运行爬虫插件并更新任务状态。
"""
import asyncio
import logging

from app.models import CrawlerJob, JobStatus
from app.task_manager import TaskManager

logger = logging.getLogger(__name__)


async def execute_job(
    job: CrawlerJob,
    task_manager: TaskManager,
    plugin,
    output_dir: str,
) -> None:
    """异步执行爬虫任务，更新任务状态。"""
    await task_manager.update_status(job.job_id, JobStatus.RUNNING)

    # 获取当前事件循环，供线程内的 progress_callback 使用
    loop = asyncio.get_event_loop()

    def progress_callback(n: int) -> None:
        """从爬虫线程安全地更新进度到事件循环。"""
        asyncio.run_coroutine_threadsafe(
            task_manager.update_status(job.job_id, JobStatus.RUNNING, progress=n),
            loop,
        )

    # 将 job_id 注入 params，供插件生成文件名使用
    params = {**job.params, "_job_id": job.job_id}

    try:
        result_path = await plugin.run(params, output_dir, progress_callback)
        await task_manager.update_status(
            job.job_id,
            JobStatus.COMPLETED,
            result_path=result_path,
            progress=job.params.get("count", 0),
        )
        logger.info("任务 %s 完成，结果文件：%s", job.job_id, result_path)
    except Exception as exc:
        logger.exception("任务 %s 执行失败：%s", job.job_id, exc)
        await task_manager.update_status(
            job.job_id,
            JobStatus.FAILED,
            error_message=str(exc),
        )
