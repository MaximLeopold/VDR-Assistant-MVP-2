"""Presentation-only metadata for VDR landing-page cards."""

from __future__ import annotations

from dataclasses import dataclass

from src.config.case_registry import PreparedCase


@dataclass(frozen=True)
class CaseCardMetadata:
    description: str
    category: str
    color_family: str
    transaction_label: str
    display_name: str | None = None


@dataclass(frozen=True)
class CaseCardView:
    display_name: str
    description: str
    category: str
    category_token: str
    transaction_label: str
    status_label: str
    status_token: str
    updated_label: str
    is_ready: bool


PROJECT_LOGO_METADATA = CaseCardMetadata(
    description="Regulatory Information Management Software for LifeScience",
    category="PharmaTech",
    color_family="Life Science Software",
    transaction_label="Active Transaction",
    display_name="Project Logo",
)

CASE_METADATA_BY_CASE_ID: dict[str, CaseCardMetadata] = {
    "case-03": PROJECT_LOGO_METADATA,
}

CASE_METADATA_BY_DISPLAY_NAME: dict[str, CaseCardMetadata] = {
    "project logo": PROJECT_LOGO_METADATA,
}

CATEGORY_TOKENS = {
    "life science software": "life-science",
    "pharmatech": "life-science",
    "hr tech": "hr-tech",
    "ad tech": "ad-tech",
    "logistic tech": "logistics-tech",
    "logistics tech": "logistics-tech",
}

FALLBACK_METADATA = CaseCardMetadata(
    description="Prepared VDR workspace",
    category="Other",
    color_family="Other",
    transaction_label="Prepared case",
)


def _metadata_for(prepared_case: PreparedCase) -> CaseCardMetadata:
    return CASE_METADATA_BY_CASE_ID.get(
        prepared_case.case_id.strip().casefold(),
        CASE_METADATA_BY_DISPLAY_NAME.get(
            prepared_case.display_name.strip().casefold(),
            FALLBACK_METADATA,
        ),
    )


def _status_for(prepared_case: PreparedCase) -> tuple[str, str]:
    if prepared_case.is_ready:
        return "Published", "published"
    if prepared_case.manifest is not None:
        if prepared_case.manifest.snapshot_state == "preparing":
            return "Preparing", "preparing"
    return "Needs attention", "attention"


def _updated_label(prepared_case: PreparedCase) -> str:
    if prepared_case.manifest is None:
        return "Not available"
    return prepared_case.manifest.updated_at.strftime("%d %b %Y")


def build_case_card_view(prepared_case: PreparedCase) -> CaseCardView:
    """Combine safe manifest values with approved presentation metadata."""

    metadata = _metadata_for(prepared_case)
    status_label, status_token = _status_for(prepared_case)
    category_token = CATEGORY_TOKENS.get(
        metadata.color_family.casefold(),
        CATEGORY_TOKENS.get(metadata.category.casefold(), "other"),
    )
    return CaseCardView(
        display_name=metadata.display_name or prepared_case.display_name,
        description=metadata.description,
        category=metadata.category,
        category_token=category_token,
        transaction_label=metadata.transaction_label,
        status_label=status_label,
        status_token=status_token,
        updated_label=_updated_label(prepared_case),
        is_ready=prepared_case.is_ready,
    )
