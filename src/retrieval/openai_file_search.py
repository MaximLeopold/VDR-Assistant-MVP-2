"""OpenAI File Search service.

This module is responsible for communicating with the OpenAI
Responses API using the File Search tool.

The rest of the application should never call the OpenAI API directly.
Instead, all retrieval requests should go through this module.
"""

from openai import OpenAI

from src.config.settings import (
    OPENAI_API_KEY,
    OPENAI_MODEL,
)


def get_openai_client() -> OpenAI:
    """Create and return an OpenAI client."""

    return OpenAI(api_key=OPENAI_API_KEY)


def search_vector_store(
    question: str,
    vector_store_id: str,
    instructions: str,
):
    """Search the active OpenAI vector store.

    Args:
        question:
            The user's current question.

        vector_store_id:
            The OpenAI vector store to search.

        instructions:
            System instructions guiding the model.

    Returns:
        The raw OpenAI Responses API object.

    Notes:
        This function intentionally returns the raw OpenAI response.
        Parsing the response is the responsibility of
        citation_extractor.py.
    """

    client = get_openai_client() #Function creates an OpenAI client using the API key defined in settings/v.env. - client used to interact with OpenAI Responses API 

    #The reponse object returned by OpenAI responses API contains the answer -> structured container / pydantic model from OpenAI SDK
    response = client.responses.create( #Sends request to OpenAI Response API with model, user question, instructions, and tool file search -> returns raw response object stored in local variable response 
        model=OPENAI_MODEL, #.create above is the method that sends the request (function attached to object) 
        input=question, #Question from user passed into to generate answer 
        instructions=instructions, #Instructions from the Q&A workflow prompt passed into Responses API to guide model in generating answer 
        tools=[ #Available tools for model for generating response -> for now only file search tool enabled to allow model to search vector store for relevant passages to answer user question
            {
                "type": "file_search",
                "vector_store_ids": [vector_store_id],
            }
        ],
        include=["file_search_call.results"], #Include the tool call results in response -> model can access retrieved VDR passages to generate answer and citations 
    )

    return response #Return the raw response object from the OpenAI response API -> later passed onto answer extraction and citation resolution functions for further processing and validation
