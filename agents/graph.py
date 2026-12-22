from typing import TypedDict

from langgraph.graph import StateGraph, START, END
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate

# from rag.retriever import retrieve_documents
from rag.retriever import retrieve_documents, retrieve_all_projects
from config import GROQ_API_KEY, GROQ_MODEL

from pydantic import BaseModel, Field

from langgraph.checkpoint.memory import MemorySaver

from agents.intent_classifier import classify_intent

# 1. define shared state
class AgentState(TypedDict):
    question:str
    context:str
    answer:str
    source: list[str]
    chat_history: list
    intent: str

#output schema for the agent
class AgentResponse(BaseModel):
    answer: str = Field(description="Answer to the user's question")
    source: list[str] = Field(
        description="Source documents that directly support the answer"
    )

# 2. initialize Groq model
llm = ChatGroq(
    api_key=GROQ_API_KEY,
    model_name=GROQ_MODEL,
    temperature=0
)

# 3. retrieve relevant documents
def retrieve(state: AgentState):
    question = state["question"]

    # Detect user intent
    intent = classify_intent(question)

    # Handle unrelated questions without document retrieval
    if intent == "unknown":
        return {
            "context": "",
            "source": [],
            "intent": intent
        }

    # Retrieve all projects
    if intent == "all_projects":
        documents = retrieve_all_projects()
        source = ["data/profile.md"]

    # Retrieve relevant documents for other profile questions
    else:
        documents, source = retrieve_documents(question)

    context_parts = []

    for doc in documents:
        context_parts.append(
            f"Source: {doc.metadata.get('source', 'data/profile.md')}\n"
            f"Content: {doc.page_content}"
        )

    context = "\n\n".join(context_parts)

    return {
    "context": context,
    "source": source,
    "intent": intent
}

def route_after_retrieval(state: AgentState):
    if state["intent"] == "unknown":
        return "unknown"

    return "generate"

def unknown_response(state: AgentState):
    answer = "This information is not available in the provided context."

    chat_history = state.get("chat_history", [])[-3:]

    return {
        "answer": answer,
        "source": [],
        "chat_history": chat_history + [
            {
                "question": state["question"],
                "answer": answer
            }
        ]
    }


# 4. generate answer using LLM
def generate(state: AgentState):

    prompt = ChatPromptTemplate.from_template("""
    You are a Personal AI Profile Agent.

    STRICT RULES:

    1. Answer profile-related questions using ONLY the provided Context.
    2. Treat the Context as the source of truth.
    3. Read all relevant context sections before answering.
    4. If the exact requested information exists in the Context, you MUST provide it.
    5. Do not say information is unavailable when it is explicitly present in the Context.
    6. Never invent, assume, or modify personal information.
    7. Answer only what the user asks. Keep answers concise and clear.
    8. If information is genuinely missing, respond exactly:
    "This information is not available in the provided context."
    9. Include only directly supporting source documents.
    10. Associate technologies with projects only when explicitly confirmed.

    PROFILE INFORMATION RULES:

    - For salary questions, provide the exact CTC value and unit from Context.
    - Distinguish Previous or Current CTC from Expected CTC.
    - Never confuse the two values.
    - Do not calculate or modify salary figures.

    PROJECT ANSWERING RULES:

    - When asked about all projects, number them sequentially.
    - Use the heading format: **1. Project Name**
    - Keep each project under its own heading.
    - Use these sections when information is available:
    - Technologies Used
    - Project Overview
    - Key Functionalities
    - My Role
    - Omit unavailable project sections.
    - Never invent missing project details.

    FORMATTING RULES:

    - Use compact standard Markdown.
    - Avoid unnecessary blank lines and HTML entities.
    - Be conversational and concise.

    Context:
    {context}

    Previous Conversation:
    {chat_history}

    Question:
    {question}
    """)

    # structured_output = llm.with_structured_output(AgentResponse)
    structured_output = llm.with_structured_output(
        AgentResponse,
        method="json_schema"
    )
    chain = prompt | structured_output

    chat_history = state.get("chat_history", [])[-3:]

    response = chain.invoke({
        "context": state["context"],
        "question": state["question"],
        "chat_history": chat_history
    })
    # print("RAW AI RESPONSE:", repr(response.answer))
    return {
        "answer": response.answer,
        "source": list(set(
            src for src in response.source
            if src in state["source"]
        )),
        "chat_history": chat_history + [
            {
                "question": state["question"],
                "answer": response.answer
            }
        ]
    }


# Route simple messages without calling the LLM
def route_question(state: AgentState):
    intent = classify_intent(state["question"])

    if intent == "greeting":
        return "greeting"

    return "retrieve"


# Handle greetings and thank-you messages
def greeting(state: AgentState):
    question = state["question"].lower().strip().rstrip("?!.")

    if question in {"thanks", "thank you", "thanks a lot", "thank you so much"}:
        answer = "You're welcome! Let me know if you need anything else."

    elif question == "good morning":
        answer = "Good morning! Hope you're having a great day."

    elif question == "good afternoon":
        answer = "Good afternoon! How can I help you?"

    elif question == "good evening":
        answer = "Good evening! How can I help you?"

    else:
        answer = "Hello! How can I help you with my profile, skills, experience, or projects?"

    chat_history = state.get("chat_history", [])[-3:]

    return {
        "answer": answer,
        "source": [],
        "chat_history": chat_history + [
            {"question": state["question"], "answer": answer}
        ]
    }


# 5. Build LangGraph workflow
graph_builder = StateGraph(AgentState)

graph_builder.add_node("greeting", greeting)
graph_builder.add_node("retrieve", retrieve)
graph_builder.add_node("generate", generate)
graph_builder.add_node("unknown_response", unknown_response)

graph_builder.add_conditional_edges(
    START,
    route_question,
    {
        "greeting": "greeting",
        "retrieve": "retrieve"
    }
)

graph_builder.add_edge("greeting", END)
graph_builder.add_conditional_edges(
    "retrieve",
    route_after_retrieval,
    {
        "unknown": "unknown_response",
        "generate": "generate"
    }
)
graph_builder.add_edge("unknown_response", END)
graph_builder.add_edge("generate", END)


# 6. Create memory
memory = MemorySaver()

# 7. Compile graph
agent = graph_builder.compile(checkpointer=memory)
