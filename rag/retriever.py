
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import FAISS

from config import VECTORSTORE_PATH

# Initialize Gemini embeddings
embeddings = GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-001"
)

# Load existing FAISS database
vectorstore = FAISS.load_local(
    VECTORSTORE_PATH,
    embeddings,
    allow_dangerous_deserialization=True
)


def retrieve_documents(question: str):
    results = vectorstore.similarity_search(
        question,
        k=8
    )

    source = list(set(
        doc.metadata.get("source") for doc in results
    ))

    return results, source


def retrieve_all_projects():
    all_docs = vectorstore.docstore._dict.values()

    project_documents = [
        doc for doc in all_docs
        if doc.metadata.get("Project")
    ]

    return project_documents








# import os

# from langchain_huggingface import HuggingFaceEndpointEmbeddings
# from langchain_community.vectorstores import FAISS

# from config import VECTORSTORE_PATH, EMBEDDING_MODEL

# # Use HuggingFace hosted inference instead of loading the model locally
# embeddings = HuggingFaceEndpointEmbeddings(
#     model=EMBEDDING_MODEL,
#     task="feature-extraction",
#     huggingfacehub_api_token=os.getenv("HF_TOKEN")
# )

# # Load existing FAISS database
# vectorstore = FAISS.load_local(
#     VECTORSTORE_PATH,
#     embeddings,
#     allow_dangerous_deserialization=True
# )

# def retrieve_documents(question: str):
#     results = vectorstore.similarity_search(
#         question,
#         k=8
#     )
#     source = list(set(
#         doc.metadata.get("source") for doc in results
#     ))
    
#     return results, source

# def retrieve_all_projects():
#     all_docs = vectorstore.docstore._dict.values()

#     project_documents = [
#         doc for doc in all_docs
#         if doc.metadata.get("Project")
#     ]

#     return project_documents