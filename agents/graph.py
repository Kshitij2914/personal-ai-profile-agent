from typing import TypedDict, Literal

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

class IntentResponse(BaseModel):
    intent: Literal[
        "all_projects",
        "profile_question",
        "greeting",
        "general_question"
    ] = Field(
        description="Identify the user's intent from their question."
    )

# 2. initialize Groq model
llm = ChatGroq(
    api_key=GROQ_API_KEY,
    model_name=GROQ_MODEL,
    temperature=0
)

# 3. retrieve relevant documents

# def retrieve(state: AgentState):
#     question = state["question"]

#     # Detect user intent using the LLM
#     intent = classify_intent(question)

#     # Retrieve all projects when requested
#     if intent == "all_projects":
#         documents = retrieve_all_projects()
#         source = ["data/profile.md"]

#     else:
#         documents, source = retrieve_documents(question)

#     context_parts = []

#     for doc in documents:
#         context_parts.append(
#             f"Source: {doc.metadata.get('source', 'data/profile.md')}\n"
#             f"Content: {doc.page_content}"
#         )

#     context = "\n\n".join(context_parts)

#     return {
#         "context": context,
#         "source": source
#     }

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

    1. Answer profile-related questions strictly using the provided context.
    2. Never invent or assume information.
    3. Answer only what the user asks. Be concise and clear.
    4. If information is unavailable, say:
    "This information is not available in the provided context."
    5. For missing project details, say:
    "Not specified in the provided context."
    6. Associate technologies with projects only when explicitly confirmed.
    7. Include only directly supporting source documents. Return an empty source list for general conversation or unavailable answers.
    8. Respond naturally to greetings and general messages.
    9. 9. When asked about all projects:
        - Always number projects sequentially (1, 2, 3, 4).
        - Use this exact heading format: **1. Project Name**
        - Add a blank line before every new project heading.
        - Keep each project's details under its own heading.
        - Never combine two project headings on the same line.
    10. Use this format for project answers:
        **Project Name**
        - **Technologies Used:** ...
        - **Project Overview:** ...
        - **Key Functionalities:** ...
        - **My Role:** ...
    11. Use compact standard Markdown. Avoid unnecessary blank lines and HTML entities.
    12. MISSING INFORMATION HANDLING:
1. Display a project field only when relevant information is available in the provided context.
2. If a field has no information, omit that entire field, including its heading.
3. Never display placeholders such as "Not specified in the provided context."
4. Do not generate or assume missing information.
5. Keep the remaining project sections in their original order.
6. Apply this rule to Technologies Used, Project Overview,
   Key Functionalities, and My Role.
    

    
    Context:
    {context}

    Previous Conversation :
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
    question = state["question"].lower().strip().rstrip("!?.")

    simple_messages = {
        "hi", "hello", "hey",
        "good morning", "good afternoon", "good evening",
        "thanks", "thank you", "thanks a lot",
        "thank you so much"
    }

    if question in simple_messages:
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
