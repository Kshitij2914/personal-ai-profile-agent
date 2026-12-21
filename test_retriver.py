from rag.retriever import vectorstore

all_docs = vectorstore.docstore._dict.values()

for doc in all_docs:
    project = doc.metadata.get("Project")
    if project:
        print(project)