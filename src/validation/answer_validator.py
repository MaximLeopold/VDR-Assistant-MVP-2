"""Validate VDR answers before rendering.

This module should enforce the rule that every answer needs at least
one citation, otherwise the fallback sentence is returned.
"""

"""Validate extracted VDR answers.

This module is responsible for deciding whether an extracted
answer satisfies the application's quality requirements.
"""

from src.config.constants import FALLBACK_ANSWER
from src.schemas.answer import VDRAnswer


def validate_answer( #Primary answer validation function for answer release to user -> takes answer text, list of source files, list of quotes, and workflow type as inputs
    answer: str,
    source_files: list[str],
    quotes: list[str],
    workflow: str = "qa",
) -> VDRAnswer: #VDRAnswer object returned containing validated answer text etc. -> later used for rendering final answer to user in app 
    """Validate an extracted answer.

    Rules:

    - Every answer must have at least one source file.
    - Empty answers are treated as not found.
    - Unsupported answers return the fallback message.

    Returns:
        A validated VDRAnswer object.
    """

    if not answer.strip(): #If condition checks if answer text is empty or contains only whitespace after stripping -> if true return fallback answer 
        return VDRAnswer(
            answer=FALLBACK_ANSWER,
            source_files=[],
            quotes=[],
            warnings=["No answer returned by the model."],
            status="not_found",
            workflow=workflow,
        )

    if len(source_files) == 0: #If conditions checks if number of source files is 0 -> if true return fallback answer (every answer must have at least one source file)
        return VDRAnswer(
            answer=FALLBACK_ANSWER,
            source_files=[],
            quotes=[],
            warnings=["Answer contains no supporting citations."],
            status="not_found",
            workflow=workflow,
        )

    return VDRAnswer( #Return a validated VDRAnswer object -> later used for rendering final answer to user in app 
        answer=answer,
        source_files=source_files,
        quotes=quotes,
        warnings=[],
        status="success",
        workflow=workflow,
    )
