# VDR Assistant Front-End Redesign Design Brief

**Status:** Approved design direction; implementation not yet authorized

**Date:** 29 September 2026

**Scope:** Streamlit presentation and navigation only

## Purpose

Modernize the VDR Assistant into a clean, credible AI workbench while preserving the accepted Q&A, evidence, ingestion, case, and snapshot architecture.

The interface must make three things immediately clear:

1. Which VDR the user is working in.
2. Which work mode is active.
3. Which information sources that work mode may use.

The target is a polished Streamlit product, not an attempt to disguise Streamlit as a custom single-page application.

## Design reference

The interactive [VDR UX directions mockup](assets/vdr-ux-directions.html) is the visual orientation artifact. Use the **AI Workbench** family as the accepted direction. The Corporate Canvas and Research Cockpit families remain comparison material, not implementation targets.

The mockup communicates hierarchy, layout, and interaction intent. It is not pixel-perfect production specification. Native Streamlit behavior, accessibility, maintainability, and the accepted application contracts take precedence when the mockup and implementation constraints differ.

## Included scope

- A new landing experience with VDR case cards.
- A shared branded application shell.
- Stable VDR workspace navigation.
- A redesigned Q&A workspace.
- A contextual Evidence and Verified quotations panel.
- Visible placeholder pages for Analyst, Researcher, and Summarize.
- Visual integration of Case Management & Ingestion.
- Responsive and accessibility treatment.
- UI-specific tests and regression validation.

## Excluded scope

- Retrieval, prompts, answer generation, support selection, verification, or answer-release changes.
- Ingestion, upload, recovery, publication, manifest, or registry contract changes.
- Authentication, authorization, or role-aware navigation.
- Functional Analyst, Researcher, or Summarize implementations.
- Live OpenAI operations during offline implementation or validation.
- Migration away from Streamlit.

## Product structure

```text
VDR landing page
|-- Open a VDR -> VDR workspace
`-- Case Management & Ingestion

VDR workspace
|-- Q&A
|-- Analyst
|-- Researcher
`-- Summarize
```

This remains one coherent Streamlit application. Application and work-mode navigation use Streamlit session state so the selected case, current work mode, Q&A history, and contextual support remain synchronized.

## Landing page

Every user initially lands on the VDR selection page.

### Header

- Approved Bertelsmann Investments logo and restrained brand treatment.
- Product name: **VDR Assistant**.
- A short instruction to select a VDR.
- No Case Management button in the landing-page header.

### Case cards

Each available VDR is represented by a compact card containing:

- company or case display name;
- short company description;
- vertical/category badge;
- transaction label;
- publication or snapshot status;
- last-updated date; and
- primary action: **Open VDR Workspace**.

Work modes are not listed on landing-page cards.

Initial presentation metadata:

| Field | Value |
| --- | --- |
| Display name | Project Logo |
| Description | Regulatory Information Management Software for LifeScience |
| Vertical/category | PharmaTech |
| Color family | Life Science Software |
| Transaction label | Active Transaction |
| Status | Derived from the existing manifest/readiness state |
| Last updated | Derived from the existing manifest |

`PharmaTech` remains the visible category. It inherits the broader Life Science Software color family.

### Case Management & Ingestion

A distinct full-width section appears below the cards:

- database icon;
- a short explanation of preparing, validating, and publishing VDR cases; and
- action: **Open Case Management**.

This is the only Case Management entry on the landing page.

## VDR workspace shell

The workspace uses three conceptual regions:

```text
+-----------------+----------------------------+----------------------+
| Stable product  | Main work area             | Contextual support   |
| navigation      |                            |                      |
|                 | Work-mode content          | Evidence             |
| Active VDR      |                            | Verified quotations  |
| Work modes      |                            |                      |
+-----------------+----------------------------+----------------------+
```

### Stable navigation

The left navigation contains:

- brand/product identity;
- **All VDRs** return action;
- active VDR: **Project Logo**; and
- work modes: Q&A, Analyst, Researcher, and Summarize.

No work-mode label contains `Coming soon`.

The active workspace also retains a visible **Case Management & Ingestion** utility action. This provides an operator route without duplicating that action twice on the landing page.

### Navigation behavior

- Opening a case activates it and opens Q&A by default.
- Changing work modes does not change the active case or delete Q&A history.
- Returning from Case Management retains the active case when safe.
- Switching VDRs uses the existing case-isolation behavior and never carries chat history, answers, or evidence between cases.
- Closing a case clears its case-specific state and returns to the landing page.

## Work-mode boundaries

Each work mode displays a prominent source-boundary notice.

| Work mode | Boundary shown to user | Initial state |
| --- | --- | --- |
| Q&A | VDR only | Functional |
| Analyst | VDR + calculation and analysis | Placeholder |
| Researcher | VDR + external research | Placeholder |
| Summarize | VDR only | Placeholder |

Placeholder pages may explain that the capability is coming soon and describe its intended use. Their navigation labels remain clean. Placeholder modes must not invoke a Q&A chain or map prematurely to unsupported backend behavior.

## Q&A workspace

The center area contains:

- work-mode title;
- **VDR only** source-boundary notice;
- conversation history;
- generated answers and existing trust/release disclosures;
- a cited-source summary directly beneath each released answer; and
- the question input.

The redesign changes presentation only. It must not change how answers are generated, verified, or released.

### Cited-source summary

Directly beneath each answer:

- show a compact count such as **3 cited sources**;
- show the first three cited sources by default;
- place any remainder in an expander; and
- show the complete safe VDR breadcrumb for each source.

Example:

```text
Project Logo
> 02 Finances
> Monthly Reporting
> FY2025
> Management Accounts.xlsx
> Revenue Summary
```

The breadcrumb must preserve the case/VDR name, every available folder and subfolder, the final document name, and worksheet or derived-artifact detail when applicable. Long paths may wrap, but the document identity must not be hidden for visual compactness.

This summary answers: **Which documents support this answer?**

## Contextual support panel

The right-hand support area contains only:

1. **Evidence**
2. **Verified quotations**

It does not contain a redundant third Sources view.

Evidence entries display their Best or Additional support role where available, source/document name, relevant excerpt, and complete or immediately accessible source breadcrumb. Verified quotation entries display the verified text and associated source breadcrumb.

This panel answers: **What exactly in those documents supports the answer?**

The newest answer becomes the selected contextual answer automatically. A user can select a historical answer or cited source to reload its support in the right panel. This is presentation state only and must not alter persisted answer content.

## Responsive behavior

- Wide screens show navigation, answer area, and contextual support together.
- Medium screens use narrower navigation and support columns.
- On small screens, contextual support moves below the main answer area.
- Critical source paths remain readable.
- Essential content and actions do not depend on hover.
- The implementation does not attempt a freely resizable or permanently fixed SPA drawer.

## Visual direction

The accepted family is **AI Workbench**:

- modern but sober;
- minimal and operational rather than decorative;
- corporate credibility without an overly premium appearance;
- strong whitespace and information hierarchy;
- restrained borders, shadows, and rounded corners;
- Bertelsmann Investments branding used as an accent; and
- consistent, accessible category and status colors.

The approved logo is stored as a local asset. The application must not hotlink the live website at runtime. Exact colors, spacing, typography, radii, and status treatments are centralized rather than scattered across UI modules.

## Streamlit feasibility

The design is feasible in the current Streamlit application with practical adaptations:

- retain the existing entry point;
- use `st.session_state` for product view, work mode, selected contextual answer, and selected source;
- use native Streamlit containers, columns, buttons, expanders, status elements, and sidebar behavior;
- use localized CSS for visual refinement only;
- avoid brittle selectors tied to generated Streamlit DOM details;
- accept normal Streamlit reruns for navigation; and
- reuse existing case activation, Q&A, and ingestion functions.

The right support area is a responsive Streamlit column, not a freely resizable client-side drawer.

## Case-card metadata boundary

The case registry and manifest schemas are not expanded solely for this redesign.

A presentation-only UI metadata layer combines:

- existing manifest values for case name, snapshot state, and updated date;
- UI metadata for description, vertical, transaction label, and color family; and
- safe fallbacks for cases without configured presentation metadata.

This layer must not introduce private VDR paths, raw VDR information, live resource identifiers, or credentials into committed source files.

## Protected architecture

The implementation must not change:

- Q&A chains or prompts;
- retrieval or citation resolution;
- support selection, evidence verification, or release rules;
- ingestion, recovery, publication, manifest, or registry behavior;
- answer/evidence schemas; or
- OpenAI integration behavior.

## Acceptance criteria

The redesign is accepted when:

- every user initially sees the VDR landing page;
- Project Logo appears with the agreed presentation metadata;
- the landing page contains only one Case Management route;
- opening a card enters the correct VDR workspace;
- all four work modes are visible;
- placeholder modes cannot invoke unsupported backend behavior;
- each mode clearly communicates its source boundary;
- Q&A uses the accepted backend unchanged;
- released answers show cited sources immediately below the answer;
- the first three sources are visible and the remainder expandable;
- complete safe VDR breadcrumbs are available for sources, evidence, and quotations;
- the right panel contains Evidence and Verified quotations without a duplicate Sources section;
- users can select support for a historical answer without changing answer data;
- case switching cannot leak history or evidence between cases;
- Case Management & Ingestion retains its existing functional behavior;
- relevant tests and the full offline suite pass; and
- manual review confirms acceptable wide- and narrow-screen behavior.
