from __future__ import annotations

from decimal import Decimal
from uuid import UUID as PyUUID

from sqlalchemy import ForeignKey, Index, Integer, Numeric
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class SleepDetails(Base):
    __tablename__ = "sleep_details"
    __table_args__ = (
        Index(
            "ix_sleep_details_stages_gin",
            "sleep_stages",
            postgresql_using="gin",
            postgresql_ops={"sleep_stages": "jsonb_path_ops"},
        ),
    )

    record_id: Mapped[PyUUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("event_records.id", ondelete="CASCADE"),
        primary_key=True,
    )
    sleep_total_duration_minutes: Mapped[int | None] = mapped_column(Integer)
    sleep_time_in_bed_minutes: Mapped[int | None] = mapped_column(Integer)
    sleep_efficiency_score: Mapped[Decimal | None] = mapped_column(Numeric(5, 2))
    sleep_deep_minutes: Mapped[int | None] = mapped_column(Integer)
    sleep_rem_minutes: Mapped[int | None] = mapped_column(Integer)
    sleep_light_minutes: Mapped[int | None] = mapped_column(Integer)
    sleep_awake_minutes: Mapped[int | None] = mapped_column(Integer)
    is_nap: Mapped[bool | None]
    sleep_stages: Mapped[dict | None] = mapped_column(JSONB)

    event_record: Mapped["EventRecord"] = relationship(back_populates="sleep_details")
