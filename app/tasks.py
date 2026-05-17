import time

from app.celery_app import celery_app


@celery_app.task(name="process_job")
def process_job(seconds: int, message: str) -> dict:
    """A tiny example job that pretends to do slow work."""
    time.sleep(seconds)

    return {
        "message": message,
        "slept_for_seconds": seconds,
        "status": "finished",
    }
