# Project status

Reviewed: 1 October 2026.

This document owns mutable project state and dated acceptance results. Read the [development guide](development.md), [architecture](architecture/qa-architecture.md), and [history](project-history.md) for procedures, behavior, and rationale.

## Accepted baseline

| Item | Accepted state |
| --- | --- |
| Development/default baseline | `Accepted-Development-Baseline` |
| Codex Skills Workflow | Complete; all six repo-local skills accepted, including milestone-handover CREATE MODE |
| Frontend redesign implementation commit | `c973377fe0cbcfbd257c3a1a7bbaea3a76ef1b88` |
| Streamlit frontend redesign | Accepted 29 September 2026 |
| Frontend cleanup | Accepted 1 October 2026 |
| Excel Searchable Knowledge | Accepted |
| Resilient Ingestion & Recovery | Accepted |
| Current full offline regression | **1,009 network-blocked tests passed** for the frontend cleanup milestone |
| Frontend manual acceptance | Frontend redesign accepted 29 September; cleanup manual testing completed and accepted 1 October 2026 |
| Live frontend Q&A rerun | No agent-run live OpenAI operations for the cleanup; project owner completed manual VDR testing |
| Historical Excel/ingestion offline acceptance | **986 tests passed**, after the attachment-timeout correction |
| Full live ingestion acceptance | **86/86 required searchable targets** |
| Live Excel Q&A acceptance | Workbook/worksheet retrieval and citations accepted |
| Next product milestone | **Shared Team Access** — architecture/design TBD |
| Following milestone | **SharePoint integration** — architecture/design TBD |

The frontend redesign implementation commit identifies the original reviewed redesign. The subsequent accepted frontend cleanup is recorded below and in the commit titled `Fix conversation layout and cited-source visibility`. Later documentation or repository-management commits may advance repository HEAD without changing these implementation references.

The acceptance results are recorded in the accepted v11 milestone handover, dated 10 September 2026, sections 16 and 31–37; the branch and commit reflect subsequently verified Git state. The documentation review did not rerun the offline suite, live ingestion, or live Excel Q&A acceptance. These records are not a continuously monitored remote count or a claim that every workbook feature has been live-tested. Handover identifiers and archival status are listed in the [source index](archive/handovers/README.md).

The resilient-ingestion implementation report records an earlier 981-test state. After the attachment-timeout correction and its additional validation, the authoritative final offline suite recorded in v11 was 986 passing tests. Earlier Excel and handover totals describe earlier revisions.

## Frontend cleanup — accepted, 1 October 2026

Manual VDR testing identified an input-position issue and a discrepancy between cited-source counts and contextual-panel entries. The cleanup keeps submitted questions and new answers in one conversation container above the input. The contextual panel now lists every cited source from the answer summary, including sources reached through Show more; sources without selected verified excerpts show an explicit unavailable-excerpts message. The answer-wide Best-support release rule and retrieved/verified payloads are unchanged.

Q&A, Analyst, Researcher, and Summarize now display one shared case conversation and the selected answer's support. Only Q&A accepts questions. Other modes retain Coming soon notices with a disabled input; no external-research or analytical backend was added. Reset conversation is available in every mode. History remains session-local and is cleared when the active case is closed or changed.

Validation passed: **142 network-blocked UI tests**, followed by the full suite of **1,009 network-blocked tests**. New regressions reproduced the input-order and missing-panel-source issues before implementation, then passed after the fixes. The checks include repeated questions and reruns, shared visible history across every work mode, reset behavior, historical sixth-source selection, and citation-only replay. Python syntax checks, 44 relative repository links, and diff/whitespace checks passed during validation. The application and test files were confirmed unchanged from the fully tested revision before committing.

The project owner confirmed that manual testing was complete and accepted on 1 October 2026, and authorized committing and pushing the cleanup to `Accepted-Development-Baseline`. No agent-run live OpenAI operations were performed. The owner's acceptance does not provide a separate itemized live-run transcript or establish additional retrieval/ingestion acceptance beyond this UI cleanup.

## Frontend redesign — accepted, 29 September 2026

The Streamlit interface now opens on a branded card-based landing page. Prepared cases combine their technical registry/manifest state with presentation-only metadata, including the approved **Project Logo** display name, company description, category, transaction label, and color family. Each card shows publication status, last-updated information, and an **Open VDR Workspace** action.

The workspace has stable Q&A, Analyst, Researcher, and Summarize navigation. Q&A is the implemented VDR-only workflow. Analyst, Researcher, and Summarize are safe placeholder pages with explicit boundaries—respectively VDR plus calculation/analysis, VDR plus external research, and VDR-only summarization—and do not call unimplemented backends. **Case Management & Ingestion** is visually integrated without changing the existing preparation or ingestion architecture.

Released answers show a compact cited-source summary directly beneath the answer, with the first three sources visible and the remainder expandable. Source labels include the active VDR display name and full safe folder breadcrumbs. A contextual panel presents **Evidence** and **Verified quotations** for the selected answer. On narrower viewports the contextual panel stacks below the conversation rather than remaining side by side.

The project owner accepted implementation commit `c973377fe0cbcfbd257c3a1a7bbaea3a76ef1b88` after manual UI review. Validation comprised 136 focused UI tests and the full suite of 1,003 network-blocked offline tests. No live OpenAI Q&A was rerun because this milestone changed presentation and navigation only; the accepted Q&A, evidence-release, ingestion, manifest, and publication contracts were preserved.

## Codex Skills Workflow — complete, 11 September 2026

The Codex Skills Workflow milestone is complete. Commit `d0c6d855f74d4faa4aeb563a3ca149aa98f0c47b` (`Add Codex skills workflow and development tooling`) established the skill implementation. Commit `c6425714b139860fcef23c5cc1146aa1bde10255` completed the skills documentation/handover reconciliation and was promoted to `Accepted-Development-Baseline`. The project owner confirmed final milestone completion on 11 September 2026.

Six skills are installed under `.agents/skills/`. This directory contains development/Codex tooling only and is not part of the VDR application runtime. The [development guide](development.md#repo-local-codex-skills) owns the inventory and workflow procedures.

| Skill | Accepted result |
| --- | --- |
| `grill-me` | Accepted |
| `grilling` | Accepted |
| `handoff` | Accepted |
| `improve-codebase-architecture` | Accepted |
| `update-project-documentation` | DRAFT and APPLY workflows accepted |
| `development-milestone-handoff` | Static validation, DRAFT workflow, and CREATE MODE accepted |

Earlier validation records establish skill discovery, the `grill-me` dependency-loading path, successful `handoff` invocation, read-only architecture-skill validation, and documentation-skill validation. These checks were not rerun during this final documentation reconciliation.

CREATE MODE passed by creating the approved [Version 13 milestone handover](archive/handovers/VDR_Assistant_MVP_2_Project_Handover_v13_Skills_Workflow.md). The creation report confirmed that readback matched the approved draft exactly, all 14 relative links resolved, whitespace validation found no errors, privacy/publication review found no sensitive content requiring removal, and only the approved handover file was created. No staging, commit, push, merge, branch switch, or archive-index update occurred during creation.

The final v13 preserves its approved inspection snapshot, including statements reserving CREATE MODE validation for subsequent creation. The successful creation report and this status update record that subsequent result; the historical handover is not rewritten.

The final Version 13 handover and its archive-index entry are tracked in the accepted history as of commit `c6425714b139860fcef23c5cc1146aa1bde10255`. The handover preserves its dated inspection snapshot; later tracking and promotion do not rewrite that historical account.

During the skills milestone and its final documentation reconciliation, product runtime architecture, behavior, configuration, and dated product acceptance results remained unchanged. No application regression suite, manual Streamlit acceptance, or live OpenAI acceptance was rerun for that reconciliation. Shared Team Access remains the next product milestone, followed by SharePoint integration; architecture/design remains TBD for both.

## Accepted behavior

- Local Streamlit Q&A uses the selected case's OpenAI File Search store.
- Primary answer → combined support selection → optional Structured evidence. At least one verified Best excerpt releases the answer; quotations are optional. The gate is answer-wide.
- Direct supported documents and generated worksheet artifacts share manifest-driven ingestion. Raw `.xlsx` files are never direct upload targets.
- Eligible no-ID targets can retry in later operator-started passes. Known-ID targets use exact-ID recovery and never repeat File creation.
- Publication requires all required searchable targets to complete. Published cases are sealed snapshots.

Details belong in [Q&A architecture](architecture/qa-architecture.md), [ingestion architecture](architecture/ingestion-architecture.md), and the [case/snapshot model](architecture/case-and-snapshot-model.md).

## Known limitations

- No implemented authentication, case authorization, shared deployment, or SharePoint connector. The future architecture remains open, as described below.
- One writer per case is an operational rule only. There is no ingestion lock, transactional shared persistence, background job queue, or parallel ingestion. Registry updates can also race, including between different cases.
- Uncertain File creation can leave unattached orphan Files. Automatic discovery, adoption, and cleanup of these orphans are not implemented.
- No partial publication, registered-case synchronization, or Manifest v1 migration. Missing/unsupported schema versions require case recreation under v2.
- Ordinary Q&A does not reopen raw source documents, but case loading still requires the configured local directory and sibling sealed manifest.
- Excel support is bounded searchable knowledge: visible worksheet content, stored formula results and formula text, without recalculation or comprehensive workbook analysis. Hidden content is omitted from searchable output; coverage/exclusions must be reviewed. Legacy `.xls`, chart/image interpretation, macros, and advanced calculations are outside this milestone.
- Direct-document preflight does not provide the full captured-source/content-hash guarantees used for Excel artifacts.
- Analyst, Researcher, and Summarize are visible placeholders, not implemented product workflows.
- Case Management & Ingestion is intended for authorized operators, but the local MVP does not enforce roles and currently exposes the route to all users.
- Case-card presentation metadata is code-defined; cases without catalog entries use safe fallback labels.
- No live OpenAI Q&A was rerun for the frontend redesign; its acceptance covers offline regression and manual UI behavior, not a new live retrieval result.
- Model configuration is runtime-dependent. Historical manual acceptance used a particular configuration; this does not establish today's local setting or universal model compatibility. Dependencies are mostly unpinned; see [development](development.md).

## Upcoming milestones: design TBD

Shared Team Access is next, followed by SharePoint integration. Neither milestone has an accepted technical architecture or implementation design. Ingestion and case-management capabilities must be restricted to a small number of selected authorized operators rather than exposed to the full team. This is an accepted product requirement, not a choice of implementation.

Open design dimensions include authentication and identity provider, authorization model, operator versus normal-user UI separation, deployment/hosting model and topology, shared metadata persistence and database/storage technology, case ownership/write coordination/locking, and whether background jobs or workers are needed. SharePoint's API/connector approach, source acquisition/synchronization strategy, and whether its role is limited to ingestion or extends elsewhere in the future architecture also remain open.

Both milestones require current-system inspection, requirements and options analysis, and an explicit design decision before implementation. Current local MVP constraints and single-machine/local-JSON details do not select the future architecture.

## Explicitly deferred Q&A issues

The accepted v11 milestone handover explicitly carries forward these two deferred Q&A issues. Excel and resilient ingestion did not resolve them:

1. **Evidence formatting / whitespace preservation:** `_source_derived_match()` can flatten financial/table-like formatting or whitespace.
2. **Claim-level grounding:** the current answer-wide Best-excerpt release gate does not mechanically verify every factual claim, sentence, bullet, or main-answer table cell.

## Other known Q&A limitations / future design candidates

These implementation observations are not accepted roadmap commitments. Addressing them requires separate prioritization and design:

1. Previously verified passages are stored for replay but are not reused as structured evidence for follow-ups; follow-ups perform fresh retrieval with conversational context.
2. A supported/unsupported partial-answer contract and source-derived calculation validation need separate designs compatible with the current retrieval path.
3. Structured-only sources can lack a Best/Additional-associated original-passage navigation entry.
4. Older raw-only history payloads may have different central evidence visibility under current UI filtering.

## Deferred ingestion / usability idea

A bounded read-only end-of-pass recovery sweep remains a separate deferred ingestion/usability idea. It is not implemented.

## Documentation status and unresolved evidence

The maintained foundation is in place. The [README](../README.md) has been modernized as the public-facing overview. Detailed current behavior remains governed by code/tests, maintained architecture, decision records, and development guidance. The [exports](../exports/) remain supporting historical records. Historical handover originals listed in the source index still await separate sanitization and archival review. The final v13 handover and archive index are tracked, and the [team-member fallback setup](team-member-fallback-setup.md) documents the tested local-laptop route for an existing published case without claiming shared hosting, authentication, or role-aware access.

Current implementation facts are grounded in source and tests. Full acceptance is recorded in the accepted v11 milestone handover; the repository does not include a separate live-run transcript. The handover sequence also lacks a complete live acceptance ledger for every intermediate commit.

Do not resolve these gaps by inferring successful live runs from passing mocks. Update this document when acceptance, limitations, or the next milestone change.
