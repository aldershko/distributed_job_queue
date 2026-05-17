from celery import Celery

from app.config import settings


celery_app = Celery(
    "distributed_job_queue",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=["app.tasks"], #to know tasks exists. 
)

celery_app.conf.update(
    task_track_started=True, #Celery has 2 status 'PENDING' & 'SUCCESS/FAILURE' , with this setting a new status is available 'STARTED'
    result_expires=3600, #Data is not stored indefinitely , expires from Redis
)
