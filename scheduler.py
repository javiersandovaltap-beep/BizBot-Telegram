"""APScheduler integration for the bot.

Defines a single job: auto-close tickets older than
TICKET_AUTO_CLOSE_DAYS (default 7 days). The job runs every 24h.

Designed to be called from bot.py via setup_scheduler(app) after
the Application is built and handlers are registered.
"""
import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from config import TICKET_AUTO_CLOSE_DAYS
from database import auto_close_old_tickets

logger = logging.getLogger(__name__)


async def _auto_close_job():
    """Job body: auto-close old tickets and log the result."""
    closed = auto_close_old_tickets(TICKET_AUTO_CLOSE_DAYS)
    if closed > 0:
        logger.info("Auto-closed %d old tickets (>%d days)", closed, TICKET_AUTO_CLOSE_DAYS)
    else:
        logger.debug("Auto-close job ran, no tickets to close")


def setup_scheduler(app) -> AsyncIOScheduler:
    """Attach an AsyncIOScheduler to the PTB Application.

    The scheduler is started when the PTB app starts (via
    app.job_queue.run_once wrapper pattern would be the PTB-native way,
    but we use APScheduler directly here because the project already
    depends on it via requirements.txt).

    The job runs every 24 hours. To change the threshold, set
    TICKET_AUTO_CLOSE_DAYS in .env (default: 7).

    Returns the scheduler so the caller can hold a reference if needed.
    """
    scheduler = AsyncIOScheduler()
    scheduler.add_job(
        _auto_close_job,
        trigger=IntervalTrigger(hours=24),
        id="auto_close_tickets",
        replace_existing=True,
    )
    # Start scheduler when PTB app starts, stop when it stops.
    app._scheduler = scheduler  # hold a reference to avoid GC
    scheduler.start()
    logger.info(
        "Scheduler started: auto-close tickets every 24h (threshold: %d days)",
        TICKET_AUTO_CLOSE_DAYS,
    )
    return scheduler
