"""Celery application for Xberg background workers.

Task modules register against this app; the beat schedule (APScheduler-driven
periodic jobs and broker sync polling) is wired in Step 11.
"""

from __future__ import annotations

from celery import Celery

from xberg.core.config import settings

celery_app = Celery(
    "xberg",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=[],  # task modules added per-module in later steps
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=600,
    task_soft_time_limit=540,
    worker_max_tasks_per_child=200,
    result_expires=3600,
)

__all__ = ["celery_app"]
