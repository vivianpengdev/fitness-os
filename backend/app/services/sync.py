import logging
from dataclasses import dataclass
from uuid import UUID


logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class SyncResult:
    provider: str
    user_id: str | None
    dry_run: bool
    status: str
    message: str


class SyncService:
    def run_provider_sync(
        self,
        *,
        provider: str,
        user_id: UUID | None = None,
        dry_run: bool = False,
    ) -> SyncResult:
        logger.info(
            "sync_job_started",
            extra={
                "_provider": provider,
                "_user_id": str(user_id) if user_id else None,
                "_dry_run": dry_run,
            },
        )

        return SyncResult(
            provider=provider,
            user_id=str(user_id) if user_id else None,
            dry_run=dry_run,
            status="skipped",
            message="Provider sync is not implemented yet.",
        )
