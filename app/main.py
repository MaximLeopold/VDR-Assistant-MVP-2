"""Streamlit entry point for the VDR Assistant."""

from pathlib import Path #Standard python library for working with filesystem paths
import sys #Standard python library - gives code access to system specific variables and functions 

import streamlit as st #Frontend framework import for web app


PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


from src.chains.qa_chain import run_qa_chain
from src.config.case_registry import CaseRegistryError, PreparedCase, load_case_registry
from src.config.constants import APP_TITLE
from src.config.settings import CASE_REGISTRY_PATH, validate_settings
from src.ui.case_catalog import build_case_card_view
from src.ui.chat import build_assistant_message, render_answer, render_chat_history
from src.ui.case_selection import (
    ActiveCaseError,
    activate_case,
    active_case_qa_inputs,
    close_active_case,
    get_active_case,
    initialize_case_session,
    render_case_selection,
    render_prepare_new_case_action,
)
from src.ui.navigation import (
    MANAGEMENT_VIEW,
    WORK_MODES,
    clear_support_selection,
    current_view,
    current_work_mode,
    go_to_landing,
    go_to_management,
    go_to_workspace,
    initialize_navigation_state,
    leave_management,
    resolve_selected_support,
    select_latest_support,
    set_work_mode,
)
from src.ui.new_case_setup import (
    clear_new_case_setup_session,
    initialize_new_case_setup_session,
    is_new_case_setup_active,
    render_new_case_setup,
    start_new_case_setup,
)
from src.ui.sidebar import render_sidebar
from src.ui.source_panel import render_source_panel
from src.ui.theme import apply_app_theme, render_brand, render_page_header


def _load_prepared_cases() -> list[PreparedCase]:
    try:
        return load_case_registry(
            CASE_REGISTRY_PATH,
            base_dir=PROJECT_ROOT,
        )
    except CaseRegistryError as error:
        st.error(str(error))
        st.stop()


def _render_source_boundary(mode: str) -> None:
    definition = WORK_MODES[mode]
    with st.container(border=True, key="source-boundary"):
        st.caption("SOURCE BOUNDARY")
        st.markdown(f"**{definition.source_boundary}**")
        st.caption(definition.description)


def _render_placeholder_mode(mode: str) -> None:
    definition = WORK_MODES[mode]
    with st.container(border=True, key="placeholder-mode"):
        st.markdown(f"### {definition.label} · Coming soon")
        st.write(
            "Your conversation stays here across work modes. "
            "Switch to Q&A to continue asking questions about this VDR."
        )


def _render_case_management_home(cases: list[PreparedCase]) -> None:
    st.markdown("### Prepared VDRs")
    st.caption(
        "Review the publication state of registered cases or start the controlled "
        "preparation and ingestion workflow."
    )
    for prepared_case in cases:
        view = build_case_card_view(prepared_case)
        with st.container(
            border=True,
            key=f"management-case-{prepared_case.case_id}",
        ):
            name_column, status_column, updated_column = st.columns(
                [3, 1, 1.25],
                vertical_alignment="center",
            )
            with name_column:
                st.markdown(f"**{view.display_name}**")
                st.caption(f"{view.category} · {view.transaction_label}")
            with status_column:
                st.caption("STATUS")
                st.markdown(f"**{view.status_label}**")
            with updated_column:
                st.caption("LAST UPDATED")
                st.markdown(view.updated_label)

    st.divider()
    if st.button(
        "Prepare a new VDR case",
        type="primary",
        key="start_case_preparation",
    ):
        start_new_case_setup(st.session_state)
        st.rerun()


st.set_page_config(
    page_title=APP_TITLE,
    page_icon="📁",
    layout="wide",
)
apply_app_theme()

initialize_case_session(st.session_state)
initialize_new_case_setup_session(st.session_state)
active_case = get_active_case(st.session_state)
initialize_navigation_state(
    st.session_state,
    has_active_case=active_case is not None,
)
prepared_cases = _load_prepared_cases()
view = current_view(st.session_state)

if is_new_case_setup_active(st.session_state) and view != MANAGEMENT_VIEW:
    go_to_management(
        st.session_state,
        has_active_case=active_case is not None,
    )
    view = MANAGEMENT_VIEW


if view == "landing":
    render_brand(width=190)
    render_page_header(
        "Choose your VDR workspace",
        (
            "Open a prepared case to ask evidence-backed questions, or enter "
            "Case Management & Ingestion to prepare another VDR."
        ),
    )
    selected_case = render_case_selection(prepared_cases)
    if selected_case is not None:
        activate_case(st.session_state, selected_case)
        go_to_workspace(st.session_state)
        st.rerun()
    if render_prepare_new_case_action():
        go_to_management(
            st.session_state,
            has_active_case=False,
        )
        st.rerun()
    st.stop()


if view == MANAGEMENT_VIEW:
    back_column, brand_column = st.columns(
        [1, 4],
        vertical_alignment="center",
    )
    with back_column:
        if st.button("← Back", key="leave_case_management"):
            if is_new_case_setup_active(st.session_state):
                clear_new_case_setup_session(st.session_state)
            leave_management(
                st.session_state,
                has_active_case=active_case is not None,
            )
            st.rerun()
    with brand_column:
        render_brand(width=170)

    render_page_header(
        "Case Management & Ingestion",
        (
            "Prepare, validate, upload, and publish VDR cases through the "
            "existing controlled operator workflow."
        ),
        eyebrow="Operator workspace",
    )
    if is_new_case_setup_active(st.session_state):
        render_new_case_setup(
            st.session_state,
            prepared_cases,
            repository_root=PROJECT_ROOT,
            registry_path=CASE_REGISTRY_PATH,
        )
    else:
        _render_case_management_home(prepared_cases)
    st.stop()


if active_case is None:
    go_to_landing(st.session_state)
    st.rerun()

if is_new_case_setup_active(st.session_state):
    clear_new_case_setup_session(st.session_state)

active_case_view = build_case_card_view(active_case)
active_case_name = active_case_view.display_name
mode = current_work_mode(st.session_state)
sidebar_actions = render_sidebar(active_case_name, mode)

if sidebar_actions.show_landing:
    close_active_case(st.session_state)
    go_to_landing(st.session_state)
    st.rerun()

if sidebar_actions.show_management:
    go_to_management(st.session_state, has_active_case=True)
    st.rerun()

if sidebar_actions.work_mode != mode:
    set_work_mode(st.session_state, sidebar_actions.work_mode)
    st.rerun()

if sidebar_actions.reset_chat:
    st.session_state.messages = []
    st.session_state.last_answer = None
    clear_support_selection(st.session_state)
    st.rerun()

if not active_case.is_ready:
    st.error(
        f"{active_case_name} cannot be opened: "
        f"{active_case.error or 'The case configuration is incomplete.'}"
    )
    st.stop()

if mode == "qa":
    missing_settings = validate_settings()
    if missing_settings:
        st.error(
            "Missing required environment variables:\n\n"
            + "\n".join(missing_settings)
        )
        st.stop()

    try:
        active_vector_store, active_manifest = active_case_qa_inputs(active_case)
    except ActiveCaseError as error:
        st.error(f"{active_case_name} cannot be opened: {error}")
        st.stop()

render_page_header(
    "VDR conversation",
    WORK_MODES[mode].description,
    eyebrow=f"{active_case_name} · {WORK_MODES[mode].label}",
)
_render_source_boundary(mode)

workspace_column, support_column = st.columns(
    [2.15, 1],
    gap="large",
)

with workspace_column:
    conversation = st.container(key="vdr-conversation")
    with conversation:
        render_chat_history(
            st.session_state.messages,
            active_case_name=active_case_name,
            include_support=False,
            selectable_sources=True,
        )

    if mode != "qa":
        _render_placeholder_mode(mode)

    question = st.chat_input(
        "Ask a question about the VDR...",
        key="vdr-question-input",
        disabled=mode != "qa",
    )

    if question and mode == "qa":
        user_message = {
            "role": "user",
            "content": question,
        }
        st.session_state.messages.append(user_message)

        # Append new turns inside the same container, above the input.
        with conversation:
            with st.chat_message("user"):
                st.markdown(question)

            with st.spinner("Searching VDR..."): #loading symbol and message while answer generation 
                answer = run_qa_chain( #Core function that runs question answering chain and returns answers to user (core functionality of the app)
                    question=question, #what the user just asked
                    vector_store_id=active_vector_store, #which searchable vector store to use for answering
                    messages=st.session_state.messages, #session variables e.g. conversation history (context), active case, last answer, etc. 
                    manifest=active_manifest, #metadata about case (e.g. which files are in the case etc.)
                )

        assistant_message = build_assistant_message(answer)
        st.session_state.messages.append(assistant_message)
        st.session_state.last_answer = answer
        select_latest_support(st.session_state, st.session_state.messages)

        with conversation:
            render_answer(
                answer,
                active_case_name=active_case_name,
                message_index=len(st.session_state.messages) - 1,
                include_support=False,
                selectable_sources=True,
            )

selected_answer, _, selected_source_index = resolve_selected_support(
    st.session_state,
    st.session_state.messages,
    st.session_state.last_answer,
)
with support_column:
    render_source_panel(
        selected_answer,
        active_case_name=active_case_name,
        selected_source_index=selected_source_index,
    )
