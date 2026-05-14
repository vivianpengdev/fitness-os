from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, Integer, String, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class EventRecord(Base):
    __tablename__ = "event_records"
    __table_args__ = (
        UniqueConstraint(
            "data_source_id",
            "external_id",
            name="uq_event_records_data_source_external_id",
        ),
        UniqueConstraint(
            "data_source_id",
            "start_datetime",
            "end_datetime",
            name="uq_event_records_data_source_time_range",
        ),
        Index("ix_event_records_source_category", "data_source_id", "category"),
        Index("ix_event_records_source_time", "data_source_id", "start_datetime", "end_datetime"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    external_id: Mapped[str] = mapped_column(String(255), nullable=False)
    data_source_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("data_sources.id", ondelete="CASCADE"),
        nullable=False,
    )
    category: Mapped[str] = mapped_column(String(32), nullable=False)
    type: Mapped[str | None] = mapped_column(String(64))
    source_name: Mapped[str | None] = mapped_column(String(100))
    duration_seconds: Mapped[int | None] = mapped_column(Integer)
    start_datetime: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    end_datetime: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    zone_offset: Mapped[str | None] = mapped_column(String(10))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    data_source: Mapped["DataSource"] = relationship(back_populates="event_records")
    sleep_details: Mapped["SleepDetails | None"] = relationship(
        back_populates="event_record",
        uselist=False,
        cascade="all, delete-orphan",
    )
    health_scores: Mapped[list["HealthScore"]] = relationship(back_populates="sleep_record")
