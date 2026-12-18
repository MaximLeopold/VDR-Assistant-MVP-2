# VDR Assistant: Shared Team Access

## Executive summary and conversation context

**Date:** 2 October 2026

**Purpose:** A portable context document for the next project conversation, once Azure App Service is available.

**Status:** The user agreed to the first-release workflow below. Detailed cloud configuration, technical design and implementation remain pending. This document does not replace maintained project documentation or constitute deployment acceptance.

The immediate goal is to let team members open a hosted URL, sign in, select an authorized prepared VDR case and use the existing Q&A workspace. Ordinary users should need neither a local VDR folder nor a local `VDR Assistant` folder, manifest, Python installation or application configuration.

The agreed approach separates **shared hosting and central case access** from **SharePoint ingestion**. Operators initially continue using the existing local preparation and ingestion workflow. Approved sealed cases are copied to central persistent storage, and the Azure-hosted application is configured to access those published copies. SharePoint ingestion is deferred.

**The manifest remains necessary for the application, but the server loads it on users' behalf.** Removing it from users' laptops does not mean deleting it or replacing its provenance role.

## 1. Agreed first-release scope

- Host the existing Python/Streamlit application through Azure App Service.
- Provide authenticated browser access to prepared cases for approved team members.
- Keep published case folders and the hosted case registry in approved persistent storage accessible to the application.
- Preserve the existing local operator workflow for preparation, ingestion, recovery, readiness review and sealing.
- Prevent ordinary users from invoking case-management and ingestion actions in the hosted application. The first viewer deployment can exclude these capabilities; any enabled operator actions require enforced authorization.
- Reuse existing indexed VDR content where the hosted application has authorized access to the same OpenAI resources.
- Preserve the working Q&A, citation and evidence-verification behavior.

SharePoint ingestion, continuous synchronization, hosted ingestion jobs, a provider migration to Azure OpenAI, new analysis backends and persistent/shared conversations are outside this first release. The current functional work mode is Q&A; Analyst, Researcher and Summarize are placeholders.

The user prioritizes quick, easy team access and avoiding unnecessary changes to the tested MVP. The agreed rollout approach does not yet select a particular storage service, identity integration or deployment topology.

## 2. Why users currently encounter local-folder requirements

Today, someone running Python locally also needs the application's supporting case data accessible locally. The case registry points to a `vdr_folder`; the loader checks that directory and derives the sibling `VDR Assistant/manifest.json` location.

| Component | Current purpose | Requirement for an ordinary hosted user |
| --- | --- | --- |
| Raw `VDR` folder | Source documents used for scanning, Excel preprocessing and ingestion; its existence is also checked during current case loading | No local copy required |
| `VDR Assistant` folder | Sealed manifest, backup and generated worksheet search artifacts | No local copy required; the server accesses the central published package |
| Manifest | Identifies the case and vector store, and maps indexed files to source documents and worksheets | Required by the application, centrally |
| Case registry | Locates prepared cases | Configured for the hosted application, centrally |
| Indexed content | Supplies remotely retrieved passages for Q&A | Accessed by the application through its server configuration |

Normal Q&A uses remote indexed content and manifest mappings. It does not reopen original documents or worksheet artifacts for every answer.

**A separate manifest-loading redesign is not required merely to remove laptop folders from users.** Initially, the hosted application can retain its path-based loading behavior, using server-accessible paths. Removing the application's own raw-directory dependency is a possible later improvement, rather than a prerequisite for browser-only access.

## 3. First-release workflow

### Operator workflow

1. Prepare and ingest a case using the existing local workflow.
2. Complete readiness review and publish/seal the snapshot under the existing rules.
3. Transfer the approved sealed case package to the chosen central storage. Initially preserve the sibling folder structure:

   ```text
   Central case storage/
     Example Case/
       VDR/
       VDR Assistant/
         manifest.json
         manifest.backup.json
         derived/
   ```

4. Configure the hosted registry to point to the central case location and verify that the case is openable.
5. Make it available to its approved audience.

The operator's preparation copy can remain local. Ordinary users access the centrally published copy. Central publication is a new transfer/configuration step to design and verify; it is not currently an automated cloud-publishing feature.

### Ordinary-user workflow

1. Open the hosted application URL.
2. Sign in using the approved company-login mechanism.
3. View and select an authorized prepared case.
4. Ask questions and inspect citations and evidence.

The server loads the case registry and manifest and communicates with the indexed-content service. Users do not enter source paths, install software, copy manifests or download the complete VDR.

Central case storage must be independent of users' laptops and survive application restarts and deployments. Real case data remains outside the application repository and source-control/deployment bundle.

## 4. Work before and after Azure becomes available

At the time of this conversation, the user expected Azure App Service configuration to become available the following week. This is user-reported timing and must be reconfirmed in the next conversation.

| Before Azure is available | Once Azure configuration is available |
| --- | --- |
| Confirm the first-release scope and approved case audiences | Inspect the actual hosting runtime, storage, identity and network configuration |
| Review deployment readiness and identify configuration needs | Select and record the minimum implementation design |
| Clarify who publishes cases and how access is granted | Deploy a separate pilot application |
| Obtain IT's requirements for persistent storage and company login | Transfer one approved sealed case and configure its central location |
| Prepare representative acceptance checks | Enforce permissions and test browser access, Q&A and restart behavior |

The recommendation is to prepare requirements and perform read-only readiness checks now. Defer storage-specific implementation, identity integration and startup configuration until the Azure details are known, to reduce rework and protect the working MVP.

## 5. Decisions still open

- **Hosting:** Python/runtime version, built-in runtime versus custom container, and deployment method.
- **Storage:** Approved persistent storage, how the application accesses it, capacity, backup and publication procedure. Azure Files is a candidate, not a selected design.
- **Identity:** Company-login integration and approved user/operator roles.
- **Case access:** Whether one approved pilot group may see all published cases or different cases require different audiences.
- **Operations:** Who transfers and registers cases, and how publication is coordinated. Atomic JSON replacement is not a multi-user lock; publication must have controlled write ownership.
- **Connectivity:** Authorized access from the hosted application to the existing OpenAI resources and any required corporate network configuration.

Company sign-in does not by itself establish case or operator authorization. Those boundaries must be enforced. No major refactor, database selection, new manifest schema or ingestion redesign has been agreed merely by accepting this rollout workflow.

## 6. Acceptance criteria and boundaries

The pilot is successful when an approved colleague can use it from a machine containing **neither the VDR nor the VDR Assistant folder**.

Verification should establish that:

- Company login and the intended case-access restrictions work.
- Authorized published cases load through the URL without laptop paths or local configuration.
- Representative Q&A answers, citations and worksheet provenance remain correct.
- Independent users' conversations and case selections remain isolated.
- Ordinary users cannot invoke ingestion or other protected mutations.
- Published cases remain available after a restart or redeployment.
- Missing or invalid case data produces a safe, understandable failure.

Chat history currently remains session-local; durable conversation history is not part of this release.

Retain the accepted contracts: read-only raw sources; generated artifacts outside the raw tree; OpenAI File Search as primary Q&A retrieval; at least one verified Best excerpt for answer release; worksheet artifacts instead of raw `.xlsx` uploads; persisted/verified File IDs before attachment; no repeat File creation for known-ID targets; and complete required-target readiness before sealed publication. Transfer published snapshots without rewriting their sealed metadata or remote IDs. Hosting alone is not a reason to re-ingest a case.

No Azure deployment, central case transfer, authentication implementation or live OpenAI operation was performed during this planning conversation. Earlier indicative planning placed a credible shared-access pilot at roughly **2–4 engineering weeks**, assuming available access and approvals; this is not a delivery commitment and must be reassessed against the actual environment.

## 7. Starting the next conversation

Upload this document as planning context and state that the Azure configuration is now available. The next discussion should begin by inspecting that configuration and the current repository, then proposing the smallest concrete implementation for the agreed workflow. Existing code/tests and maintained documentation remain authoritative for current behavior. The user's agreement here establishes the rollout direction, while the remaining technical choices require an explicit design decision before major implementation.

Suggested opening message:

> Azure App Service is now available. Use the attached Shared Team Access executive summary as context. Our first-release goal is browser access for approved users without local VDR or VDR Assistant folders. Keep preparation and ingestion local for operators and defer SharePoint ingestion. Inspect the Azure configuration and current codebase, then propose the minimum implementation and validation steps before making changes.

Repository references for the next review:

- [Project instructions](../AGENTS.md)
- [Current project status](../docs/project-status.md)
- [Development and validation guide](../docs/development.md)
- [Q&A architecture](../docs/architecture/qa-architecture.md)
- [Ingestion architecture](../docs/architecture/ingestion-architecture.md)
- [Case and snapshot model](../docs/architecture/case-and-snapshot-model.md)
- [Case registry and loading](../src/config/case_registry.py)
- [Manifest loading and persistence](../src/ingestion/manifest_persistence.py)

These links are relative to this document's repository location under `exports/`. If uploaded independently, use the corresponding paths in the project checkout. Recheck current implementation and project status rather than treating this dated planning document as proof of deployment or acceptance.
