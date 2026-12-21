from langchain_community.document_loaders import PyPDFLoader

loader = PyPDFLoader("data/Kshitij_Sharma.pdf")
pages = loader.load()

print("\n--- COMPLETE PDF TEXT ---")
print(pages[0].page_content)