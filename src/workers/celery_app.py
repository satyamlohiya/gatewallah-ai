from celery import Celery

from src.config import get_settings

settings = get_settings()

# Create Celery app
celery_app = Celery(
    "gatewallah_ai",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=[
        "src.workers.tasks.document_tasks",
        "src.workers.tasks.embedding_tasks",
        "src.workers.tasks.question_tasks",
    ],
)

# Celery configuration
celery_app.conf.update(
    # Task settings
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    # Task execution settings
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    # Result settings
    result_expires=3600,  # 1 hour
    # Worker settings
    worker_prefetch_multiplier=1,
    worker_concurrency=4,
    # Task routing
    task_routes={
        "src.workers.tasks.document_tasks.*": {"queue": "documents"},
        "src.workers.tasks.embedding_tasks.*": {"queue": "embeddings"},
        "src.workers.tasks.question_tasks.*": {"queue": "questions"},
    },
    # Task time limits
    task_soft_time_limit=300,  # 5 minutes soft limit
    task_time_limit=600,  # 10 minutes hard limit
)


# Optional: Define task base class with common functionality
class BaseTask(celery_app.Task):
    """Base task with error handling."""

    autoretry_for = (Exception,)
    retry_backoff = True
    retry_backoff_max = 600
    retry_jitter = True
    max_retries = 3

    def on_failure(self, exc, task_id, args, kwargs, einfo):
        """Handle task failure."""
        # Log error or send notification
        print(f"Task {task_id} failed: {exc}")

    def on_success(self, retval, task_id, args, kwargs):
        """Handle task success."""
        print(f"Task {task_id} completed successfully")
