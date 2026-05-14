import argparse
import logging
from uuid import UUID

from app.config import get_settings
from app.logging import configure_logging
from app.services.sync import SyncService


logger = logging.getLogger(__name__)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run a provider sync job.")
    parser.add_argument(
        "--provider",
        default="whoop",
        choices=["whoop"],
        help="Provider to sync.",
    )
    parser.add_argument(
        "--user-id",
        type=UUID,
        default=None,
        help="Optional user ID to sync. Omit to sync all eligible users.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Log what would run without writing data.",
    )
    return parser


def main() -> int:
    settings = get_settings()
    configure_logging(settings.log_level)

    args = build_parser().parse_args()
    service = SyncService()
    result = service.run_provider_sync(
        provider=args.provider,
        user_id=args.user_id,
        dry_run=args.dry_run,
    )

    logger.info(
        "sync_job_finished",
        extra={
            "_provider": result.provider,
            "_user_id": result.user_id,
            "_dry_run": result.dry_run,
            "_status": result.status,
            "_detail": result.message,
        },
    )

    return 0 if result.status in {"completed", "skipped"} else 1


if __name__ == "__main__":
    raise SystemExit(main())
