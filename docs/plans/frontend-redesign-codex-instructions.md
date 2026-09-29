# Codex Implementation Instructions: VDR Assistant Front-End Redesign

**Execution status:** Do not execute until the user explicitly authorizes production implementation.

**Design brief:** [frontend-redesign-design-brief.md](frontend-redesign-design-brief.md)

**Implementation plan:** [frontend-redesign-implementation-plan.md](frontend-redesign-implementation-plan.md)

**Mockup:** [assets/vdr-ux-directions.html](assets/vdr-ux-directions.html)

## Objective

Implement the approved AI Workbench front-end redesign for the Streamlit VDR Assistant. Change presentation and UI navigation only. Preserve all accepted Q&A, evidence, case-isolation, ingestion, recovery, manifest, publication, and OpenAI behavior.

## Required preflight

Before editing:

1. Read `AGENTS.md` completely.
2. Read:
   - `docs/project-status.md`
   - `docs/development.md`
   - `docs/architecture/qa-architecture.md`
   - `docs/architecture/ingestion-architecture.md`
   - `docs/architecture/case-and-snapshot-model.md`
   - relevant linked decisions
   - `docs/project-history.md` where it explains current UI/evidence trade-offs
3. Read the design brief, implementation plan, and mockup linked above.
4. Inspect the current branch, HEAD, working tree, and staged state.
5. Confirm the task is still on the intended accepted development baseline.
6. Preserve all unrelated work. In particular, treat `docs/team-member-fallback-setup.md` as pre-existing user work unless its status has changed.
7. Reinspect the current UI modules and tests. If the plan is stale or conflicts with code/tests, report the discrepancy before editing.

Do not change branches, create a worktree, stage, commit, push, merge, or modify remote resources unless the user separately authorizes that action.

## Mandatory architecture boundaries

- Raw VDR sources remain read-only.
- OpenAI File Search remains primary Q&A retrieval.
- Preserve primary answer -> combined support selection -> optional Structured evidence.
- Preserve the answer-wide verified Best-support release gate; quotations remain optional.
- Preserve case isolation and clear all previous-case answer/support state when switching cases.
- Preserve Excel worksheet-artifact provenance and never upload raw `.xlsx` files.
- Preserve known-ID retry/recovery and publication contracts.
- Do not run live OpenAI operations.
- Do not change prompts, models, retrieval, ranking, evidence selection, verification, answer release, ingestion, recovery, publication, schemas, manifests, or registry formats.

## Required user experience

### Landing

- Initial view is a branded VDR landing page.
- Render compact cards for all prepared cases.
- Project Logo displays:
  - `Regulatory Information Management Software for LifeScience`
  - `PharmaTech`
  - Life Science Software color family
  - `Active Transaction`
- Derive status and last-updated date from existing prepared-case/manifest data.
- Each usable case has **Open VDR Workspace**.
- Cards do not list work modes.
- Show exactly one landing-page **Case Management & Ingestion** callout beneath the cards, with a database icon and **Open Case Management** action.
- Do not put another Case Management action in the landing header.

### Workspace

- Stable left navigation shows All VDRs, active VDR, Q&A, Analyst, Researcher, and Summarize.
- Keep a workspace Case Management & Ingestion utility action.
- Q&A opens by default after case activation.
- Work-mode labels do not say `Coming soon`.
- Placeholder pages themselves may explain that Analyst, Researcher, and Summarize are coming soon.
- Show source boundaries:
  - Q&A: VDR only
  - Analyst: VDR + calculation and analysis
  - Researcher: VDR + external research
  - Summarize: VDR only
- Placeholder modes must not call Q&A or any unsupported backend.

### Q&A center

- Preserve answer Markdown and all current trust/release disclosures.
- Put a compact cited-source summary directly below each released answer.
- Show the first three sources and one expandable remainder.
- Render the complete safe breadcrumb, prefixed visually with the active VDR/case name.
- Preserve every available folder, subfolder, document, and worksheet segment.
- Do not display full evidence excerpts in this source summary.
- Allow the user to select an answer/source for contextual support.

### Contextual support

- Render in a responsive right-hand main-page column, not `st.sidebar`.
- Primary sections are exactly **Evidence** and **Verified quotations**.
- Do not render a duplicate Sources section.
- Preserve Best/Additional roles, verified quotation text, Structured evidence, raw retrieval, warnings, and truncation/disclosure behavior.
- Show complete safe breadcrumbs.
- Select the newest answer automatically; allow historical answer/source selection without modifying its stored payload.
- At narrow width, let the support area flow beneath the main Q&A area.

### Case Management & Ingestion

- Place the existing workflow inside the shared branded shell.
- Change headings, spacing, grouping, and explanatory presentation only.
- Preserve every operational action, validation, callback, state transition, recovery rule, and publication gate.
- Do not initiate ingestion during manual visual validation.

## Expected file scope

Expected new production-facing files:

- `.streamlit/config.toml`
- `assets/brand/bertelsmann-investments-logo.svg` or an approved equivalent
- `src/ui/theme.py`
- `src/ui/navigation.py`
- `src/ui/case_catalog.py`

Expected modified files:

- `app/main.py`
- `src/ui/case_selection.py`
- `src/ui/sidebar.py`
- `src/ui/chat.py`
- `src/ui/source_panel.py`
- `src/ui/new_case_setup.py`
- `tests/test_case_selection.py`
- `tests/test_chat_ui.py`
- `tests/test_new_case_setup_ui.py`

Expected new tests:

- `tests/test_ui_navigation.py`
- `tests/test_case_catalog.py`

Do not expand beyond this list silently. A necessary additional UI/test file may be proposed with a concise reason. Any protected-module change requires stopping for approval.

## Execution sequence

1. Add UI navigation state and shared theme with focused tests.
2. Implement the landing cards and management callout with tests.
3. Implement workspace navigation and inert placeholder modes with tests.
4. Refactor answer presentation and contextual support with tests.
5. Apply the shared shell to Case Management & Ingestion without changing behavior.
6. Run focused tests after each stage.
7. Run the full offline suite.
8. Inspect the complete diff, untracked files, whitespace, and protected-file scope.
9. Perform local manual Streamlit review without submitting live Q&A or ingestion operations.
10. Stop and report. Do not commit or update maintained milestone documentation automatically.

## Implementation constraints

- Prefer native Streamlit primitives and normal reruns.
- Use shared style tokens and localized CSS.
- Avoid selectors that depend on unstable generated DOM indices.
- Do not hide Streamlit controls globally.
- Do not change backend workflow constants merely to populate UI navigation.
- Use sanitized UI metadata and safe fallbacks; never commit private paths or live identifiers.
- Use stable unique Streamlit widget keys.
- Keep the entry point as orchestration, not a large collection of embedded CSS and rendering details.
- Preserve legacy history fallback behavior.
- Do not reduce currently available evidence merely because its placement changes.
- Do not claim a live Q&A/ingestion result from mocked or offline tests.

## Required validation

Run focused UI tests:

```powershell
& .\.venv\Scripts\python.exe -m pytest tests/test_ui_navigation.py tests/test_case_catalog.py tests/test_case_selection.py tests/test_chat_ui.py tests/test_new_case_setup_ui.py
```

Then run the complete offline suite following `docs/development.md`, with fake credentials and network access blocked.

Also run:

```powershell
git diff --check
git status --short
```

Review all untracked files directly because ordinary `git diff` does not include them. Confirm that no protected module changed.

Manual review must cover:

- landing at wide and narrow widths;
- Project Logo metadata;
- incomplete-case behavior;
- navigation among all work modes;
- correct source-boundary labels;
- Q&A source counts and long breadcrumbs;
- historical answer/source selection;
- Evidence and Verified quotations placement;
- narrow-screen support-panel stacking; and
- Case Management visual integration without starting upload/recovery actions.

## Stop conditions

Stop and ask for direction if:

- a requested visual behavior requires a retrieval, schema, ingestion, manifest, registry, or release-contract change;
- the current code materially differs from the inspected plan;
- an approved brand asset cannot be obtained safely;
- Streamlit cannot provide an accessible equivalent for a proposed interaction;
- private case data would need to be committed;
- existing tests reveal a protected behavior conflict; or
- live OpenAI access appears necessary.

## Completion report

Report:

1. Files added and modified.
2. User-visible behavior completed.
3. Explicit confirmation that protected architecture did not change.
4. Focused and full offline test results with exact counts.
5. Manual views inspected.
6. Any Streamlit-specific deviations from the mockup.
7. Remaining issues or decisions.
8. Git status, including preserved unrelated files and confirmation that nothing was staged, committed, pushed, or merged.
