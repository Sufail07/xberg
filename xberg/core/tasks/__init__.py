"""Celery application factory and shared task configuration.

The Celery app is the process entrypoint for background workers and the beat
scheduler. Broker/result transports come from :data:`settings` (Redis). Task
modules are autodiscovered from ``xberg.workers.tasks``. A periodic beat schedule
drives broker-sync polling.
"""

from __future__ import annotations

from celery import Celery
from celery.schedules import crontab

from xberg.core.config import settings


def create_celery_app() -> Celery:
    """Construct and configure the Celery application."""
    app = Celery(
        "xberg",
        broker=settings.celery_broker_url,
        backend=settings.celery_result_backend,
        include=["xberg.workers.tasks"],
    )
    app.conf.update(
        task_serializer="json",
        result_serializer="json",
        accept_content=["json"],
        timezone="UTC",
        enable_utc=True,
        task_track_started=True,
        task_time_limit=600,  # hard 10 min
        task_soft_time_limit=540,
        task_acks_late=True,
        worker_prefetch_multiplier=1,
        result_expires=3600,
        broker_connection_retry_on_startup=True,
    )
    # Periodic tasks (beat). The poller enqueues per-connection sync jobs.
    app.conf.beat_schedule = {
        "poll-due-broker-connections": {
            "task": "broker_sync.poll_due_connections",
            "schedule": crontab(minute="*/5"),
        },
    }
    return app


celery_app = create_celery_app()

__all__ = ["celery_app", "create_celery_app"]
