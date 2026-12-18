"""Build compact conversation context for follow-up questions.

This module helps the assistant understand references like "that report"
or "these risks" by passing recent chat history into the retrieval flow.
"""

"""Build conversation context for follow-up questions.

This module prepares a compact conversation history that helps the
assistant understand references in follow-up questions.

The conversation history is only used to resolve context.
It must never be treated as factual evidence.
"""


def build_conversation_context(
    messages: list[dict],
    max_messages: int = 6, #Maximum number of recent messages to include in the conversation context 
) -> str: #expected output of function is string containing formatted conversation context
    """Build a compact conversation history.

    Args: 
        messages:
            Streamlit chat history.

        max_messages:
            Maximum number of recent messages to include.

    Returns:
        A formatted conversation string.
    """

    recent_messages = messages[-max_messages:] #Take all messages from the end of the list up to maximum number defined above -> only most recent messages included as context

    context = [] #Context list initialized

    for message in recent_messages: #For loop iterates through each messages in recent_messages -> extracts role and content of each message and formats them into a string representation that is appended to the context list

        role = message.get("role", "unknown").upper() #Get the role of the message (e.g. user) 

        content = message.get("content", "").strip() #get the content of the message and clean by strpping whitespace/s

        if content: #If loop checking content is not empty -> append string to context list in defined format
            context.append(f"{role}: {content}")

    return "\n\n".join(context) #Return the context list as single string with each message separated by two new lines 
