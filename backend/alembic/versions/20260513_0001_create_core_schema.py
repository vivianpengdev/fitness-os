"""create core schema

Revision ID: 20260513_0001
Revises:
Create Date: 2026-05-13 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = "20260513_0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_users_email"), "users", ["email"], unique=True)

    op.create_table(
        "user_connections",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("provider", sa.String(length=64), nullable=False),
        sa.Column("provider_user_id", sa.String(length=255), nullable=True),
        sa.Column("provider_username", sa.String(length=255), nullable=True),
        sa.Column("access_token", sa.String(), nullable=True),
        sa.Column("refresh_token", sa.String(), nullable=True),
        sa.Column("token_expires_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("scope", sa.String(), nullable=True),
        sa.Column("status", sa.String(length=32), server_default="active", nullable=False),
        sa.Column("last_synced_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "provider", name="uq_user_connections_user_provider"),
    )
    op.create_index(
        "ix_user_connections_status_user_id",
        "user_connections",
        ["status", "user_id"],
        unique=False,
    )
    op.create_index(
        "ix_user_connections_token_expires_at",
        "user_connections",
        ["token_expires_at"],
        unique=False,
    )

    op.create_table(
        "data_sources",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("provider", sa.String(length=64), nullable=False),
        sa.Column("user_connection_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("device_model", sa.String(length=100), server_default="", nullable=False),
        sa.Column("source", sa.String(length=100), server_default="whoop", nullable=False),
        sa.Column("device_type", sa.String(length=50), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["user_connection_id"], ["user_connections.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "provider", "source", "device_model", name="uq_data_sources_identity"),
    )
    op.create_index("ix_data_sources_user_provider", "data_sources", ["user_id", "provider"], unique=False)

    op.create_table(
        "event_records",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("external_id", sa.String(length=255), nullable=False),
        sa.Column("data_source_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("category", sa.String(length=32), nullable=False),
        sa.Column("type", sa.String(length=64), nullable=True),
        sa.Column("source_name", sa.String(length=100), nullable=True),
        sa.Column("duration_seconds", sa.Integer(), nullable=True),
        sa.Column("start_datetime", sa.DateTime(timezone=True), nullable=False),
        sa.Column("end_datetime", sa.DateTime(timezone=True), nullable=False),
        sa.Column("zone_offset", sa.String(length=10), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["data_source_id"], ["data_sources.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("data_source_id", "external_id", name="uq_event_records_data_source_external_id"),
        sa.UniqueConstraint(
            "data_source_id",
            "start_datetime",
            "end_datetime",
            name="uq_event_records_data_source_time_range",
        ),
    )
    op.create_index("ix_event_records_source_category", "event_records", ["data_source_id", "category"], unique=False)
    op.create_index(
        "ix_event_records_source_time",
        "event_records",
        ["data_source_id", "start_datetime", "end_datetime"],
        unique=False,
    )

    op.create_table(
        "sleep_details",
        sa.Column("record_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("sleep_total_duration_minutes", sa.Integer(), nullable=True),
        sa.Column("sleep_time_in_bed_minutes", sa.Integer(), nullable=True),
        sa.Column("sleep_efficiency_score", sa.Numeric(precision=5, scale=2), nullable=True),
        sa.Column("sleep_deep_minutes", sa.Integer(), nullable=True),
        sa.Column("sleep_rem_minutes", sa.Integer(), nullable=True),
        sa.Column("sleep_light_minutes", sa.Integer(), nullable=True),
        sa.Column("sleep_awake_minutes", sa.Integer(), nullable=True),
        sa.Column("is_nap", sa.Boolean(), nullable=True),
        sa.Column("sleep_stages", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.ForeignKeyConstraint(["record_id"], ["event_records.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("record_id"),
    )
    op.create_index(
        "ix_sleep_details_stages_gin",
        "sleep_details",
        ["sleep_stages"],
        unique=False,
        postgresql_using="gin",
        postgresql_ops={"sleep_stages": "jsonb_path_ops"},
    )

    op.create_table(
        "health_scores",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("data_source_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("provider", sa.String(length=64), nullable=False),
        sa.Column("category", sa.String(length=64), nullable=False),
        sa.Column("value", sa.Numeric(precision=5, scale=2), nullable=False),
        sa.Column("qualifier", sa.String(length=64), nullable=True),
        sa.Column("recorded_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("zone_offset", sa.String(length=10), nullable=True),
        sa.Column("components", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("sleep_record_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["data_source_id"], ["data_sources.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["sleep_record_id"], ["event_records.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "user_id",
            "provider",
            "category",
            "recorded_at",
            name="uq_health_scores_user_provider_category_recorded_at",
        ),
    )
    op.create_index(
        "ix_health_scores_user_category_recorded_at",
        "health_scores",
        ["user_id", "category", "recorded_at"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_health_scores_user_category_recorded_at", table_name="health_scores")
    op.drop_table("health_scores")
    op.drop_index("ix_sleep_details_stages_gin", table_name="sleep_details", postgresql_using="gin")
    op.drop_table("sleep_details")
    op.drop_index("ix_event_records_source_time", table_name="event_records")
    op.drop_index("ix_event_records_source_category", table_name="event_records")
    op.drop_table("event_records")
    op.drop_index("ix_data_sources_user_provider", table_name="data_sources")
    op.drop_table("data_sources")
    op.drop_index("ix_user_connections_token_expires_at", table_name="user_connections")
    op.drop_index("ix_user_connections_status_user_id", table_name="user_connections")
    op.drop_table("user_connections")
    op.drop_index(op.f("ix_users_email"), table_name="users")
    op.drop_table("users")
