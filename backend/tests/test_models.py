from app.models import Base


def test_core_schema_tables_are_registered():
    assert set(Base.metadata.tables) == {
        "users",
        "user_connections",
        "data_sources",
        "event_records",
        "sleep_details",
        "health_scores",
    }


def test_idempotency_constraints_are_registered():
    data_sources = Base.metadata.tables["data_sources"]
    event_records = Base.metadata.tables["event_records"]
    health_scores = Base.metadata.tables["health_scores"]

    assert "uq_data_sources_identity" in {constraint.name for constraint in data_sources.constraints}
    assert "uq_event_records_data_source_external_id" in {
        constraint.name for constraint in event_records.constraints
    }
    assert "uq_event_records_data_source_time_range" in {
        constraint.name for constraint in event_records.constraints
    }
    assert "uq_health_scores_user_provider_category_recorded_at" in {
        constraint.name for constraint in health_scores.constraints
    }
