from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, String, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class DataSource(Base):
    """Maps a user/provider/device/source identity to a stable ID."""

    __tablename__ = "data_sources"
    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "provider",
            "source",
            "device_model",
            name="uq_data_sources_identity",
        ),
        Index("ix_data_sources_user_provider", "user_id", "provider"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    provider: Mapped[str] = mapped_column(String(64), nullable=False)
    user_connection_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("user_connections.id", ondelete="SET NULL"),
    )
    device_model: Mapped[str] = mapped_column(String(100), nullable=False, default="", server_default="")
    source: Mapped[str] = mapped_column(String(100), nullable=False, default="whoop", server_default="whoop")
    device_type: Mapped[str | None] = mapped_column(String(50))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    user: Mapped["User"] = relationship(back_populates="data_sources")
    user_connection: Mapped["UserConnection | None"] = relationship(back_populates="data_sources")
    event_records: Mapped[list["EventRecord"]] = relationship(back_populates="data_source")
    health_scores: Mapped[list["HealthScore"]] = relationship(back_populates="data_source")
