
from typing import Literal

from langchain_groq import ChatGroq
from pydantic import BaseModel, Field

from config import GROQ_API_KEY, GROQ_MODEL


class IntentResult(BaseModel):
    intent: Literal[
        "all_projects",
        "project_details",
        "skills",
        "experience",
        "education",
        "achievements",
        "availability",
        "greeting",
        "unknown",
        "frontend"
    ] = Field(description="The user's detected intent")


llm = ChatGroq(
    api_key=GROQ_API_KEY,
    model=GROQ_MODEL,
    temperature=0
)

intent_chain = llm.with_structured_output(
    IntentResult,
    method="json_schema"
)


def classify_intent(question: str) -> str:
    
    prompt = f"""
Classify the user's question into exactly one intent.

Intent definitions:
- all_projects: User asks to list or identify all projects.
- project_details: User asks about a specific project or its details.
- skills: User asks about technical or professional skills.
- experience: User asks about work experience or responsibilities.
- education: User asks about education or qualifications.
- achievements: User asks about awards or accomplishments.
- availability: User asks about joining date or notice period.
- frontend: User asks about the frontend, UI, or design of their profile agent.
- greeting: User sends a greeting or casual opening.
- unknown: User asks something unrelated to the profile or project.

Understand different phrasings and synonyms.
Do not classify unrelated general knowledge questions as profile questions.

User question: {question}
"""


    result = intent_chain.invoke(prompt)

    return result.intent
