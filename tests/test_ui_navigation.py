from src.schemas.answer import VDRAnswer
from src.schemas.evidence import SourceReference
from src.ui import chat, navigation


def test_navigation_defaults_to_landing_without_active_case() -> None:
    state = {}

    navigation.initialize_navigation_state(state, has_active_case=False)

    assert navigation.current_view(state) == "landing"
    assert navigation.current_work_mode(state) == "qa"
    assert state[navigation.SUPPORT_MESSAGE_INDEX_KEY] is None
    assert state[navigation.SUPPORT_SOURCE_INDEX_KEY] is None


def test_navigation_defaults_to_workspace_for_existing_active_case() -> None:
    state = {}

    navigation.initialize_navigation_state(state, has_active_case=True)

    assert navigation.current_view(state) == "workspace"
    assert navigation.current_work_mode(state) == "qa"


def test_invalid_navigation_state_fails_closed() -> None:
    state = {
        navigation.APP_VIEW_KEY: "unknown",
        navigation.WORK_MODE_KEY: "compare",
    }

    navigation.initialize_navigation_state(state, has_active_case=False)

    assert navigation.current_view(state) == "landing"
    assert navigation.current_work_mode(state) == "qa"


def test_work_mode_change_preserves_unowned_state() -> None:
    messages = [{"role": "user", "content": "Keep me"}]
    state = {"messages": messages, "active_case": object()}
    navigation.initialize_navigation_state(state, has_active_case=True)

    navigation.set_work_mode(state, "analyst")

    assert navigation.current_view(state) == "workspace"
    assert navigation.current_work_mode(state) == "analyst"
    assert state["messages"] is messages
    assert "active_case" in state


def test_management_returns_to_originating_view() -> None:
    state = {}
    navigation.initialize_navigation_state(state, has_active_case=True)

    navigation.go_to_management(state, has_active_case=True)
    assert navigation.current_view(state) == "management"

    navigation.leave_management(state, has_active_case=True)
    assert navigation.current_view(state) == "workspace"


def test_latest_valid_answer_becomes_selected_support() -> None:
    older = VDRAnswer(answer="Older")
    newer = VDRAnswer(
        answer="Newer",
        sources=[SourceReference(display_name="VDR → Report.pdf")],
    )
    messages = [
        chat.build_assistant_message(older),
        {"role": "user", "content": "Question"},
        chat.build_assistant_message(newer),
    ]
    state = {}
    navigation.initialize_navigation_state(state, has_active_case=True)

    navigation.select_latest_support(state, messages)
    resolved, message_index, source_index = navigation.resolve_selected_support(
        state,
        messages,
        fallback=None,
    )

    assert resolved == newer
    assert message_index == 2
    assert source_index is None


def test_historical_source_selection_does_not_mutate_payload() -> None:
    answer = VDRAnswer(
        answer="Historical",
        sources=[SourceReference(display_name="VDR → Finance → Report.pdf")],
    )
    message = chat.build_assistant_message(answer)
    original = dict(message["vdr_answer"])
    state = {}
    navigation.initialize_navigation_state(state, has_active_case=True)

    navigation.select_support(state, message_index=0, source_index=0)
    resolved, message_index, source_index = navigation.resolve_selected_support(
        state,
        [message],
        fallback=None,
    )

    assert resolved == answer
    assert message_index == 0
    assert source_index == 0
    assert message["vdr_answer"] == original


def test_clearing_support_removes_answer_and_source_selection() -> None:
    state = {}
    navigation.select_support(state, message_index=2, source_index=1)

    navigation.clear_support_selection(state)

    assert state[navigation.SUPPORT_MESSAGE_INDEX_KEY] is None
    assert state[navigation.SUPPORT_SOURCE_INDEX_KEY] is None
