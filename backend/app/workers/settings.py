from arq import cron
from arq.connections import RedisSettings

from app.core.config import get_settings
from app.workers.tasks import (
    task_dispatch_daily_digests,
    task_dispatch_weekly_reports,
    task_recompute_snapshot,
    task_send_telegram_digest,
    task_send_weekly_report,
    startup,
    shutdown,
)

settings = get_settings()


class WorkerSettings:
    functions = [
        task_recompute_snapshot,
        task_send_telegram_digest,
        task_dispatch_daily_digests,
        task_send_weekly_report,
        task_dispatch_weekly_reports,
    ]
    # Каждые 30 мин, 04:00–10:00 UTC = 07:00–13:00 MSK
    cron_jobs = [
        cron(
            task_dispatch_daily_digests,
            hour={4, 5, 6, 7, 8, 9, 10},
            minute={0, 30},
            unique=True,
        ),
        cron(task_dispatch_weekly_reports, weekday=0, hour=5, minute=0, unique=True),
    ]
    redis_settings = RedisSettings.from_dsn(settings.redis_url)
    on_startup = startup
    on_shutdown = shutdown
    max_jobs = 10
    job_timeout = 300
