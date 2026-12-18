"""Resolve OpenAI file citations to safe VDR display breadcrumbs."""

from pathlib import PurePosixPath, PureWindowsPath

from src.ingestion.manifest import VDRManifest
from src.schemas.citation import Citation
from src.schemas.evidence import (
    RetrievedSearchResult,
    SourceReference,
    ExcelSourceProvenance,
)

UNKNOWN_SOURCE = "Unknown source"


def format_vdr_breadcrumb(relative_path: str | None) -> str | None: #Function takes relative path string of a file in VDR and formats into the breadcrumb format "VDR → folder → subfolder → filename" -> returns formatted breadcrumb string or None
    """Format a safe relative VDR path without accessing the filesystem."""

    if not isinstance(relative_path, str): #If condition checks if relative_path is not a string -> if true return None 
        return None

    candidate = relative_path.strip() #If condition checks if potential candidate string is empty or contains only whitespace after stripping -> if true return none
    if not candidate:
        return None

#This section now uses PureWindowsPath and PurePosixPath to check if the candidate path is absolute or contains invalid components (like "." or "..") -> If any of these conditions are met return none, otherwise format path into breadcrumb format
    windows_path = PureWindowsPath(candidate) 
    normalized = candidate.replace("\\", "/")
    posix_path = PurePosixPath(normalized)

    if windows_path.drive or windows_path.root or posix_path.is_absolute():
        return None

    parts = normalized.split("/") #Split normalized path into parts using "/" -> if any part is empty return none -> otherwise join with " → " and prepend "VDR → " to create breadcrumb format
    if any(not part.strip() or part.strip() in {".", ".."} for part in parts):
        return None

    return "VDR → " + " → ".join(parts) #Return breadcrumb source path for user in app -> later used for displaying source of retrieved passages and citations in Q&A workflow


def _usable_text(value: object) -> str | None:
    if not isinstance(value, str):
        return None
    normalized = value.strip()
    return normalized or None


def resolve_citations(
    citations: list[Citation], manifest: VDRManifest | None
) -> list[SourceReference]:
    """Resolve exact IDs through an ambiguity-aware direct/worksheet multimap."""
    by_id = {}
    if manifest is not None:
        for record in manifest.files:
            if record.openai_file_id:
                by_id.setdefault(record.openai_file_id.strip(), []).append(
                    (record, None)
                )
            for artifact in record.derived_artifacts:
                if artifact.openai_file_id:
                    by_id.setdefault(artifact.openai_file_id.strip(), []).append(
                        (record, artifact)
                    )
    resolved = []
    for citation in citations:
        file_id = _usable_text(citation.file_id)
        source = SourceReference(file_id=file_id, display_name=UNKNOWN_SOURCE)
        matches = by_id.get(file_id, [])
        if len(matches) == 1:
            record, artifact = matches[0]
            breadcrumb = format_vdr_breadcrumb(record.relative_path)
            if breadcrumb is not None:
                source.display_name = breadcrumb
                if artifact is not None:
                    source.display_name += " \u2192 " + artifact.worksheet_name
                    source.excel_provenance = ExcelSourceProvenance(
                        original_relative_path=record.relative_path,
                        worksheet_name=artifact.worksheet_name,
                    )
        resolved.append(source)
    return resolved

#Function takes list of Citation objects, list of resolved SourceReference objects, and list of RetrievedSearchResult objects -> associates retrieved passages with cited sources by file ID only -> returns list of SourceReference objects with evidence populated for each source
def build_source_references(
    citations: list[Citation], #List of citation objects extracted from openAI response object -> 
    resolved_sources: list[SourceReference], #List of resolved source reference objects corresponding to the citations -> resolved using VDR manifest to map file IDs to display names and information
    search_results: list[RetrievedSearchResult], #List of retrieved search result objects from OpenAI file search tool call 
) -> list[SourceReference]: #List of SourceReference objects with evidence populated for each source -> later used for displaying retrieved passages and citations to user in app
    """Associate retrieved passages with cited sources by file ID only."""

    if len(citations) != len(resolved_sources): #If condition checks if the number of citations and resolved sources are not equal -> if true raise ValueError -> indicates mismatch between citations and resolved sources!
        raise ValueError(
            "citations and resolved_sources must contain the same number of items"
        )

    candidates_by_file_id: dict[  
        str,
        list[tuple[int, RetrievedSearchResult, str, str]],
    ] = {}

    for original_index, result in enumerate(search_results): #For loop iterates through each search result in search_result list -> extracts file ID, raw text, and deduplication key for each result -> groups candidates by file ID in a dictionary for later processing
        file_id = _usable_text(result.file_id)
        raw_text = result.text
        deduplication_key = _usable_text(raw_text)
        if file_id is None or deduplication_key is None: #If conditions checks if file ID or deduplication key is none -> if true executue continue statement to skip to next iteration of loop -> only process results with valid file ID and deduplication key
            continue

        candidates_by_file_id.setdefault(file_id, []).append(
            (original_index, result, raw_text, deduplication_key)
        )

    evidence_by_file_id: dict[str, list[str]] = {} #Initialize empty dictionary to hold evidence for each file ID -> later used to associate retrieved passages with cited sources by file ID only

    for file_id, candidates in candidates_by_file_id.items(): #For loop iterates through each file ID and its corresponding candidates -> ranks candidates by score and original index 
        ranked_candidates = sorted( #Sort candidates -> first by score (descending), then by original index (ascending) -> ensures that higher scored candidates are prioritized and ties are broken by original order in search results
            candidates,
            key=lambda item: (
                item[1].score is None,
                -item[1].score if item[1].score is not None else 0.0,
                item[0],
            ),
        )

        seen: set[str] = set()
        evidence = []
        for _, _, raw_text, deduplication_key in ranked_candidates:
            if deduplication_key in seen:
                continue

            seen.add(deduplication_key)
            evidence.append(raw_text)

        evidence_by_file_id[file_id] = evidence

    sources = [] #Initialize empty list to hold source references with evidence for each source -> later used for displaying retrieved passages and citations to user in app
    for citation, source in zip(citations, resolved_sources):
        file_id = _usable_text(citation.file_id)
        if source.file_id != file_id:
            raise ValueError("Resolved source identity does not match citation.")
        source.evidence = (
            list(evidence_by_file_id.get(file_id, [])) if file_id is not None else []
        )
        sources.append(source)
    return sources
