"""Stable workspace navigation for the VDR Assistant."""

from dataclasses import dataclass

import streamlit as st

from src.ui.navigation import WORK_MODE_DEFINITIONS
from src.ui.theme import render_brand


@dataclass(frozen=True)
class SidebarActions:
    work_mode: str
    reset_chat: bool = False
    show_landing: bool = False
    show_management: bool = False


def render_sidebar(active_case_name: str, active_mode: str) -> SidebarActions:
    """Render stable product navigation for one active VDR."""

    render_brand(st.sidebar)
    st.sidebar.caption("VDR Assistant")

    show_landing = st.sidebar.button(
        "← All VDRs",
        width="stretch",
        key="show_vdr_landing",
    )

    st.sidebar.divider()
    st.sidebar.caption("ACTIVE VDR")
    st.sidebar.markdown(f"**{active_case_name}**")

    st.sidebar.caption("WORK MODES")
    selected_mode = active_mode
    for definition in WORK_MODE_DEFINITIONS:
        if st.sidebar.button(
            definition.label,
            type="primary" if definition.key == active_mode else "secondary",
            width="stretch",
            key=f"work-mode-{definition.key}",
        ):
            selected_mode = definition.key

    st.sidebar.divider()
    show_management = st.sidebar.button(
        "Case Management & Ingestion",
        width="stretch",
        key="show_case_management",
    )
    reset_chat = False
    if active_mode == "qa":
        reset_chat = st.sidebar.button(
            "Reset Q&A conversation",
            help="Clear the current conversation history.",
            width="stretch",
            key="reset_active_case_chat",
        )

    return SidebarActions(
        work_mode=selected_mode,
        reset_chat=reset_chat,
        show_landing=show_landing,
        show_management=show_management,
    )
