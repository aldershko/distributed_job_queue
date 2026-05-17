from celery.result import AsyncResult
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.celery_app import celery_app
from app.tasks import process_job


app = FastAPI(title="Distributed Job Queue")


class JobRequest(BaseModel):
    seconds: int = Field(default=5, ge=1, le=60)
    message: str = Field(default="Hello from Celery", min_length=1, max_length=200)


class JobCreated(BaseModel):
    job_id: str
    status_url: str


@app.get("/")
def read_root() -> dict:
    return {
        "message": "FastAPI is running. Send POST /jobs to create a background job.",
    }


@app.post("/jobs", response_model=JobCreated, status_code=202)
def create_job(job: JobRequest) -> JobCreated:
    task = process_job.delay(job.seconds, job.message)

    return JobCreated(
        job_id=task.id,
        status_url=f"/jobs/{task.id}",
    )


@app.get("/jobs/{job_id}")
def get_job_status(job_id: str) -> dict:
    task = AsyncResult(job_id, app=celery_app)

    if task.state == "PENDING":
        return {
            "job_id": job_id,
            "status": "pending",
            "result": None,
        }

    if task.state == "STARTED":
        return {
            "job_id": job_id,
            "status": "started",
            "result": None,
        }

    if task.state == "SUCCESS":
        return {
            "job_id": job_id,
            "status": "success",
            "result": task.result,
        }

    if task.state == "FAILURE":
        raise HTTPException(
            status_code=500,
            detail={
                "job_id": job_id,
                "status": "failed",
                "error": str(task.result),
            },
        )

    return {
        "job_id": job_id,
        "status": task.state.lower(),
        "result": None,
    }
