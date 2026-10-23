"""Jobs and SSE endpoints."""
from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from app.jobs.runner import job_runner

router = APIRouter(prefix="/jobs", tags=["jobs"])


@router.get("")
def list_jobs():
    return [j.to_dict() for j in job_runner.list_jobs()]


@router.get("/{job_id}")
def get_job(job_id: str):
    job = job_runner.get_job(job_id)
    if not job:
        from fastapi import HTTPException
        raise HTTPException(404, "Job not found")
    return job.to_dict()


@router.get("/{job_id}/stream")
async def stream_job(job_id: str):
    """SSE stream for live job progress."""
    job = job_runner.get_job(job_id)
    if not job:
        from fastapi import HTTPException
        raise HTTPException(404, "Job not found")

    return StreamingResponse(
        job_runner.subscribe(job_id),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
