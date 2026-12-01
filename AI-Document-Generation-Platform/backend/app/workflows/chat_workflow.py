
from typing import TypedDict
from langgraph.graph import StateGraph, END

from app.services.llm_service import generate_response


# Workflow State
class ChatState(TypedDict):
    message: str
    history: list
    response: str
    documents: list
    document_context: str
    validation_status: str


# Agent 1: Document Understanding
def document_understanding_agent(state: ChatState):

    documents = state.get("documents", [])

    context = ""

    for document in documents:
        context += (
            f"\nDocument: {document.get('filename', '')}\n"
            f"Analysis: {document.get('analysis', '')}\n"
        )

    return {
        "document_context": context
    }


# Agent 2: Content Generation
def content_generation_agent(state: ChatState):

    response = generate_response(
        state["message"],
        state["history"],
        state.get("documents", [])
    )

    return {
        "response": response
    }


# Agent 3: Validation
def validation_agent(state: ChatState):

    response = state.get("response", "")

    if response and response.strip():
        status = "passed"
    else:
        status = "failed"

    return {
        "validation_status": status
    }


# Agent 4: Final Response
def final_generation_agent(state: ChatState):

    if state.get("validation_status") == "passed":
        return {"response": state["response"]}

    return {
        "response": "Sorry, I could not generate a valid response. Please try again."
    }


# Create LangGraph workflow
workflow = StateGraph(ChatState)

# Add agents
workflow.add_node(
    "document_understanding",
    document_understanding_agent
)

workflow.add_node(
    "content_generation",
    content_generation_agent
)

workflow.add_node(
    "validation",
    validation_agent
)

workflow.add_node(
    "final_generation",
    final_generation_agent
)

# Define workflow sequence
workflow.set_entry_point("document_understanding")

workflow.add_edge(
    "document_understanding",
    "content_generation"
)

workflow.add_edge(
    "content_generation",
    "validation"
)

workflow.add_edge(
    "validation",
    "final_generation"
)

workflow.add_edge(
    "final_generation",
    END
)

# Compile workflow
chat_workflow = workflow.compile()
