"""UI-only navigation and contextual-support state."""

from __future__ import annotations

from collections.abc import MutableMapping, Sequence
from dataclasses import dataclass
from typing import Literal

from pydantic import ValidationError

from src.schemas.answer import VDRAnswer


AppView = Literal["landing", "workspace", "management"]
WorkMode = Literal["qa", "analyst", "researcher", "summarize"]

LANDING_VIEW: AppView = "landing"
WORKSPACE_VIEW: AppView = "workspace"
MANAGEMENT_VIEW: AppView = "management"

APP_VIEW_KEY = "ui_app_view"
WORK_MODE_KEY = "ui_work_mode"
MANAGEMENT_RETURN_VIEW_KEY = "ui_management_return_view"
SUPPORT_MESSAGE_INDEX_KEY = "ui_support_message_index"
SUPPORT_SOURCE_INDEX_KEY = "ui_support_source_index"


@dataclass(frozen=True)
class WorkModeDefinition:
    """Presentation metadata for one workspace mode."""

    key: WorkMode
    label: str
    source_boundary: str
    description: str
    implemented: bool


WORK_MODE_DEFINITIONS: tuple[WorkModeDefinition, ...] = (
    WorkModeDefinition(
        key="qa",
        label="Q&A",
        source_boundary="VDR only",
        description="Ask questions grounded exclusively in this VDR.",
        implemented=True,
    ),
    WorkModeDefinition(
        key="analyst",
        label="Analyst",
        source_boundary="VDR + calculation and analysis",
        description=(
            "Compare, calculate, and investigate information from the active VDR."
        ),
        implemented=False,
    ),
    WorkModeDefinition(
        key="researcher",
        label="Researcher",
        source_boundary="VDR + external research",
        description=(
            "Extend VDR analysis with clearly identified external information."
        ),
        implemented=False,
    ),
    WorkModeDefinition(
        key="summarize",
        label="Summarize",
        source_boundary="VDR only",
        description="Create focused summaries from the active VDR.",
        implemented=False,
    ),
)

WORK_MODES = {definition.key: definition for definition in WORK_MODE_DEFINITIONS}
APP_VIEWS: set[AppView] = {LANDING_VIEW, WORKSPACE_VIEW, MANAGEMENT_VIEW}


def initialize_navigation_state(
    state: MutableMapping,
    *,
    has_active_case: bool,
) -> None:
    """Initialize and fail closed on invalid UI-only navigation state."""

    default_view: AppView = WORKSPACE_VIEW if has_active_case else LANDING_VIEW
    if state.get(APP_VIEW_KEY) not in APP_VIEWS:
        state[APP_VIEW_KEY] = default_view
    if not has_active_case and state[APP_VIEW_KEY] == WORKSPACE_VIEW:
        state[APP_VIEW_KEY] = LANDING_VIEW

    if state.get(WORK_MODE_KEY) not in WORK_MODES:
        state[WORK_MODE_KEY] = "qa"

    return_view = state.get(MANAGEMENT_RETURN_VIEW_KEY)
    if return_view not in {LANDING_VIEW, WORKSPACE_VIEW}:
        state[MANAGEMENT_RETURN_VIEW_KEY] = default_view

    state.setdefault(SUPPORT_MESSAGE_INDEX_KEY, None)
    state.setdefault(SUPPORT_SOURCE_INDEX_KEY, None)


def current_view(state: MutableMapping) -> AppView:
    """Return the validated current application view."""

    value = state.get(APP_VIEW_KEY)
    return value if value in APP_VIEWS else LANDING_VIEW


def current_work_mode(state: MutableMapping) -> WorkMode:
    """Return the validated current work mode."""

    value = state.get(WORK_MODE_KEY)
    return value if value in WORK_MODES else "qa"


def set_work_mode(state: MutableMapping, mode: str) -> None:
    """Select a valid workspace mode without changing the active case."""

    state[WORK_MODE_KEY] = mode if mode in WORK_MODES else "qa"
    state[APP_VIEW_KEY] = WORKSPACE_VIEW


def go_to_landing(state: MutableMapping) -> None:
    state[APP_VIEW_KEY] = LANDING_VIEW
    state[WORK_MODE_KEY] = "qa"
    clear_support_selection(state)


def go_to_workspace(state: MutableMapping, *, mode: WorkMode = "qa") -> None:
    state[APP_VIEW_KEY] = WORKSPACE_VIEW
    state[WORK_MODE_KEY] = mode


def go_to_management(
    state: MutableMapping,
    *,
    has_active_case: bool,
) -> None:
    state[MANAGEMENT_RETURN_VIEW_KEY] = (
        WORKSPACE_VIEW if has_active_case else LANDING_VIEW
    )
    state[APP_VIEW_KEY] = MANAGEMENT_VIEW


def leave_management(state: MutableMapping, *, has_active_case: bool) -> None:
    requested = state.get(MANAGEMENT_RETURN_VIEW_KEY)
    if requested == WORKSPACE_VIEW and has_active_case:
        state[APP_VIEW_KEY] = WORKSPACE_VIEW
    else:
        state[APP_VIEW_KEY] = LANDING_VIEW


def clear_support_selection(state: MutableMapping) -> None:
    state[SUPPORT_MESSAGE_INDEX_KEY] = None
    state[SUPPORT_SOURCE_INDEX_KEY] = None


def select_support(
    state: MutableMapping,
    *,
    message_index: int,
    source_index: int | None = None,
) -> None:
    """Select one persisted assistant answer for contextual display."""

    if not isinstance(message_index, int) or message_index < 0:
        clear_support_selection(state)
        return
    if source_index is not None and (
        not isinstance(source_index, int) or source_index < 0
    ):
        source_index = None
    state[SUPPORT_MESSAGE_INDEX_KEY] = message_index
    state[SUPPORT_SOURCE_INDEX_KEY] = source_index


def select_latest_support(
    state: MutableMapping,
    messages: Sequence[dict],
) -> None:
    """Select the newest valid structured assistant message."""

    for index in range(len(messages) - 1, -1, -1):
        message = messages[index]
        if message.get("role") != "assistant" or message.get("vdr_answer") is None:
            continue
        try:
            VDRAnswer.model_validate(message["vdr_answer"])
        except ValidationError:
            continue
        select_support(state, message_index=index)
        return
    clear_support_selection(state)


def resolve_selected_support(
    state: MutableMapping,
    messages: Sequence[dict],
    fallback: VDRAnswer | None,
) -> tuple[VDRAnswer | None, int | None, int | None]:
    """Resolve contextual support without mutating persisted answer payloads."""

    requested_index = state.get(SUPPORT_MESSAGE_INDEX_KEY)
    candidate_indexes: list[int] = []
    if isinstance(requested_index, int):
        candidate_indexes.append(requested_index)
    candidate_indexes.extend(
        index
        for index in range(len(messages) - 1, -1, -1)
        if index != requested_index
    )

    for index in candidate_indexes:
        if index < 0 or index >= len(messages):
            continue
        message = messages[index]
        if message.get("role") != "assistant" or message.get("vdr_answer") is None:
            continue
        try:
            answer = VDRAnswer.model_validate(message["vdr_answer"])
        except ValidationError:
            continue
        source_index = state.get(SUPPORT_SOURCE_INDEX_KEY)
        if not isinstance(source_index, int) or not 0 <= source_index < len(
            answer.sources
        ):
            source_index = None
        return answer, index, source_index

    return fallback, None, None
