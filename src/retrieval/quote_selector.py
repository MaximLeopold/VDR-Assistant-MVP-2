"""Select bounded quotation and evidence candidates in one model call."""

#The model is instructed to select the most relevant passages from the retrieved evidence and quote candidates, while respecting the defined character limits and source constraints
#Output is structured as a QuoteSelection object, which includes the selected passages and their associated metadata
#The selection process is designed to prioritize the most relevant and high-quality passages, while ensuring that the final output adheres to the application's constraints on character limits and source counts
#Module performs model call to OpenAI response API to select best supporting evidence, additional contextual evidence, and direct quotations for the rendered answer 

import json
import logging
from pathlib import Path

from openai import (
    APIError,
    ContentFilterFinishReasonError,
    LengthFinishReasonError,
)
from pydantic import ValidationError

from src.config.settings import OPENAI_MODEL
from src.retrieval.openai_file_search import get_openai_client
from src.schemas.evidence import SourceReference
from src.schemas.quotation import QuoteSelection, SupportSelectionPassage

#Internal limitations for the quote selection process -> can be adjusted based on user feedback 
MAX_SUPPORT_SOURCES = 6
MAX_SUPPORT_PASSAGES_PER_SOURCE = 6
MAX_SUPPORT_PASSAGE_CHARS = 3500
MAX_SUPPORT_TOTAL_PASSAGE_CHARS = 60000
MAX_SUPPORT_QUESTION_CHARS = 4000
MAX_SUPPORT_ANSWER_CHARS = 8000
MAX_SUPPORT_CONTEXT_CHARS = 6000
MAX_SUPPORT_CONTEXT_MESSAGES = 4
MAX_QUOTE_CANDIDATES_TO_PROCESS = 6
MAX_SUPPORT_OUTPUT_TOKENS = 6000

# Compatibility names retained for integrations that inspect these bounds
MAX_QUOTE_SOURCES = MAX_SUPPORT_SOURCES
MAX_QUOTE_PASSAGES_PER_SOURCE = MAX_SUPPORT_PASSAGES_PER_SOURCE
MAX_QUOTE_PASSAGE_CHARS = MAX_SUPPORT_PASSAGE_CHARS
MAX_QUOTE_ANSWER_CHARS = MAX_SUPPORT_ANSWER_CHARS
MAX_QUOTE_OUTPUT_TOKENS = MAX_SUPPORT_OUTPUT_TOKENS

PROMPT_PATH = (
    Path(__file__).resolve().parents[1] / "prompts" / "quote_selection.md"
)
LOGGER = logging.getLogger(__name__) #Logger object created for this module -> used to log warnings and errors during quote selection process


def _usable_file_id(value: object) -> str | None: #Function checks if value is a string and not empty or whitespace 
    if not isinstance(value, str):
        return None
    if not value or value.strip() != value:
        return None
    return value


def build_support_evidence_scope( #Function to build the evidence for the quote selection process -> takes a list of SourceReference objects and returns a list of SupportSelectionPassage objects containing bounded passages for each source
    sources: list[SourceReference], #The list of source references to build the evidence -> each source reference contains a file ID and a list of evidence passages
) -> list[SupportSelectionPassage]: #The list of support passages to build the evidence -> each support passage contains a file ID, passage index, and bounded text
    """Build a bounded cited-only scope while retaining original indices."""

    passages: list[SupportSelectionPassage] = [] #Initialize empty list to hold support passages 
    included_sources = 0 #Initialize counter for included sources
    total_chars = 0 #Initialize counter for total characters in the selected passages

    for source in sources: #For loop iterates through each source reference in sources list 
        file_id = _usable_file_id(source.file_id) #Check if the file ID is usable
        if file_id is None: #If condition checks if file ID is None -> if true execute continue statement to skip to next iteration of loop -> only process sources with valid file ID
            continue #If no usable file id is found skip to next iterration of for loop 

        source_passage_count = 0 #Initialize counter for number of passages included for the current source reference
        for passage_index, raw_text in enumerate(source.evidence): #For loop iterates through each passage in source.evidence list -> extracts the raw text and its index for each passage -> used to build the support passages for the quote selection process
            if not isinstance(raw_text, str): #If conditions check if raw text is not a string -> if true skip to next iteration of loop 
                continue

            bounded_text = raw_text[:MAX_SUPPORT_PASSAGE_CHARS] #Bound the raw text to the maximum allowed passage characters -> ensures that each passage does not exceed the defined character limit for the quote selection process
            if not bounded_text.strip(): #If bounded text is empty or only whitespace next loop iteration 
                continue
            if total_chars + len(bounded_text) > MAX_SUPPORT_TOTAL_PASSAGE_CHARS: #If condition checks if the total characters in the selected passages plus the length of the bounded text exceeds the maximum allowed total passage characters -> if true break out of loop -> ensures that the total character limit for the quote selection process is not exceeded
                return passages #Then return the passages list within the defined character limit 

            passages.append( #Append a new support selection passage to the passages list -> contains the file ID, passage index, and bounded text for the current passage -> later used for quote selection process
                SupportSelectionPassage(
                    file_id=file_id,
                    passage_index=passage_index,
                    text=bounded_text,
                )
            )
            total_chars += len(bounded_text) #Increment the total characters counter by the length of the bounded text -> keeps track of the total number of characters in the selected passages to ensure that it does not exceed the defined character limit for the quote selection process
            source_passage_count += 1

            if source_passage_count == MAX_SUPPORT_PASSAGES_PER_SOURCE: #Break out of loop if limit reached for number of passages per sources 
                break

        if source_passage_count:
            included_sources += 1
            if included_sources == MAX_SUPPORT_SOURCES:
                break

    return passages #Return the list of support selection passages

#The function prepares recent conversation context for max support content 
def build_recent_selector_context(
    messages: list[dict],
    current_question: str,
) -> str:
    """Return at most four prior user/assistant messages for query context."""

    eligible: list[tuple[str, str]] = []
    for message in messages: #For loop iterates through messages in messages list 
        role = message.get("role")
        content = message.get("content") #Store content of variable in local variable 
        if role not in {"user", "assistant"} or not isinstance(content, str): #If not a user or assistant message or content is not string skip to next iteration 
            continue
        if content.strip():#If content is not empty or whitespace only append to eligible list as tuple of role and stripped content 
            eligible.append((role, content.strip()))

    if (
        eligible
        and eligible[-1][0] == "user"
        and eligible[-1][1] == current_question.strip()
    ):
        eligible.pop()

    rendered = "\n\n".join(
        f"{role.upper()}: {content}"
        for role, content in eligible[-MAX_SUPPORT_CONTEXT_MESSAGES:]
    )
    return rendered[-MAX_SUPPORT_CONTEXT_CHARS:]


def _build_support_selector_input(
    *,
    question: str,
    provisional_answer: str,
    recent_context: str,
    passages: list[SupportSelectionPassage],
) -> str:
    """Serialize the bounded selector input without source display metadata."""

    payload = {
        "current_question": question[:MAX_SUPPORT_QUESTION_CHARS],
        "provisional_answer": provisional_answer[:MAX_SUPPORT_ANSWER_CHARS],
        "recent_conversation_context": recent_context[
            -MAX_SUPPORT_CONTEXT_CHARS:
        ],
        "retrieved_passages": [
            passage.model_dump(mode="json") for passage in passages
        ],
    }
    return json.dumps(payload, ensure_ascii=False)


def _response_contains_refusal(response: object) -> bool:
    output = getattr(response, "output", None)
    if not isinstance(output, (list, tuple)):
        return False

    for item in output:
        if getattr(item, "type", None) == "refusal":
            return True
        content = getattr(item, "content", None)
        if isinstance(content, (list, tuple)) and any(
            getattr(part, "type", None) == "refusal" for part in content
        ):
            return True
    return False


def select_quote_candidates(
    *,
    question: str,
    provisional_answer: str,
    recent_context: str,
    passages: list[SupportSelectionPassage],
) -> QuoteSelection | None:
    """Return a completed selection, or ``None`` on processing failure."""

    if not passages:
        return QuoteSelection()

    instructions = PROMPT_PATH.read_text(encoding="utf-8")
    selector_input = _build_support_selector_input(
        question=question,
        provisional_answer=provisional_answer,
        recent_context=recent_context,
        passages=passages,
    )
    client = get_openai_client()

    try:
        response = client.responses.parse(
            model=OPENAI_MODEL,
            input=selector_input,
            instructions=instructions,
            text_format=QuoteSelection,
            max_output_tokens=MAX_SUPPORT_OUTPUT_TOKENS,
        )
    except (
        APIError,
        ContentFilterFinishReasonError,
        LengthFinishReasonError,
        ValidationError,
    ) as error:
        LOGGER.warning(
            "Support selection failed after %s.",
            type(error).__name__,
        )
        return None

    if getattr(response, "status", None) != "completed":
        return None
    if _response_contains_refusal(response):
        return None

    selection = getattr(response, "output_parsed", None)
    if not isinstance(selection, QuoteSelection):
        return None
    return selection


# The support-oriented names remain as descriptive aliases for new callers.
def build_quote_evidence_scope(
    sources: list[SourceReference],
) -> list[SupportSelectionPassage]:
    return build_support_evidence_scope(sources)


def select_support_candidates(
    *,
    question: str,
    provisional_answer: str,
    recent_context: str,
    passages: list[SupportSelectionPassage],
) -> QuoteSelection | None:
    return select_quote_candidates(
        question=question,
        provisional_answer=provisional_answer,
        recent_context=recent_context,
        passages=passages,
    )
