from uuid import UUID

from app.services.sync import SyncService


def test_sync_service_returns_skipped_result_for_skeleton():
    user_id = UUID("00000000-0000-0000-0000-000000000001")

    result = SyncService().run_provider_sync(
        provider="whoop",
        user_id=user_id,
        dry_run=True,
    )

    assert result.provider == "whoop"
    assert result.user_id == str(user_id)
    assert result.dry_run is True
    assert result.status == "skipped"
    assert result.message == "Provider sync is not implemented yet."
