"""Extract retrieved passages from completed OpenAI File Search calls."""

from src.schemas.evidence import RetrievedSearchResult


def _optional_text(value: object) -> str | None:
    return value if isinstance(value, str) else None


def _optional_score(value: object) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value)


def extract_search_results( #Function takes raw OpenAI API response object and extracts retreived passages from file search tool call -> return list of RetrievedSearchResult objects containing file_id, filename, text, and score for each retrieved passage
    response: object,
) -> list[RetrievedSearchResult]:
    """Return File Search results in response and result order."""

    output = getattr(response, "output", None)
    if not isinstance(output, list): #If condition -> Check if output is not a list -> if true return empty list -> no results to extract
        return []

    extracted: list[RetrievedSearchResult] = [] #Initialize empty list to hold extracted search results 

    for item in output: #For loop iterates through each item in output list -> checks if item is a completed file search call and extracts results if so
        if getattr(item, "type", None) != "file_search_call":
            continue
        if getattr(item, "status", None) != "completed":
            continue

        results = getattr(item, "results", None) #Getattr function retrieves results attribute from item
        if not isinstance(results, list):
            continue

        for result in results: #For loop iterates through each result in result list -> extracts file id, filename, text, and score from each result and appends to extracted list as a RetrievedSearchResult object
            extracted.append(
                RetrievedSearchResult(
                    file_id=_optional_text(
                        getattr(result, "file_id", None)
                    ),
                    filename=_optional_text(
                        getattr(result, "filename", None)
                    ),
                    text=_optional_text(getattr(result, "text", None)),
                    score=_optional_score(getattr(result, "score", None)),
                )
            )

    return extracted #Return the RetrievedSearchResult list containing all extracted search results -> later used for citation resolution and displaying retrieved passages to user in app
