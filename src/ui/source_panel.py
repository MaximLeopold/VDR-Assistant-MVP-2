"""Contextual support panel for the selected Q&A answer."""

import streamlit as st

from src.schemas.answer import VDRAnswer
from src.ui.chat import render_contextual_support


def render_source_panel(
    answer: VDRAnswer | None,
    *,
    active_case_name: str | None = None,
    selected_source_index: int | None = None,
) -> None:
    """Render evidence and quotations in the current page container."""

    with st.container(border=True, key="support-panel"):
        st.caption("ANSWER SUPPORT")
        if answer is None:
            st.markdown("### Evidence")
            st.caption("Evidence will appear after the first answer.")
            st.markdown("### Verified quotations")
            st.caption("Verified quotations will appear when available.")
            return

        render_contextual_support(
            answer,
            active_case_name=active_case_name,
            selected_source_index=selected_source_index,
        )
