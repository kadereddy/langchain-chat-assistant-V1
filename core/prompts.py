from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder


def build_prompt(system_message: str) -> ChatPromptTemplate:
    """Construit le ChatPromptTemplate avec un system prompt donné (persona)."""
    return ChatPromptTemplate.from_messages(
        [
            ("system", system_message),
            MessagesPlaceholder(variable_name="history"),
            ("human", "{question}"),
        ]
    )
