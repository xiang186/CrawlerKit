from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable
import uuid


@dataclass
class ParamDefinition:
    name: str
    label: str
    type: str  # "string" | "integer" | "select"
    required: bool
    default: Any = None
    min: int | None = None
    max: int | None = None
    options: list[str] | None = None


class CrawlerPlugin(ABC):
    @property
    @abstractmethod
    def name(self) -> str: ...

    @property
    @abstractmethod
    def label(self) -> str: ...

    @property
    @abstractmethod
    def description(self) -> str: ...

    @property
    @abstractmethod
    def params(self) -> list[ParamDefinition]: ...

    @abstractmethod
    async def run(
        self,
        params: dict[str, Any],
        output_dir: str,
        progress_callback: Callable[[int], None],
    ) -> str:
        """执行爬取，返回结果文件的绝对路径。"""
        ...


class JobStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class CrawlerJob:
    job_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    crawler_name: str = ""
    params: dict = field(default_factory=dict)
    status: JobStatus = JobStatus.PENDING
    progress: int = 0
    result_path: str | None = None
    error_message: str | None = None
    created_at: datetime = field(default_factory=datetime.utcnow)
    completed_at: datetime | None = None
