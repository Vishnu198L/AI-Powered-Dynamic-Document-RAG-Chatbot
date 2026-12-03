from langchain_community.document_loaders import (
    TextLoader,
    PyPDFLoader,
    CSVLoader
)

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma

from dotenv import load_dotenv
from pathlib import Path
import os


# Load environment variables

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found")


# Document folder

DOCUMENT_DIR = BASE_DIR / "Document loader"


# Load TXT document

txt_loader = TextLoader(
    str(DOCUMENT_DIR / "company_handbook.txt"),
    encoding="utf-8"
)

txt_documents = txt_loader.load()

print("TXT documents:", len(txt_documents))


# Load PDF document

pdf_loader = PyPDFLoader(
    str(DOCUMENT_DIR / "nimbus_incident_report.pdf")
)

pdf_documents = pdf_loader.load()

print("PDF documents:", len(pdf_documents))


# Load CSV document

csv_loader = CSVLoader(
    file_path=str(DOCUMENT_DIR / "product_catalog.csv"),
    encoding="utf-8"
)

csv_documents = csv_loader.load()

print("CSV documents:", len(csv_documents))


# Combine all documents

documents = (
    txt_documents
    + pdf_documents
    + csv_documents
)

print("\nTotal documents:", len(documents))


# Text splitting

splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50
)

chunks = splitter.split_documents(documents)

print("Total chunks:", len(chunks))


# Load embedding model

embeddings = GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-001",
    google_api_key=api_key
)


# Combined vector database path

DB_PATH = BASE_DIR / "VectorStore" / "combined_chroma_db"


# Avoid duplicate indexing

if DB_PATH.exists():
    raise FileExistsError(
        "Combined database already exists. "
        "Use the existing database instead of indexing again."
    )


# Create combined ChromaDB

vectorstore = Chroma.from_documents(
    documents=chunks,
    embedding=embeddings,
    persist_directory=str(DB_PATH)
)

print("\nCombined ChromaDB created successfully!")

print("Database location:", DB_PATH)


# Test similarity search

query = "When are performance reviews conducted?"

results = vectorstore.similarity_search(query, k=3)

print("\nSimilarity Search Results:")

for i, result in enumerate(results):

    print(f"\nResult {i + 1}")

    print("Content:", result.page_content)

    print("Source:", result.metadata)