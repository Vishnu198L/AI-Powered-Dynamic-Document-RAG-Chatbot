from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import Chroma
from dotenv import load_dotenv
import os

load_dotenv()

loader = TextLoader("../Document loader/company_handbook.txt")
documents = loader.load()

print("Number of documents:", len(documents))

splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50
)
chunks = splitter.split_documents(documents)
print("Number of chunks:", len(chunks))

embeddings = GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-001",
    google_api_key=os.getenv("GEMINI_API_KEY")
)

print("Embedding model created successfully!")

vectorstore = Chroma.from_documents(
    documents=chunks,
    embedding=embeddings,
    persist_directory="./chroma_db"
)
print("Chroma vector store created successfully!")

query="When are performance reviews conducted?"

results=vectorstore.similarity_search(query, k=2)
print("\nRelevant chunks:\n")

for i, result in enumerate(results):
    print(f"------Result {i+1}------")
    print(result.page_content)
    print()
