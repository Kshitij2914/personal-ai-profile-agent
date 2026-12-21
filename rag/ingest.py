from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter, MarkdownHeaderTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS


from config import DATA_PATH, VECTORSTORE_PATH, EMBEDDING_MODEL
import os



def ingest_documents():

    documents = []

    # Load and split PDF files
    pdf_documents = []

    for file in os.listdir(DATA_PATH):
        if file.endswith(".pdf"):
            loader = PyPDFLoader(os.path.join(DATA_PATH, file))
            pdf_documents.extend(loader.load())

    pdf_splitter = RecursiveCharacterTextSplitter(
        chunk_size=700,
        chunk_overlap=100
    )

    pdf_chunks = pdf_splitter.split_documents(pdf_documents)

    # Load and split profile.md using headings
    profile_path = os.path.join(DATA_PATH, "profile.md")

    if os.path.exists(profile_path):
        with open(profile_path, "r", encoding="utf-8") as file:
            markdown_text = file.read()

        markdown_splitter = MarkdownHeaderTextSplitter(
            headers_to_split_on=[
                ("#", "Section"),
                ("##", "Subsection"),
                ("###", "Subsubsection"),
                ("####", "Project")
            ],
            strip_headers=False
        )

        markdown_chunks = markdown_splitter.split_text(markdown_text)
    else:
        markdown_chunks = []

    # Combine chunks
    documents = pdf_chunks + markdown_chunks

    # Create embeddings
    embeddings = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL
    )

    # Store in FAISS
    vectorstore = FAISS.from_documents(documents, embeddings)

    # Save vector database
    vectorstore.save_local(VECTORSTORE_PATH)

    print(f"Successfully processed {len(documents)} chunks.")


if __name__ == "__main__":
    ingest_documents()




# def ingest_documents():

#     documents = []

#     #load resume pdf
#     for file in os.listdir(DATA_PATH):
#         if file.endswith(".pdf"):
#             loader = PyPDFLoader(os.path.join(DATA_PATH, file))
#             documents.extend(loader.load())

#     #load profile markdown
#     profile_path = os.path.join(DATA_PATH, "profile.md")

#     if os.path.exists(profile_path):
#         loader = TextLoader(profile_path, encoding="utf-8")
#         documents.extend(loader.load())

#     # split documents into chunks
#     text_splitter = RecursiveCharacterTextSplitter(
#         chunk_size=700,
#         chunk_overlap=100,
#     )

#     chunks = text_splitter.split_documents(documents)

#     # Convert text chunks into embeddings
#     embeddings = HuggingFaceEmbeddings(
#         model_name=EMBEDDING_MODEL
#     )

#     # Store embeddings in FAISS vector store
#     vectorstore = FAISS.from_documents(chunks, embeddings)

#     # Save vector database locally
#     vectorstore.save_local(VECTORSTORE_PATH)

#     print(f"Successfully processed {len(chunks)} chunks.")

# if __name__ == "__main__":
#     ingest_documents()
