from fastapi import (
    FastAPI,
    HTTPException,
    UploadFile,
    File,
    Form,
    Query
)

from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Lock

from backend.schemas import (
    ChatRequest,
    ChatResponse,
    ClearRequest,
    ClearResponse,
    UploadResponse,
    DocumentListResponse,
    RemoveResponse
)

from services.document_processor import (
    SUPPORTED_EXTENSIONS
)

from services.vector_manager import (
    add_document,
    list_documents,
    remove_document,
    clear_documents
)

from rag import get_answer


# Project directory

BASE_DIR = Path(__file__).resolve().parent.parent


# Temporary upload directory

UPLOAD_DIR = BASE_DIR / "uploads"

UPLOAD_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# Maximum file size: 20 MB

MAX_FILE_SIZE = 20 * 1024 * 1024


# Create FastAPI application

app = FastAPI(
    title="AI-Powered Dynamic RAG Chatbot",
    description=(
        "Upload documents and ask questions "
        "using Gemini and ChromaDB"
    ),
    version="2.0.0"
)


# Store conversation histories

conversation_sessions = {}

session_lock = Lock()


# Validate session ID

def validate_session_id(session_id):

    session_id = session_id.strip()

    if not session_id or len(session_id) > 128:

        raise HTTPException(
            status_code=400,
            detail="Invalid session ID"
        )

    return session_id


# Home endpoint

@app.get("/")
def home():

    return {

        "message": "AI-Powered Dynamic RAG Chatbot",

        "status": "Running",

        "version": "2.0.0",

        "supported_formats": sorted(
            SUPPORTED_EXTENSIONS
        ),

        "features": [
            "Dynamic document upload",
            "Automatic document processing",
            "Session-specific vector storage",
            "Conversation memory",
            "Source citations",
            "Document removal"
        ]
    }


# Health check endpoint

@app.get("/health")
def health():

    return {

        "status": "healthy",

        "message": "Dynamic RAG backend is running"
    }


# Upload document endpoint

@app.post(
    "/upload",
    response_model=UploadResponse
)
def upload_document(

    session_id: str = Form(...),

    file: UploadFile = File(...)

):

    session_id = validate_session_id(
        session_id
    )

    try:

        # Extract safe filename

        filename = Path(
            (file.filename or "").replace("\\", "/")
        ).name

        if not filename:

            raise HTTPException(
                status_code=400,
                detail="Invalid filename"
            )


        # Check file extension

        extension = Path(
            filename
        ).suffix.lower()

        if extension not in SUPPORTED_EXTENSIONS:

            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file type: {extension}"
            )


        # Create temporary upload folder

        with TemporaryDirectory(
            dir=UPLOAD_DIR
        ) as temp_dir:

            file_path = Path(
                temp_dir
            ) / filename

            total_size = 0


            # Save uploaded file

            with open(file_path, "wb") as output:

                while True:

                    block = file.file.read(
                        1024 * 1024
                    )

                    if not block:

                        break

                    total_size += len(block)

                    if total_size > MAX_FILE_SIZE:

                        raise HTTPException(
                            status_code=413,
                            detail="Maximum file size is 20 MB"
                        )

                    output.write(block)


            # Check empty file

            if total_size == 0:

                raise HTTPException(
                    status_code=400,
                    detail="Uploaded file is empty"
                )


            # Process and index document

            with session_lock:

                result = add_document(
                    file_path=file_path,
                    session_id=session_id
                )


        return result


    except HTTPException:

        raise


    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


    except Exception as error:

        print("Upload error:", error)

        raise HTTPException(
            status_code=500,
            detail="Unable to process uploaded document"
        )


    finally:

        file.file.close()


# List uploaded documents

@app.get(
    "/documents",
    response_model=DocumentListResponse
)
def get_documents(

    session_id: str = Query(...)

):

    session_id = validate_session_id(
        session_id
    )

    with session_lock:

        documents = list_documents(
            session_id
        )

    return {

        "session_id": session_id,

        "total_documents": len(documents),

        "documents": documents
    }


# Remove selected document

@app.delete(
    "/documents/{document_id}",
    response_model=RemoveResponse
)
def delete_document(

    document_id: str,

    session_id: str = Query(...)

):

    session_id = validate_session_id(
        session_id
    )

    with session_lock:

        result = remove_document(

            document_id=document_id,

            session_id=session_id
        )

        if result["status"] == "not_found":

            raise HTTPException(
                status_code=404,
                detail="Document not found"
            )


        # Clear old conversation context

        conversation_sessions.pop(
            session_id,
            None
        )

    return result


# Remove all uploaded documents

@app.delete("/documents")
def delete_all_documents(

    session_id: str = Query(...)

):

    session_id = validate_session_id(
        session_id
    )

    with session_lock:

        result = clear_documents(
            session_id
        )


        # Clear conversation memory

        conversation_sessions.pop(
            session_id,
            None
        )

    return result


# Chat endpoint

@app.post(
    "/chat",
    response_model=ChatResponse
)
def chat(request: ChatRequest):

    question = request.question.strip()

    session_id = validate_session_id(
        request.session_id
    )

    if not question:

        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )

    try:

        with session_lock:

            # Create conversation history

            if session_id not in conversation_sessions:

                conversation_sessions[session_id] = []


            # Get current conversation

            chat_history = conversation_sessions[
                session_id
            ]


            # Generate dynamic RAG answer

            result = get_answer(

                question=question,

                chat_history=chat_history,

                session_id=session_id
            )


        # Return chatbot response

        return ChatResponse(

            session_id=session_id,

            question=question,

            standalone_question=result[
                "standalone_question"
            ],

            answer=result["answer"],

            sources=result["sources"],

            retrieved_chunks=result[
                "retrieved_chunks"
            ]
        )


    except Exception as error:

        print("Chat error:", error)

        raise HTTPException(
            status_code=500,
            detail="Unable to generate chatbot response"
        )


# Clear conversation memory

@app.post(
    "/clear",
    response_model=ClearResponse
)
def clear_conversation(request: ClearRequest):

    session_id = validate_session_id(
        request.session_id
    )

    with session_lock:

        conversation_sessions.pop(
            session_id,
            None
        )

    return ClearResponse(

        message=(
            "Conversation history cleared successfully"
        ),

        session_id=session_id
    )