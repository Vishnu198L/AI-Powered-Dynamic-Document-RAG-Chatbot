from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Load document
loader = TextLoader("Document loader/company_handbook.txt")
documents = loader.load()

print("Number of documents:", len(documents))

# Split document into chunks
splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50
)

chunks = splitter.split_documents(documents)

print("Number of chunks:", len(chunks))

# Create embeddings
embeddings = GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-001",
    google_api_key=os.getenv("GEMINI_API_KEY")
)

# Convert chunks to text
texts = [chunk.page_content for chunk in chunks]

# Generate vectors
vectors = embeddings.embed_documents(texts)

print("Number of vectors:", len(vectors))
print("First vector:", vectors[0])
print("Vector length:", len(vectors[0]))