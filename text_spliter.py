from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

loader = TextLoader("Document loader/company_handbook.txt")
documents = loader.load()

print("Number of documents:", len(documents))

splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50
)

chunks = splitter.split_documents(documents)
print("Number of chunks:", len(chunks))

print(chunks[1].page_content)
