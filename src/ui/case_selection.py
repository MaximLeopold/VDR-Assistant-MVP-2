"""Prepared-case selection and session isolation helpers."""

from __future__ import annotations

from collections.abc import MutableMapping
from html import escape

import streamlit as st

from src.config.case_registry import PreparedCase
from src.ingestion.manifest import VDRManifest
from src.ui.case_catalog import build_case_card_view
from src.ui.navigation import clear_support_selection


SELECTED_CASE_ID_KEY = "selected_case_id"
ACTIVE_CASE_KEY = "active_case"
MESSAGES_KEY = "messages"
LAST_ANSWER_KEY = "last_answer"
CASE_SELECTOR_KEY = "case_selector"
PREPARE_NEW_CASE_BUTTON_KEY = "prepare_new_case"


class ActiveCaseError(Exception):
    """Raised when an active case cannot safely enter Q&A."""


def initialize_case_session(state: MutableMapping) -> None:
    """Initialize only the session values owned by case selection and chat."""

    state.setdefault(MESSAGES_KEY, [])
    state.setdefault(LAST_ANSWER_KEY, None)
    state.setdefault(SELECTED_CASE_ID_KEY, None)
    state.setdefault(ACTIVE_CASE_KEY, None)


def _clear_case_history(state: MutableMapping) -> None:
    state[MESSAGES_KEY] = []
    state[LAST_ANSWER_KEY] = None
    clear_support_selection(state)


def activate_case(state: MutableMapping, prepared_case: PreparedCase) -> None:
    """Activate one fixed case after removing every previous-case answer."""

    _clear_case_history(state)
    state[SELECTED_CASE_ID_KEY] = prepared_case.case_id
    state[ACTIVE_CASE_KEY] = prepared_case


def close_active_case(state: MutableMapping) -> None:
    """Close the case and remove all case-specific session data."""

    _clear_case_history(state)
    state[SELECTED_CASE_ID_KEY] = None
    state[ACTIVE_CASE_KEY] = None
    state.pop(CASE_SELECTOR_KEY, None)


def get_active_case(state: MutableMapping) -> PreparedCase | None:
    """Return the internally consistent active case, if one exists."""

    prepared_case = state.get(ACTIVE_CASE_KEY)
    selected_case_id = state.get(SELECTED_CASE_ID_KEY)
    if prepared_case is None and selected_case_id is None:
        return None
    if not isinstance(prepared_case, PreparedCase):
        close_active_case(state)
        return None
    if prepared_case.case_id != selected_case_id:
        close_active_case(state)
        return None
    return prepared_case


def active_case_qa_inputs(
    prepared_case: PreparedCase,
) -> tuple[str, VDRManifest]:
    """Return validated Q&A inputs or block an incomplete selected case."""

    if (
        not prepared_case.is_ready
        or prepared_case.vector_store_id is None
        or prepared_case.manifest is None
    ):
        raise ActiveCaseError(
            prepared_case.error or "The selected case is not ready for Q&A."
        )
    return prepared_case.vector_store_id, prepared_case.manifest


def render_case_selection(cases: list[PreparedCase]) -> PreparedCase | None:
    """Render prepared cases as compact, metadata-rich cards."""

    if not cases:
        st.info("No prepared VDR cases are currently available.")
        return None

    for offset in range(0, len(cases), 3):
        row = cases[offset : offset + 3]
        columns = st.columns(3, gap="large")
        for column, prepared_case in zip(columns, row):
            view = build_case_card_view(prepared_case)
            with column:
                with st.container(
                    border=True,
                    key=f"case-card-{prepared_case.case_id}",
                ):
                    st.markdown(
                        f'<div class="vdr-card-title">'
                        f"{escape(view.display_name)}</div>",
                        unsafe_allow_html=True,
                    )
                    st.markdown(
                        f'<div class="vdr-card-description">'
                        f"{escape(view.description)}</div>",
                        unsafe_allow_html=True,
                    )
                    st.markdown(
                        '<div class="vdr-badge-row">'
                        f'<span class="vdr-badge vdr-badge--{view.category_token}">'
                        f"{escape(view.category)}</span>"
                        '<span class="vdr-badge vdr-badge--transaction">'
                        f"{escape(view.transaction_label)}</span>"
                        "</div>",
                        unsafe_allow_html=True,
                    )
                    st.markdown(
                        '<div class="vdr-card-meta">'
                        f'<span class="vdr-status vdr-status--{view.status_token}">'
                        f"{escape(view.status_label)}</span>"
                        f"<span>Updated {escape(view.updated_label)}</span>"
                        "</div>",
                        unsafe_allow_html=True,
                    )
                    if st.button(
                        "Open VDR Workspace",
                        type="primary",
                        width="stretch",
                        disabled=not view.is_ready,
                        key=f"open-case-{prepared_case.case_id}",
                    ):
                        return prepared_case

    return None


def render_prepare_new_case_action() -> bool:
    """Render the distinct landing route into case operations."""

    with st.container(border=True, key="case-management-callout"):
        content, action = st.columns([4, 1.35], vertical_alignment="center")
        with content:
            st.markdown("### 🗄️ Case Management & Ingestion")
            st.caption(
                "Prepare, validate, upload, and publish VDR cases through the "
                "controlled operator workflow."
            )
        with action:
            return st.button(
                "Open Case Management",
                width="stretch",
                key=PREPARE_NEW_CASE_BUTTON_KEY,
            )
