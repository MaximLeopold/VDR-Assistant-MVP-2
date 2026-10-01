from datetime import datetime, timezone
import json
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from src.config.case_registry import PreparedCase
from src.config import settings
from src.context.conversation_context import build_conversation_context
from src.ingestion.manifest import VDRManifest
from src.ingestion.manifest_persistence import create_manifest
from src.schemas.answer import VDRAnswer
from src.schemas.evidence import SourceReference, VerifiedEvidenceExcerpt
from src.ui.navigation import SUPPORT_MESSAGE_INDEX_KEY, SUPPORT_SOURCE_INDEX_KEY
from src.ui import case_selection, sidebar


def manifest(case_name: str, vector_store_id: str) -> VDRManifest:
    now = datetime(2026, 1, 1, tzinfo=timezone.utc)
    return VDRManifest(
        schema_version=2,
        snapshot_state="sealed",
        case_name=case_name,
        vector_store_id=vector_store_id,
        created_at=now,
        updated_at=now,
        total_files=0,
        supported_files=0,
        unsupported_files=0,
        ignored_files=0,
        error_files=0,
        files=[],
    )


def prepared_case(case_id: str, case_name: str, vector_store_id: str):
    case_manifest = manifest(case_name, vector_store_id)
    return PreparedCase(
        case_id=case_id,
        vdr_folder=Path("test-fixtures") / case_id / "VDR",
        case_name=case_name,
        manifest=case_manifest,
        vector_store_id=vector_store_id,
    )


def make_registered_case(
    root: Path,
    case_id: str,
    case_name: str,
    vector_store_id: str,
) -> Path:
    vdr_folder = root / case_id / "VDR"
    vdr_folder.mkdir(parents=True)
    candidate=manifest(case_name,vector_store_id)
    candidate.root_path=str(vdr_folder.resolve())
    create_manifest(candidate,vdr_folder)
    return vdr_folder


def write_registry(path: Path, cases: list[dict]) -> None:
    path.write_text(json.dumps({"cases": cases}), encoding="utf-8")


def button_with_label(app: AppTest, label: str):
    return next(button for button in app.button if button.label == label)


@pytest.fixture
def chat_app(tmp_path: Path, monkeypatch):
    vdr_folder = make_registered_case(
        tmp_path, "case-a", "Synthetic Case", "vs_synthetic",
    )
    registry_path = tmp_path / "cases.json"
    write_registry(
        registry_path,
        [{"case_id": "case-a", "vdr_folder": str(vdr_folder)}],
    )
    monkeypatch.setattr(settings, "CASE_REGISTRY_PATH", str(registry_path))
    monkeypatch.setattr(settings, "OPENAI_API_KEY", "offline-test-key")
    calls = []

    def fake_qa(**kwargs):
        calls.append(kwargs)
        return VDRAnswer(
            answer=f"Answer {len(calls)}",
            sources=[
                SourceReference(
                    file_id=f"file-synthetic-{index}",
                    display_name=f"VDR → Folder → Document {index}.pdf",
                    evidence_selection_status="completed",
                    evidence=["Synthetic support."] if index == 1 else [],
                    selected_evidence=[VerifiedEvidenceExcerpt(
                        role="best_support", passage_index=0,
                        text="Synthetic support.",
                    )] if index == 1 else [],
                )
                for index in range(1, 7)
            ],
        )

    monkeypatch.setattr("src.chains.qa_chain.run_qa_chain", fake_qa)
    app = AppTest.from_file("app/main.py").run()
    button_with_label(app, "Open VDR Workspace").click().run()
    assert not app.exception
    return app, calls


def test_chat_input_stays_after_latest_answer_on_submit_and_rerun(chat_app):
    app, calls = chat_app
    for turn in range(1, 3):
        app.chat_input[0].set_value(f"Question {turn}").run()
        assert not app.exception
        assert len(calls) == turn
        elements = list(app.main)
        input_index = next(
            index for index, element in enumerate(elements)
            if element.type == "chat_input"
        )
        answer_index = next(
            index for index, element in enumerate(elements)
            if element.type == "markdown" and element.value == f"Answer {turn}"
        )
        assert answer_index < input_index
        app.run()
        assert not app.exception
        elements = list(app.main)
        assert max(
            index for index, element in enumerate(elements)
            if element.type == "chat_message"
        ) < next(
            index for index, element in enumerate(elements)
            if element.type == "chat_input"
        )
        assert len(calls) == turn


def test_work_modes_share_visible_history_and_only_qa_accepts_questions(chat_app):
    app, calls = chat_app
    app.chat_input[0].set_value("Who are the competitors?").run()
    messages = app.session_state["messages"]
    support_index = app.session_state[SUPPORT_MESSAGE_INDEX_KEY]

    for label in ["Researcher", "Analyst", "Summarize", "Q&A"]:
        button_with_label(app, label).click().run()
        assert not app.exception
        assert app.session_state["messages"] == messages
        assert app.session_state[SUPPORT_MESSAGE_INDEX_KEY] == support_index
        assert [message.name for message in app.chat_message] == ["user", "assistant"]
        assert any(item.value == "Answer 1" for item in app.markdown)
        assert any(item.value == "### Evidence" for item in app.markdown)
        assert app.chat_input[0].disabled is (label != "Q&A")
        assert len(calls) == 1

    app.chat_input[0].set_value("Tell me more about those companies.").run()
    assert not app.exception
    assert len(calls) == 2
    assert "Who are the competitors?" in build_conversation_context(calls[-1]["messages"])

    button_with_label(app, "Researcher").click().run()
    button_with_label(app, "Reset conversation").click().run()
    assert not app.exception
    assert app.session_state["messages"] == []
    assert app.session_state["last_answer"] is None
    assert app.session_state[SUPPORT_MESSAGE_INDEX_KEY] is None
    assert len(calls) == 2
    button_with_label(app, "Q&A").click().run()
    assert not app.chat_message


def test_more_sources_can_select_sixth_source_of_a_historical_answer(chat_app):
    app, calls = chat_app
    app.chat_input[0].set_value("Question 1").run()
    app.chat_input[0].set_value("Question 2").run()
    next(
        button for button in app.button
        if button.key == "support-vdr-answer-history-1-5"
    ).click().run()

    assert not app.exception
    assert app.session_state[SUPPORT_MESSAGE_INDEX_KEY] == 1
    assert app.session_state[SUPPORT_SOURCE_INDEX_KEY] == 5
    source_expanders = [
        expander for expander in app.expander
        if expander.label.startswith("Synthetic Case → Folder → Document")
    ]
    assert len(source_expanders) == 6
    assert source_expanders[-1].proto.expanded
    assert len(calls) == 2


def test_startup_initializes_with_no_selected_case() -> None:
    state = {}

    case_selection.initialize_case_session(state)

    assert state == {
        "messages": [],
        "last_answer": None,
        "selected_case_id": None,
        "active_case": None,
    }
    assert case_selection.get_active_case(state) is None


def test_normal_chat_settings_do_not_require_legacy_single_case_values(
    monkeypatch,
) -> None:
    monkeypatch.setattr(settings, "OPENAI_API_KEY", "test-key")
    monkeypatch.setattr(settings, "VECTOR_STORE_ID", None)
    monkeypatch.setattr(settings, "VDR_FOLDER", None)

    assert settings.validate_settings() == []


def test_selection_stores_case_and_clears_previous_answer_state() -> None:
    selected = prepared_case("case-a", "Case A", "vs_a")
    state = {
        "messages": [{"role": "assistant", "content": "Old answer"}],
        "last_answer": VDRAnswer(answer="Old answer"),
    }

    case_selection.activate_case(state, selected)

    assert state["selected_case_id"] == "case-a"
    assert state["active_case"] is selected
    assert state["messages"] == []
    assert state["last_answer"] is None


def test_selected_manifest_and_vector_store_are_exact_qa_inputs() -> None:
    selected = prepared_case("case-a", "Case A", "vs_a")

    vector_store_id, selected_manifest = case_selection.active_case_qa_inputs(
        selected
    )

    assert vector_store_id == "vs_a"
    assert selected_manifest is selected.manifest


def test_close_case_returns_to_selection_and_removes_sources() -> None:
    selected = prepared_case("case-a", "Case A", "vs_a")
    old_answer = VDRAnswer(answer="Old answer", source_files=["Old.pdf"])
    state = {}
    case_selection.initialize_case_session(state)
    case_selection.activate_case(state, selected)
    state["messages"] = [
        {
            "role": "assistant",
            "content": old_answer.answer,
            "vdr_answer": old_answer.model_dump(mode="json"),
        }
    ]
    state["last_answer"] = old_answer

    case_selection.close_active_case(state)

    assert case_selection.get_active_case(state) is None
    assert state["selected_case_id"] is None
    assert state["active_case"] is None
    assert state["messages"] == []
    assert state["last_answer"] is None


def test_switching_a_to_b_clears_a_context_before_b() -> None:
    case_a = prepared_case("case-a", "Case A", "vs_a")
    case_b = prepared_case("case-b", "Case B", "vs_b")
    state = {}
    case_selection.initialize_case_session(state)
    case_selection.activate_case(state, case_a)
    state["messages"] = [
        {"role": "user", "content": "Question only for Case A"},
        {"role": "assistant", "content": "Answer only for Case A"},
    ]
    state["last_answer"] = VDRAnswer(
        answer="Answer only for Case A",
        source_files=["Case A source.pdf"],
    )

    case_selection.activate_case(state, case_b)

    assert case_selection.get_active_case(state) is case_b
    assert state["messages"] == []
    assert state["last_answer"] is None
    assert build_conversation_context(state["messages"]) == ""


def test_inconsistent_active_case_state_fails_closed_and_clears_history() -> None:
    state = {
        "selected_case_id": "case-b",
        "active_case": prepared_case("case-a", "Case A", "vs_a"),
        "messages": [{"role": "user", "content": "Old context"}],
        "last_answer": VDRAnswer(answer="Old answer"),
    }

    assert case_selection.get_active_case(state) is None
    assert state["messages"] == []
    assert state["last_answer"] is None
    assert state["selected_case_id"] is None
    assert state["active_case"] is None


def test_missing_active_case_object_clears_orphaned_case_state() -> None:
    state = {
        "selected_case_id": "case-a",
        "active_case": None,
        "messages": [{"role": "user", "content": "Old context"}],
        "last_answer": VDRAnswer(answer="Old answer"),
    }

    assert case_selection.get_active_case(state) is None
    assert state["messages"] == []
    assert state["last_answer"] is None
    assert state["selected_case_id"] is None


def test_invalid_case_cannot_supply_qa_inputs() -> None:
    invalid = PreparedCase(
        case_id="invalid",
        vdr_folder=Path("unavailable") / "VDR",
        error="The case manifest is invalid.",
    )

    with pytest.raises(case_selection.ActiveCaseError, match="manifest"):
        case_selection.active_case_qa_inputs(invalid)


class FakeCaseSelectionStreamlit:
    def __init__(self, open_case_id=None):
        self.open_case_id = open_case_id
        self.markdown_calls = []
        self.button_calls = []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        return False

    def columns(self, spec, **kwargs):
        count = spec if isinstance(spec, int) else len(spec)
        return [self for _ in range(count)]

    def container(self, **kwargs):
        return self

    def markdown(self, body, **kwargs):
        self.markdown_calls.append(body)

    def info(self, body):
        pass

    def button(self, label, **kwargs):
        self.button_calls.append((label, kwargs))
        return (
            kwargs.get("key") == f"open-case-{self.open_case_id}"
            and not kwargs.get("disabled", False)
        )


def test_case_cards_require_explicit_open_and_display_manifest_name(
    monkeypatch,
) -> None:
    valid = prepared_case("case-a", "Manifest Case A", "vs_a")
    invalid = PreparedCase(
        case_id="case-b",
        vdr_folder=Path("missing") / "VDR",
        error="The configured VDR folder is unavailable.",
    )
    fake_st = FakeCaseSelectionStreamlit()
    monkeypatch.setattr(case_selection, "st", fake_st)

    assert case_selection.render_case_selection([valid, invalid]) is None
    rendered = "\n".join(fake_st.markdown_calls)
    assert "Manifest Case A" in rendered
    assert "case-b" in rendered
    assert any(
        call[1]["key"] == "open-case-case-b" and call[1]["disabled"]
        for call in fake_st.button_calls
    )

    fake_st.open_case_id = "case-a"
    assert case_selection.render_case_selection([valid, invalid]) is valid


class FakeSidebar:
    def __init__(self):
        self.markdown_calls = []
        self.button_labels = []

    def image(self, *args, **kwargs):
        pass

    def caption(self, body):
        pass

    def markdown(self, body):
        self.markdown_calls.append(body)

    def divider(self):
        pass

    def button(self, label, **kwargs):
        self.button_labels.append(label)
        return False


class FakeSidebarStreamlit:
    def __init__(self):
        self.sidebar = FakeSidebar()


def test_active_sidebar_shows_case_name_without_vector_store_override(
    monkeypatch,
) -> None:
    fake_st = FakeSidebarStreamlit()
    monkeypatch.setattr(sidebar, "st", fake_st)

    actions = sidebar.render_sidebar("Manifest Case A", "qa")

    assert actions.work_mode == "qa"
    assert actions.reset_chat is False
    assert actions.show_landing is False
    assert actions.show_management is False
    assert "**Manifest Case A**" in fake_st.sidebar.markdown_calls
    assert fake_st.sidebar.button_labels == [
        "← All VDRs",
        "Q&A",
        "Analyst",
        "Researcher",
        "Summarize",
        "Case Management & Ingestion",
        "Reset conversation",
    ]


def test_streamlit_gate_opens_with_manifest_owned_case_inputs(
    tmp_path: Path,
    monkeypatch,
) -> None:
    vdr_folder = make_registered_case(
        tmp_path,
        "case-a",
        "Manifest Case A",
        "vs_case_a",
    )
    registry_path = tmp_path / "cases.json"
    write_registry(
        registry_path,
        [{"case_id": "case-a", "vdr_folder": str(vdr_folder)}],
    )
    monkeypatch.setattr(settings, "CASE_REGISTRY_PATH", str(registry_path))
    monkeypatch.setattr(settings, "OPENAI_API_KEY", "test-key")

    app = AppTest.from_file("app/main.py").run()
    assert len(app.exception) == 0
    assert len(app.chat_input) == 0
    button_with_label(app, "Open VDR Workspace").click().run()

    assert len(app.exception) == 0
    assert len(app.chat_input) == 1
    assert any("Manifest Case A" in message.value for message in app.markdown)
    active = app.session_state["active_case"]
    assert active.vector_store_id == "vs_case_a"
    assert active.manifest.case_name == "Manifest Case A"
    assert app.session_state["messages"] == []
    assert app.session_state["last_answer"] is None


def test_streamlit_missing_registry_blocks_chat(
    tmp_path: Path,
    monkeypatch,
) -> None:
    monkeypatch.setattr(
        settings,
        "CASE_REGISTRY_PATH",
        str(tmp_path / "missing-cases.json"),
    )

    app = AppTest.from_file("app/main.py").run()

    assert len(app.exception) == 0
    assert len(app.chat_input) == 0
    assert any("could not be found" in error.value for error in app.error)


def test_streamlit_invalid_case_card_blocks_chat_and_qa(
    tmp_path: Path,
    monkeypatch,
) -> None:
    registry_path = tmp_path / "cases.json"
    write_registry(
        registry_path,
        [
            {
                "case_id": "invalid-case",
                "vdr_folder": str(tmp_path / "missing" / "VDR"),
            }
        ],
    )
    monkeypatch.setattr(settings, "CASE_REGISTRY_PATH", str(registry_path))
    monkeypatch.setattr(settings, "OPENAI_API_KEY", "test-key")
    qa_calls = []
    monkeypatch.setattr(
        "src.chains.qa_chain.run_qa_chain",
        lambda **kwargs: qa_calls.append(kwargs),
    )

    app = AppTest.from_file("app/main.py").run()

    assert len(app.exception) == 0
    assert len(app.chat_input) == 0
    assert qa_calls == []
    open_button = button_with_label(app, "Open VDR Workspace")
    assert open_button.disabled is True
    assert any("Needs attention" in item.value for item in app.markdown)
