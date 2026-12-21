# Personal AI Profile Agent 🤖

An AI-powered personal profile assistant that allows recruiters and users to interact with a professional profile through natural language conversations.

Built using **Python, FastAPI, LangChain, LangGraph, RAG, FAISS, Groq, and React**, the application retrieves relevant profile information and generates context-grounded responses.

## 🚀 Features

- **Intelligent Question Understanding:** Uses an LLM-based intent classifier to understand user queries.
- **RAG-Based Retrieval:** Retrieves relevant information from profile documents using FAISS vector search.
- **Project Information:** Provides details about professional and personal projects.
- **Profile Q&A:** Answers questions about technical skills, work experience, education, achievements, and availability.
- **All Projects Retrieval:** Retrieves and presents all projects in a structured format.
- **Conversation Memory:** Maintains conversation context using LangGraph checkpointing.
- **Unknown Query Handling:** Identifies unrelated questions and returns a predefined fallback response.
- **Interactive Chat Interface:** React-based frontend with Markdown-formatted responses.

## 🛠️ Tech Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Backend | FastAPI |
| AI Frameworks | LangChain, LangGraph |
| LLM | Groq |
| RAG | Retrieval-Augmented Generation |
| Vector Database | FAISS |
| Embeddings | HuggingFace Embeddings |
| Frontend | React, JavaScript, CSS |
| API Communication | REST API |
| Conversation Memory | LangGraph MemorySaver |

## 🏗️ Architecture

1. User submits a question through the React chat interface.
2. The frontend sends the question to the FastAPI backend.
3. The LLM-based intent classifier identifies the query category.
4. Based on the intent:
   - Retrieves all projects when requested.
   - Performs relevant document retrieval using FAISS for profile-related questions.
   - Handles unrelated questions using a predefined fallback response.
5. LangGraph manages the workflow.
6. Groq LLM generates a structured, context-grounded response.
7. The response and relevant sources are returned to the frontend.
8. React Markdown renders the response in the chat interface.

## 📂 Project Structure

```text
resumeAgent/
│
├── agents/
│   ├── graph.py
│   └── intent_classifier.py
│
├── data/
│   ├── profile.md
│   └── Kshitij_Sharma.pdf
│
├── rag/
│   ├── ingest.py
│   └── retriever.py
│
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── ...
│
├── main.py
├── config.py
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/personal-ai-profile-agent.git
cd personal-ai-profile-agent
```

### 2. Backend Setup

Create and activate a virtual environment:

```bash
python -m venv resumevenv
```

Activate it on macOS/Linux:

```bash
source resumevenv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file in the root directory:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=your_groq_model
```

Replace the placeholder values with your Groq API credentials and configured model.

### 4. Prepare the Vector Store

Run the project's document ingestion script to process the profile documents and create the FAISS vector store.

### 5. Start the Backend

```bash
uvicorn main:app --reload
```

Backend URL:

```text
http://127.0.0.1:8000
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

### 6. Frontend Setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the local URL provided by Vite in your browser.

## 🔌 API Endpoint

### POST `/chat`

Accepts a user question and returns an AI-generated response.

**Request Body:**

```json
{
  "question": "What are my technical skills?",
  "thread_id": "unique-conversation-id"
}
```

**Response Example:**

```json
{
  "question": "What are my technical skills?",
  "answer": "Your technical skills include Python, FastAPI, LangChain, LangGraph, RAG, and MySQL.",
  "source": ["data/profile.md"]
}
```

## 🧠 Key AI Components

- **Intent Classifier:** Categorizes questions into intents such as skills, experience, education, achievements, availability, project details, and all projects.
- **Retriever:** Fetches relevant profile information using FAISS.
- **LangGraph Workflow:** Controls retrieval, routing, response generation, and conversation handling.
- **Structured Output:** Uses Pydantic models to maintain consistent response formats.
- **Context-Grounded Responses:** Ensures answers are based on the available profile information.

## 🔒 Security

- API keys and environment variables are excluded using `.gitignore`.
- Sensitive credentials should never be committed to the repository.
- Profile documents and personal information should be reviewed before making the repository public.

## 👨‍💻 Author

**Kshitij Sharma**

GenAI Engineer | Python Developer | AI Agent Developer

---

⭐ If you find this project interesting, feel free to star the repository!