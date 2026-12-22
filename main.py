
from fastapi import FastAPI
from pydantic import BaseModel

from agents.graph import agent

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="Personal AI Profile Agent"
)

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["http://localhost:5173"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://personal-ai-profile-agent-az3ad56de-spider-0ea9.vercel.app"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request structure
class ChatRequest(BaseModel):
    question: str
    thread_id: str


@app.get("/")
async def home():
    return {
        "message": "Welcome to my Personal AI Profile Agent"
    }


@app.get("/health")
async def health():
    return {
        "status": "healthy"
    }


# Chat API
@app.post("/chat")
def chat(request: ChatRequest):

    response = agent.invoke({
        "question": request.question,
        "context": "",
        "answer": "",
        "source": [],
        # "chat_history": []
    },
    config = {
        "configurable": {
            "thread_id": request.thread_id
        }
    })

    return {
        "question": request.question,
        "answer": response["answer"],
        "source": response["source"]
    }
