from datetime import datetime, timezone
from pathlib import Path

from src.config.case_registry import PreparedCase
from src.ingestion.manifest import VDRManifest
from src.ui.case_catalog import build_case_card_view


def manifest(
    case_name: str,
    *,
    snapshot_state: str = "sealed",
) -> VDRManifest:
    return VDRManifest(
        schema_version=2,
        snapshot_state=snapshot_state,
        case_name=case_name,
        vector_store_id="vs_test",
        created_at=datetime(2026, 9, 20, tzinfo=timezone.utc),
        updated_at=datetime(2026, 9, 29, tzinfo=timezone.utc),
        files=[],
    )


def test_project_logo_has_approved_presentation_metadata() -> None:
    case_manifest = manifest("Internal fixture name")
    prepared = PreparedCase(
        case_id="case-03",
        vdr_folder=Path("fixtures") / "VDR",
        case_name="Internal fixture name",
        manifest=case_manifest,
        vector_store_id="vs_test",
    )

    view = build_case_card_view(prepared)

    assert view.display_name == "Project Logo"
    assert view.description == (
        "Regulatory Information Management Software for LifeScience"
    )
    assert view.category == "PharmaTech"
    assert view.category_token == "life-science"
    assert view.transaction_label == "Active Transaction"
    assert view.status_label == "Published"
    assert view.updated_label == "29 Sep 2026"
    assert view.is_ready is True


def test_unknown_case_uses_safe_fallback_metadata() -> None:
    case_manifest = manifest("Unknown Case")
    prepared = PreparedCase(
        case_id="unknown",
        vdr_folder=Path("fixtures") / "VDR",
        case_name="Unknown Case",
        manifest=case_manifest,
        vector_store_id="vs_test",
    )

    view = build_case_card_view(prepared)

    assert view.description == "Prepared VDR workspace"
    assert view.category == "Other"
    assert view.category_token == "other"
    assert view.transaction_label == "Prepared case"


def test_invalid_case_has_attention_status_and_no_private_path() -> None:
    prepared = PreparedCase(
        case_id="invalid-case",
        vdr_folder=Path("private") / "folder" / "VDR",
        error="Manifest unavailable",
    )

    view = build_case_card_view(prepared)

    assert view.status_label == "Needs attention"
    assert view.status_token == "attention"
    assert view.updated_label == "Not available"
    assert "private" not in repr(view)
    assert view.is_ready is False


def test_preparing_manifest_has_preparing_status() -> None:
    case_manifest = manifest("Preparing Case", snapshot_state="preparing")
    prepared = PreparedCase(
        case_id="preparing",
        vdr_folder=Path("fixtures") / "VDR",
        case_name="Preparing Case",
        manifest=case_manifest,
        vector_store_id="vs_test",
        error="The case is not yet published.",
    )

    view = build_case_card_view(prepared)

    assert view.status_label == "Preparing"
    assert view.status_token == "preparing"
    assert view.is_ready is False
