from pathlib import Path
from functools import lru_cache

import os
import uuid
import hashlib

from dotenv import load_dotenv

from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from services.document_processor import process_document


# Project directory

BASE_DIR = Path(__file__).resolve().parent.parent


# Load environment variables

load_dotenv(BASE_DIR / ".env")

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError(
        "GEMINI_API_KEY not found in .env file"
    )


# Dynamic vector database directory

SESSION_DB_DIR = (
    BASE_DIR
    / "VectorStore"
    / "session_databases"
)

SESSION_DB_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# Load embedding model

embeddings = GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-001",
    google_api_key=api_key
)


# Generate safe collection name

def get_collection_name(session_id):

    if not session_id.strip():

        raise ValueError(
            "Session ID cannot be empty"
        )

    session_hash = hashlib.sha256(
        session_id.encode("utf-8")
    ).hexdigest()

    return f"session_{session_hash[:48]}"


# Create or load session vector database

@lru_cache(maxsize=32)
def get_vectorstore(session_id):

    collection_name = get_collection_name(
        session_id
    )

    vectorstore = Chroma(
        collection_name=collection_name,
        persist_directory=str(SESSION_DB_DIR),
        embedding_function=embeddings
    )

    return vectorstore


# Generate file hash

def calculate_file_hash(file_path):

    file_path = Path(file_path)

    file_hash = hashlib.sha256()

    with open(file_path, "rb") as file:

        for block in iter(
            lambda: file.read(65536),
            b""
        ):

            file_hash.update(block)

    return file_hash.hexdigest()


# List uploaded documents

def list_documents(session_id):

    vectorstore = get_vectorstore(
        session_id
    )

    stored_data = vectorstore.get(
        include=["metadatas"]
    )

    documents = {}

    for metadata in stored_data["metadatas"] or []:

        metadata = metadata or {}

        document_id = metadata.get(
            "document_id"
        )

        if not document_id:

            continue

        if document_id not in documents:

            documents[document_id] = {

                "document_id": document_id,

                "filename": metadata.get(
                    "source",
                    "Unknown"
                ),

                "file_type": metadata.get(
                    "file_type",
                    "Unknown"
                ),

                "file_hash": metadata.get(
                    "file_hash",
                    ""
                ),

                "total_chunks": 0
            }

        documents[document_id]["total_chunks"] += 1

    return list(documents.values())


# Add uploaded document

def add_document(file_path, session_id):

    file_path = Path(file_path)

    if not file_path.is_file():

        raise FileNotFoundError(
            "Uploaded file not found"
        )


    # Generate file hash

    file_hash = calculate_file_hash(
        file_path
    )


    # Check duplicate documents

    existing_documents = list_documents(
        session_id
    )

    for document in existing_documents:

        if document["file_hash"] == file_hash:

            return {
                "status": "duplicate",
                "message": "Document already uploaded",
                "document_id": document["document_id"],
                "filename": document["filename"],
                "total_chunks": document["total_chunks"]
            }


    # Process uploaded document

    result = process_document(
        file_path
    )

    chunks = result["chunks"]


    # Generate unique document ID

    document_id = str(uuid.uuid4())


    # Add additional metadata

    chunk_ids = []

    for index, chunk in enumerate(chunks):

        chunk.metadata["document_id"] = document_id

        chunk.metadata["session_id"] = session_id

        chunk.metadata["file_hash"] = file_hash

        chunk_id = f"{document_id}_{index + 1}"

        chunk_ids.append(chunk_id)


    # Load session database

    vectorstore = get_vectorstore(
        session_id
    )


    # Generate embeddings and store chunks

    try:

        vectorstore.add_documents(
            documents=chunks,
            ids=chunk_ids
        )

    except Exception:

        # Remove any partially indexed chunks

        stored = vectorstore.get(
            where={"document_id": document_id}
        )

        if stored["ids"]:

            vectorstore.delete(
                ids=stored["ids"]
            )

        raise


    # Return upload information

    return {

        "status": "success",

        "message": "Document indexed successfully",

        "document_id": document_id,

        "filename": result["filename"],

        "file_type": result["file_type"],

        "total_documents": result["total_documents"],

        "total_chunks": len(chunks)
    }


# Retrieve relevant document chunks

def search_documents(
    question,
    session_id,
    k=5
):

    vectorstore = get_vectorstore(
        session_id
    )

    stored_chunks = vectorstore.get(
        include=[]
    )["ids"]

    if not stored_chunks:

        return []

    return vectorstore.similarity_search(
        question,
        k=min(k, len(stored_chunks))
    )


# Remove a specific uploaded document

def remove_document(
    document_id,
    session_id
):

    vectorstore = get_vectorstore(
        session_id
    )

    stored_data = vectorstore.get(
        where={
            "document_id": document_id
        }
    )

    chunk_ids = stored_data["ids"]

    if not chunk_ids:

        return {
            "status": "not_found",
            "message": "Document not found"
        }


    # Delete document embeddings

    vectorstore.delete(
        ids=chunk_ids
    )

    return {

        "status": "success",

        "message": "Document removed successfully",

        "document_id": document_id,

        "deleted_chunks": len(chunk_ids)
    }


# Clear all uploaded documents

def clear_documents(session_id):

    vectorstore = get_vectorstore(
        session_id
    )

    stored_data = vectorstore.get(
        include=[]
    )

    chunk_ids = stored_data["ids"]

    if chunk_ids:

        vectorstore.delete(
            ids=chunk_ids
        )

    return {

        "status": "success",

        "message": "All uploaded documents cleared",

        "deleted_chunks": len(chunk_ids)
    }


# Test vector manager

if __name__ == "__main__":

    session_id = "test_session_001"

    test_file = (
        BASE_DIR
        / "Document loader"
        / "company_handbook.txt"
    )

    try:

        print("\n================================")
        print("      DYNAMIC VECTOR MANAGER")
        print("================================")


        # Add test document

        result = add_document(
            test_file,
            session_id
        )

        print("\nUpload Result:")

        print(result)


        # List documents

        print("\nAvailable Documents:")

        documents = list_documents(
            session_id
        )

        for document in documents:

            print(document)


        # Test similarity search

        question = (
            "When are performance "
            "reviews conducted?"
        )

        results = search_documents(
            question,
            session_id,
            k=3
        )

        print("\nSearch Question:", question)

        print("Retrieved Chunks:", len(results))


        # Display retrieved documents

        for index, document in enumerate(
            results,
            start=1
        ):

            print(f"\nResult {index}")

            print(document.page_content)

            print("Metadata:", document.metadata)


        print("\nVector manager test completed!")


    except Exception as error:

        print("\nError:", error)