from uuid import UUID

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.models import DataSource


def get_or_create_data_source(
    db: Session,
    *,
    user_id: UUID,
    provider: str,
    source: str = "whoop",
    user_connection_id: UUID | None = None,
    device_model: str = "",
    device_type: str | None = None,
) -> DataSource:
    data_source = db.scalar(
        select(DataSource).where(
            DataSource.user_id == user_id,
            DataSource.provider == provider,
            DataSource.source == source,
            DataSource.device_model == device_model,
        )
    )
    if data_source:
        return data_source

    data_source = DataSource(
        user_id=user_id,
        provider=provider,
        source=source,
        user_connection_id=user_connection_id,
        device_model=device_model,
        device_type=device_type,
    )
    db.add(data_source)
    db.flush()
    return data_source


def upsert_data_source(
    db: Session,
    *,
    user_id: UUID,
    provider: str,
    source: str = "whoop",
    user_connection_id: UUID | None = None,
    device_model: str = "",
    device_type: str | None = None,
) -> UUID:
    statement = (
        insert(DataSource)
        .values(
            user_id=user_id,
            provider=provider,
            source=source,
            user_connection_id=user_connection_id,
            device_model=device_model,
            device_type=device_type,
        )
        .on_conflict_do_update(
            constraint="uq_data_sources_identity",
            set_={
                "user_connection_id": user_connection_id,
                "device_type": device_type,
            },
        )
        .returning(DataSource.id)
    )

    return db.scalar(statement)
