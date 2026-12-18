"""Q&A workflow for the VDR Assistant.

This module orchestrates the full Q&A flow:

1. Build conversation context.
2. Load the Q&A prompt.
3. Search the active OpenAI vector store.
4. Extract answer text, citations, and retrieved passages.
5. Resolve and validate cited source files.
6. Treat the validated primary answer as provisional.
7. Select and locally verify quotations and supporting excerpts.
8. Release the answer when at least one verified Best excerpt exists.
9. Select and locally verify structured evidence presentations.
10. Return a VDRAnswer object.
"""

from pathlib import Path

from src.config.constants import FALLBACK_ANSWER
from src.context.conversation_context import build_conversation_context
from src.ingestion.manifest import VDRManifest
from src.retrieval.citation_extractor import extract_response_data
from src.retrieval.citation_resolver import (
    build_source_references,
    resolve_citations,
)
from src.retrieval.openai_file_search import search_vector_store
from src.retrieval.quote_selector import (
    build_recent_selector_context,
    build_quote_evidence_scope,
    select_quote_candidates,
)
from src.retrieval.search_result_extractor import extract_search_results
from src.presentation.evidence_selector import (
    build_evidence_presentation_scope,
    select_evidence_presentations,
)
from src.presentation.evidence_verifier import (
    attach_verified_presentations,
    verify_evidence_presentations,
)
from src.schemas.answer import VDRAnswer
from src.validation.answer_validator import validate_answer
from src.validation.evidence_selection_verifier import (
    verify_evidence_selection,
)
from src.validation.quote_verifier import verify_quote_candidates


PROMPT_PATH = Path(__file__).resolve().parents[1] / "prompts" / "qa.md"
BEST_SUPPORT_MISSING_ANSWER = (
    "I could not find a directly supporting source passage in the retrieved "
    "results, so I cannot provide a supported answer."
)
SUPPORT_PROCESSING_FAILED_ANSWER = (
    "I could not validate the supporting material because evidence processing "
    "failed. Please try again."
)
STRUCTURED_PROCESSING_FAILED_WARNING = (
    "Structured evidence could not be displayed. The answer and verified "
    "source excerpts remain available."
)


def _withheld_answer( #The function is used when the system cannot provide a valid answer due to processing failures or missing support
    message: str,
    *,
    processing_failed: bool = False,
) -> VDRAnswer:
    """Return a safe result containing none of the provisional answer state."""

    return VDRAnswer(
        answer=message,
        source_files=[],
        sources=[],
        quotes=[],
        verified_quotes=[],
        warnings=[],
        status="error" if processing_failed else "not_found",
        workflow="qa",
    )


def load_qa_prompt() -> str: #The function loads the Q&A workflow prompt from a markdown file located in the "prompts" directory - reads the content of the file and returns it as a string
    """Load the Q&A workflow prompt from disk."""
    return PROMPT_PATH.read_text(encoding="utf-8")


def build_qa_input( #Function combines the conversation context and the current user question into a single string input for the Q&A workflow
    question: str,
    conversation_context: str,
) -> str:
    """Combine conversation context and the current user question."""

    if conversation_context.strip():
        return f"""
Conversation history:
{conversation_context}

Current user question:
{question}
""".strip()

    return question


#Main Q&A workflow function and core user-facing functionality of the VDR! 
def run_qa_chain( #Function orchestrates the entire Q&A workflow! Takes the user's question, the active vector store ID, conversation messages, and an optional manifest as inputs -> returns a VDRAnswer object containing the final answer, source files, quotes, and any warnings or status information
    question: str,
    vector_store_id: str,
    messages: list[dict] | None = None, #List of previous conversation messages stored as list of dictionaries (each dictionary represents a message with role and content) 
    manifest: VDRManifest | None = None, #Manifest object with metadata about current case selected 
) -> VDRAnswer: #Expected output of function is a VDRAnswer object containing final answer, source files, quotes, and any warnings or satus info 
    """Run the Q&A workflow against the active VDR vector store."""

    if messages is None: #If loop for previous conversation messages is empty -> initialize as empty list to avoid errors in subsequent code that expects a list of messages 
        messages = []

    conversation_context = build_conversation_context(messages) #Here the function builds the conversation context by calling the build_conversation_context function with the list of previous messages -> context is used to provide relevant information to the Q&A workflow (ensures that system can generate answers that are informed by the ongoing conversation)

    qa_input = build_qa_input( 
        question=question,
        conversation_context=conversation_context,
    )

#Try block attempts to execute Q&A workflow -> if intended code execution fails invoke the except block to handle error
    try: #Try block attempts to execute the Q&A workflow steps 
        instructions = load_qa_prompt() #Load the Q&A workflow prompt/instructions to guide the LLM in generating answers 

        raw_response = search_vector_store( #Function searches active vector store using user question, vector store ID, and instructions -> returns raw response from OpenAI Responses API
            question=qa_input,
            vector_store_id=vector_store_id,
            instructions=instructions,
        )

        extracted = extract_response_data(raw_response) #Function extracts answer text, citations, and retrieved passages from the initial raw response -> returns structured data for further processing
        search_results = extract_search_results(raw_response) #Function extracts the search results from the raw response -> returns a list of retrieved passages and their associated metadata for further processing
        resolved_sources = resolve_citations( #Function resolves the citations extracted from the response -> returns a list of resolved source files with their metadata (e.g. display name, file ID, etc.) for further processing
            citations=extracted["citations"], #Function takes the extracted citations from the response and resolves them against the provided manifest (if available) to ensure that the citations correspond to actual source files in the VDR
            manifest=manifest, #Here the manifest is passed to the resolve_citations function to provide context about the current case and its associated files -> allows the function to accurately match citations to their corresponding source files in the VDR
        )
        source_files = [source.display_name for source in resolved_sources] #Here the function builds a list of display names for the resolved source files -> this list is used to provide a user-friendly representation of the sources cited in the answer

        validated_answer = validate_answer( #Function validates extracted answer text against resolved sources and search results -> returns a validated answer object that includes the final answer text, source files, quotes, and any warnings or status information
            answer=extracted["answer"],
            source_files=source_files,
            quotes=extracted["quotes"],
            workflow="qa",
        )

        if validated_answer.status != "success": #If loop checks if the validated answer status is not "success" -> if not successful return the validated answer object as is (with warnings or errors) without proceeding to further processing steps
            return validated_answer

        sources = build_source_references( #Functions builds structured source references from resolved sources, citations, and search results -> returns a list of source reference objects that include metadata about each source (e.g. display name, file ID, etc.) for further processing
            citations=extracted["citations"],
            resolved_sources=resolved_sources,
            search_results=search_results,
        )
        try: #Try block attempts to select and verify supporting quotes and evidence presentation -> if failure then invoke except block to handle error and return a withheld answer
            support_scope = build_quote_evidence_scope(sources)
            selector_context = build_recent_selector_context(
                messages,
                question,
            )
            selection = select_quote_candidates(
                question=question,
                provisional_answer=validated_answer.answer,
                recent_context=selector_context,
                passages=support_scope,
            )
            if selection is None:
                return _withheld_answer(
                    SUPPORT_PROCESSING_FAILED_ANSWER,
                    processing_failed=True,
                )

            verified_quotes = verify_quote_candidates(
                candidates=selection.candidates,
                quote_sources=sources,
            )
            evidence_verification = verify_evidence_selection(
                selection=selection,
                sources=sources,
            )
        except Exception: #The exception -> if error occurs return withheld answer indicating system could not validate supporting material 
            return _withheld_answer(
                SUPPORT_PROCESSING_FAILED_ANSWER, #Error message for the user
                processing_failed=True, #Condition indicating processing failed 
            )

        has_best_support = evidence_verification.best_support_count > 0 #Verfication check -> if there are no verified Best support excerpts in the evidence verification results -> return a withheld answer 
        if not has_best_support:
            return _withheld_answer(BEST_SUPPORT_MISSING_ANSWER)

        sources = evidence_verification.sources
        validated_answer = validated_answer.model_copy(
            update={
                "sources": sources,
                "verified_quotes": verified_quotes,
            }
        )

        # Structured output is optional; keep normal support intact on failure
        try:
            presentation_scope = build_evidence_presentation_scope(sources)
            if not presentation_scope:
                return validated_answer

            presentation_selection = select_evidence_presentations(
                presentation_scope
            )
            presentations_by_file_id = verify_evidence_presentations(
                selection=presentation_selection,
                sources=sources,
                passage_scope=presentation_scope,
            )
            if presentations_by_file_id:
                sources = attach_verified_presentations(
                    sources=sources,
                    presentations_by_file_id=presentations_by_file_id,
                )
                validated_answer = validated_answer.model_copy(
                    update={"sources": sources}
                )
        except Exception:
            validated_answer = validated_answer.model_copy(
                update={
                    "warnings": [
                        *validated_answer.warnings,
                        STRUCTURED_PROCESSING_FAILED_WARNING,
                    ]
                }
            )

        return validated_answer

    except Exception as error:
        return VDRAnswer(
            answer=FALLBACK_ANSWER,
            source_files=[],
            quotes=[],
            warnings=[
                "The Q&A workflow failed while searching the VDR.",
                str(error),
            ],
            status="error",
            workflow="qa",
        )
