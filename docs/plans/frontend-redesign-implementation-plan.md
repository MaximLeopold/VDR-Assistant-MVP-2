# VDR Assistant Front-End Redesign Implementation Plan

**Status:** Planning artifact; production implementation not yet authorized

**Date:** 29 September 2026

**Design basis:** [Front-end redesign design brief](frontend-redesign-design-brief.md)

**Visual reference:** [Interactive VDR UX directions](assets/vdr-ux-directions.html)

## Inspected baseline

- Branch: `Accepted-Development-Baseline`
- Inspected HEAD: `c6425714b139860fcef23c5cc1146aa1bde10255`
- Existing unrelated untracked file: `docs/team-member-fallback-setup.md`
- Application entry point: `app/main.py`
- UI modules: `src/ui/`
- Current Q&A backend and accepted evidence/release behavior remain protected.

The commit and working-tree observations are dated inspection evidence. Recheck them immediately before implementation.

## Implementation strategy

Implement one coherent front-end milestone in sequential vertical slices. Do not split navigation, landing, workspace, and evidence behavior into independent parallel implementations. They share session-state and case-isolation contracts.

The implementation order is:

1. Shared UI tokens, navigation state, and application shell.
2. Landing page and case-card presentation.
3. Workspace navigation and placeholder work modes.
4. Q&A source summary and contextual support panel.
5. Case Management & Ingestion visual integration.
6. Responsive review, focused tests, full regression suite, and manual acceptance.

Each stage should leave the application importable and its focused tests passing.

## UI state contract

Introduce UI-owned state without changing business schemas.

| State | Allowed values | Purpose |
| --- | --- | --- |
| Application view | `landing`, `workspace`, `management` | Top-level visual route |
| Work mode | `qa`, `analyst`, `researcher`, `summarize` | Active workspace surface |
| Selected support answer | Assistant-message index or none | Answer shown in the contextual panel |
| Selected support source | Stable source position/identity or none | Evidence item to expand or emphasize |

Rules:

- Initial application view is `landing`.
- Activating a case changes the view to `workspace`, sets work mode to `qa`, and clears all previous-case Q&A and support-selection state.
- Changing work mode preserves the active case and Q&A history.
- Entering and leaving management preserves the active case unless the existing workflow explicitly closes or replaces it.
- Closing or switching cases clears messages, `last_answer`, selected support answer, and selected source.
- A newly generated answer becomes the selected contextual answer.
- Invalid or stale view/support state fails safely to landing, Q&A, or the newest valid answer.

## File-by-file plan

### New: `.streamlit/config.toml`

Purpose: configure the supported native Streamlit theme baseline.

Planned contents:

- light base theme;
- approved primary brand accent;
- neutral application background/surface colors;
- readable text color; and
- a supported sans-serif family.

Constraints:

- Keep this limited to documented Streamlit theme options.
- Do not place secrets or environment-specific settings here.
- Keep component-specific styling in the shared UI style module.

### New: `assets/brand/bertelsmann-investments-logo.svg`

Purpose: local runtime-safe brand asset.

Requirements:

- Source from an approved official Bertelsmann Investments asset or a user-supplied approved file.
- Store locally; do not hotlink the website.
- Preserve the original logo geometry and brand colors.
- Do not create an imitation or text-only substitute when an approved asset is available.
- Verify transparent/light-background rendering.

If an official asset cannot be obtained cleanly, stop and request the approved SVG or PNG rather than scraping an unsuitable website fragment.

### New: `src/ui/theme.py`

Purpose: centralize presentation tokens and narrowly scoped CSS.

Planned responsibilities:

- `apply_app_theme()` injects the shared CSS once per rerun.
- Define product-specific CSS custom properties for brand, neutral, status, category, spacing, radius, and shadow values.
- Style only explicit application classes/keys and stable Streamlit surfaces.
- Provide allowlisted category/status class helpers.
- Respect readable contrast and keyboard focus.

Constraints:

- No global hiding of Streamlit controls.
- No broad selectors based on generated element indices.
- No changes to data or application behavior.
- Keep existing synthesized-answer styling localized unless deliberately consolidated with tests.

### New: `src/ui/navigation.py`

Purpose: own the UI navigation and contextual-selection state contract.

Planned responsibilities:

- Constants or typed values for application views and work modes.
- Work-mode labels, source-boundary labels, and placeholder descriptions.
- Initialize and validate UI navigation state.
- Transition helpers for landing, workspace, management, and work-mode changes.
- Helpers to select/reset the contextual answer and source.
- A resolver that returns the selected valid `VDRAnswer` from message history, falling back safely to the newest valid answer.

Constraints:

- This is UI state only.
- Do not modify `src/config/constants.py` backend workflow meanings merely to populate navigation.
- Analyst, Researcher, and Summarize must not call an unsupported chain.
- State reset must integrate with existing case isolation.

### New: `src/ui/case_catalog.py`

Purpose: create presentation-only case-card view models.

Planned responsibilities:

- Immutable `CaseCardMetadata` and `CaseCardView` definitions.
- A sanitized mapping for approved presentation metadata.
- Initial metadata for `Project Logo`:
  - description: `Regulatory Information Management Software for LifeScience`;
  - visible category: `PharmaTech`;
  - color family: `Life Science Software`;
  - transaction label: `Active Transaction`.
- Derive status and last-updated date from the existing `PreparedCase` and manifest.
- Safe generic fallback metadata for unconfigured cases.
- Allowlisted category-to-style-token mapping.

Constraints:

- Do not change registry or manifest schemas.
- Key presentation overrides by a sanitized non-path value, preferably the case display name for the current codename.
- Do not commit VDR paths, OpenAI IDs, source filenames, or private transaction details.
- A missing metadata entry must not prevent a prepared case from appearing.

### Modify: `app/main.py`

Purpose: become a thin top-level visual router while preserving orchestration.

Planned changes:

- Keep `st.set_page_config(..., layout="wide")` as the first Streamlit command.
- Apply the shared theme.
- Initialize case, setup, and UI navigation state.
- Load prepared cases through the existing registry loader.
- Route between landing, management, and workspace views.
- Replace the current global title/caption with view-specific headers.
- On card activation, call the existing `activate_case(...)`, then transition to Q&A workspace and rerun.
- On close/switch, call the existing close/activation helpers and clear contextual support state.
- Build the workspace main/support columns and render the right panel in the support column.
- Keep `run_qa_chain(...)`, validated Q&A inputs, settings validation, message persistence, and answer creation behavior unchanged.
- Set the newly appended assistant message as the selected contextual answer.
- Route placeholder modes before obtaining Q&A inputs or calling the chain.

Constraints:

- Do not run validation or OpenAI calls on landing or placeholder pages unnecessarily.
- Do not duplicate Q&A orchestration in another module.
- Preserve current error handling for invalid/incomplete cases and missing settings.
- Keep the main module readable by extracting presentation/state details into `src/ui/`.

### Modify: `src/ui/case_selection.py`

Purpose: replace the selectbox entry screen with a card-based landing renderer while preserving activation and isolation helpers.

Planned changes:

- Preserve `initialize_case_session`, `activate_case`, `close_active_case`, `get_active_case`, and `active_case_qa_inputs` semantics.
- Render prepared cases as responsive cards using `CaseCardView` values.
- Show display name, description, category, transaction label, status, and updated date.
- Use a unique stable button key per case.
- Return the selected `PreparedCase` without activating it internally.
- Replace `render_prepare_new_case_action()` with the lower Case Management & Ingestion callout and database icon.
- Extend history clearing so contextual support-selection state cannot survive a case switch.

Constraints:

- No VDR paths or resource identifiers in cards.
- Incomplete cases remain visible with a clear unavailable/attention state and cannot enter Q&A unsafely.
- No work-mode list on the cards.
- No duplicate management action in the landing header.

### Modify: `src/ui/sidebar.py`

Purpose: render stable workspace navigation instead of the current workflow selectbox.

Planned changes:

- Remove dependency on `SUPPORTED_MODES` for front-end navigation.
- Render brand identity, All VDRs action, active VDR context, and four work-mode controls.
- Render Reset chat only where it is relevant to Q&A.
- Render the workspace Case Management & Ingestion utility action.
- Return a named/typed navigation intent rather than expanding an opaque positional tuple.
- Clearly mark the active work mode.

Constraints:

- Navigation labels are exactly `Q&A`, `Analyst`, `Researcher`, and `Summarize`.
- Do not append `Coming soon` to those labels.
- Button actions update only UI state or call existing case/chat reset paths in `app/main.py`.

### Modify: `src/ui/chat.py`

Purpose: keep answer rendering in the center column and put concise citations directly beneath each answer.

Planned changes:

- Split answer-body rendering from contextual evidence/quotation rendering.
- Preserve answer Markdown exactly and retain current trust/release captions.
- Add a cited-source summary beneath each valid released answer.
- Use `answer.sources` as the primary ordered source list; use safe fallback display values only when required.
- Prefix the safe resolver breadcrumb with the active case display name in the UI layer without changing stored source identity.
- Show at most three source rows initially and place the remainder in one expander.
- Preserve worksheet detail.
- Add an accessible action to select an answer/source for the contextual panel.
- Render conversation history with stable unique widget/container keys.
- Preserve safe fallback behavior for legacy or invalid stored answer payloads.

Constraints:

- Do not modify `VDRAnswer`, `SourceReference`, or citation resolver output.
- Do not recalculate, re-rank, filter, or reinterpret evidence.
- Do not change answer status, warnings, or release behavior.
- Do not duplicate full evidence excerpts beneath the answer.

### Modify: `src/ui/source_panel.py`

Purpose: replace the sidebar Sources list with the contextual support panel rendered in the current right-column container.

Planned changes:

- Stop writing through `st.sidebar`.
- Accept the selected answer, active case display name, and selected source state.
- Render only **Evidence** and **Verified quotations** as the primary sections.
- Reuse the existing evidence rendering behavior, including Best/Additional roles, Structured presentation, raw retrieval, truncation notices, and warnings.
- Show complete safe breadcrumbs for evidence and quotation entries.
- Emphasize or initially expand the selected source when possible with normal Streamlit state.
- Show a useful empty state before an answer exists.
- Keep warnings visible without creating a third Sources section.

Constraints:

- Do not alter evidence selection or verification.
- Do not omit currently available support merely because it moves to the right column.
- Keep raw retrieval and Structured evidence behavior behind the existing disclosure controls.

### Modify: `src/ui/new_case_setup.py`

Purpose: visually integrate the accepted ingestion workflow into the new Case Management & Ingestion shell.

Planned changes:

- Update headings, explanatory copy, spacing, section grouping, and status presentation.
- Add a clear route back to the landing page or active workspace through the shared navigation shell.
- Apply shared styles to existing stages and actions.

Constraints:

- Perform this stage last.
- Preserve all workflow functions, upload/recovery actions, validation, button gating, callbacks, and state transitions.
- Do not rename operational concepts in ways that change their meaning.
- Do not perform live ingestion during visual validation.

### Modify: `tests/test_case_selection.py`

Add or update tests for:

- multiple card rendering;
- Project Logo presentation metadata;
- safe fallback metadata;
- unique per-case action keys;
- incomplete-case behavior;
- single landing-page management action; and
- clearing contextual support state on case activation/close.

Retain all existing case-isolation and Q&A-input tests.

### Modify: `tests/test_chat_ui.py`

Add or update tests for:

- answer Markdown and trust caption preservation;
- three visible cited sources plus expandable remainder;
- complete folder/worksheet breadcrumb rendering;
- Project Logo prefixing at presentation time;
- no duplicate Sources section;
- Evidence and Verified quotations rendering in the support panel;
- selected answer/source behavior;
- legacy/invalid history fallback; and
- existing evidence, Structured, raw retrieval, quote, table, and truncation behavior.

### Modify: `tests/test_new_case_setup_ui.py`

Update only assertions affected by presentation copy or containers. Retain all behavior/gating assertions for preparation, Excel handling, upload, recovery, registration, and completion.

### New: `tests/test_ui_navigation.py`

Test:

- default view and work mode;
- valid transitions;
- fallback from invalid/stale state;
- preservation of the active case/history across work-mode changes;
- clearing support selection on reset/close/switch;
- newest-answer selection; and
- historical-answer resolution without changing stored payloads.

### New: `tests/test_case_catalog.py`

Test:

- exact Project Logo metadata;
- manifest-derived status and update date;
- incomplete/missing-manifest fallback;
- unknown-case fallback; and
- category-style allowlisting.

### Protected files and modules

Do not modify unless a separately approved blocker is demonstrated:

- `src/chains/`
- `src/retrieval/`
- `src/validation/`
- `src/prompts/`
- `src/presentation/`
- `src/ingestion/`
- `src/schemas/`
- `src/config/case_registry.py`
- `src/config/constants.py`
- Q&A/ingestion architecture contracts

## Detailed stage gates

### Stage 1: shell and state

Complete when navigation state has focused unit tests, the app opens to landing, and no Q&A/ingestion code changes are present.

### Stage 2: landing

Complete when cards render from prepared cases, Project Logo metadata appears, management has one landing route, and activation still clears previous-case state.

### Stage 3: workspace and placeholders

Complete when all four modes are visible, source boundaries are correct, placeholder modes are inert, and returning to Q&A preserves its history.

### Stage 4: Q&A and support

Complete when citations sit beneath answers, full breadcrumbs are available, historical support can be selected, and the right panel contains only Evidence and Verified quotations without changing support content.

### Stage 5: management presentation

Complete when the existing preparation/ingestion workflow sits inside the new shell and all existing gating tests still pass.

### Stage 6: validation

Complete when focused and full offline tests pass, the diff contains only approved UI/config/test/assets, and manual responsive review is recorded.

## Validation plan

Use the repository's configured virtual environment and documented setup. Do not use live OpenAI operations.

1. Run focused tests:

   ```powershell
   & .\.venv\Scripts\python.exe -m pytest tests/test_ui_navigation.py tests/test_case_catalog.py tests/test_case_selection.py tests/test_chat_ui.py tests/test_new_case_setup_ui.py
   ```

2. Run the full offline suite with fake credentials and blocked network access as described in `docs/development.md`.
3. Run:

   ```powershell
   git diff --check
   git status --short
   ```

4. Confirm no protected module changed.
5. Launch Streamlit locally without submitting a Q&A request:

   ```powershell
   & .\.venv\Scripts\python.exe -m streamlit run app/main.py --server.address 127.0.0.1
   ```

6. Manually inspect:
   - landing at wide and narrow widths;
   - card metadata and incomplete-case state;
   - Q&A workspace navigation;
   - all placeholder modes and boundary labels;
   - historical answer/source selection using offline test data where possible;
   - support-panel stacking at narrow width; and
   - Case Management visual integration without initiating uploads.

A live Q&A or ingestion acceptance requires separate explicit authorization.

## Documentation after implementation

Do not update maintained architecture, project status, project history, or milestone handovers during implementation unless separately requested after acceptance. The initial change is intended to preserve product architecture. If implementation reveals an architectural change is necessary, stop and request a design decision rather than silently expanding scope.
