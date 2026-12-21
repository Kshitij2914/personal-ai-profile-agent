from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

from config import VECTORSTORE_PATH, EMBEDDING_MODEL

# load embedding model
embeddings = HuggingFaceEmbeddings(
    model_name=EMBEDDING_MODEL
)

# load existing FAISS database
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

