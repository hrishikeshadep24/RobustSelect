"""Job runner with SSE progress reporting."""
import asyncio
import uuid
import time
from enum import Enum
from typing import Any, AsyncIterator, Callable, Coroutine
from dataclasses import dataclass, field
from datetime import datetime, timezone
import json
from ..core.logging_config import get_logger

logger = get_logger(__name__)


class JobStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    DONE = "done"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class Job:
    id: str
    name: str
    status: JobStatus = JobStatus.PENDING
    progress: float = 0.0  # 0-100
    message: str = ""
    result: Any = None
    error: str | None = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    started_at: datetime | None = None
    finished_at: datetime | None = None
    events: list[dict] = field(default_factory=list)

    def to_dict(self) -> dict:
        status_val = self.status.value if hasattr(self.status, "value") else str(self.status)
        return {
            "id": self.id,
            "name": self.name,
            "status": status_val,
            "progress": self.progress,
            "message": self.message,
            "error": self.error,
            "created_at": self.created_at.isoformat(),
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "finished_at": self.finished_at.isoformat() if self.finished_at else None,
        }


class JobRunner:
    """Singleton job runner that manages background tasks and SSE streams."""

    def __init__(self):
        self._jobs: dict[str, Job] = {}
        self._subscribers: dict[str, list[asyncio.Queue]] = {}

    def create_job(self, name: str) -> Job:
        job_id = str(uuid.uuid4())
        job = Job(id=job_id, name=name)
        self._jobs[job_id] = job
        self._subscribers[job_id] = []
        logger.info(f"Job created: {job_id} - {name}")
        return job

    def get_job(self, job_id: str) -> Job | None:
        return self._jobs.get(job_id)

    def list_jobs(self) -> list[Job]:
        return list(self._jobs.values())

    async def update_job(self, job_id: str, **kwargs):
        job = self._jobs.get(job_id)
        if not job:
            return
        for k, v in kwargs.items():
            setattr(job, k, v)
        event = {"type": "progress", "job": job.to_dict(), **kwargs}
        job.events.append(event)
        await self._broadcast(job_id, event)

    async def _broadcast(self, job_id: str, event: dict):
        for q in self._subscribers.get(job_id, []):
            await q.put(event)

    async def subscribe(self, job_id: str) -> AsyncIterator[str]:
        q: asyncio.Queue = asyncio.Queue()
        self._subscribers.setdefault(job_id, []).append(q)
        try:
            job = self._jobs.get(job_id)
            if job:
                yield f"data: {json.dumps(job.to_dict())}\n\n"
            while True:
                try:
                    event = await asyncio.wait_for(q.get(), timeout=30.0)
                    yield f"data: {json.dumps(event)}\n\n"
                    if event.get("status") in (JobStatus.DONE.value,
                                               JobStatus.FAILED.value,
                                               JobStatus.CANCELLED.value):
                        break
                except asyncio.TimeoutError:
                    yield f"data: {json.dumps({'type': 'ping'})}\n\n"
        finally:
            self._subscribers[job_id].remove(q)

    async def run(
        self,
        name: str,
        fn: Callable[["JobProgressReporter"], Coroutine],
    ) -> Job:
        job = self.create_job(name)
        asyncio.create_task(self._execute(job, fn))
        return job

    async def _execute(self, job: Job, fn):
        reporter = JobProgressReporter(job.id, self)
        try:
            job.status = JobStatus.RUNNING
            job.started_at = datetime.now(timezone.utc)
            await self.update_job(job.id, status=JobStatus.RUNNING, progress=0)
            result = await fn(reporter)
            job.result = result
            job.status = JobStatus.DONE
            job.progress = 100.0
            job.finished_at = datetime.now(timezone.utc)
            await self.update_job(job.id, status=JobStatus.DONE.value, progress=100.0,
                                  message="Completed")
        except Exception as e:
            job.status = JobStatus.FAILED
            job.error = str(e)
            job.finished_at = datetime.now(timezone.utc)
            await self.update_job(job.id, status=JobStatus.FAILED.value, error=str(e))
            logger.exception(f"Job {job.id} failed: {e}")


class JobProgressReporter:
    def __init__(self, job_id: str, runner: JobRunner):
        self.job_id = job_id
        self._runner = runner

    @property
    def job(self) -> Job | None:
        return self._runner.get_job(self.job_id)

    async def update(self, progress: float, message: str = "", extra: dict | None = None):
        kwargs: dict[str, Any] = {"progress": progress, "message": message}
        if extra:
            kwargs.update(extra)
        await self._runner.update_job(self.job_id, **kwargs)

    async def log(self, message: str):
        await self._runner.update_job(self.job_id, message=message)


# Global singleton
job_runner = JobRunner()
