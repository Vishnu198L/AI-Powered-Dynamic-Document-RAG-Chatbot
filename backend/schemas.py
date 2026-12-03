from pydantic import BaseModel, Field


# Chat request

class ChatRequest(BaseModel):

    question: str = Field(
        min_length=1,
        max_length=10000
    )

    session_id: str = Field(
        min_length=1,
        max_length=128
    )


# Chat response

class ChatResponse(BaseModel):

    session_id: str

    question: str

    standalone_question: str

    answer: str

    sources: list[str]

    retrieved_chunks: int


# Clear conversation request

class ClearRequest(BaseModel):

    session_id: str = Field(
        min_length=1,
        max_length=128
    )


# Clear conversation response

class ClearResponse(BaseModel):

    message: str

    session_id: str


# Upload response

class UploadResponse(BaseModel):

    status: str

    message: str

    document_id: str

    filename: str

    file_type: str | None = None

    total_documents: int | None = None

    total_chunks: int


# Document information

class DocumentInfo(BaseModel):

    document_id: str

    filename: str

    file_type: str

    total_chunks: int


# Document list response

class DocumentListResponse(BaseModel):

    session_id: str

    total_documents: int

    documents: list[DocumentInfo]


# Document removal response

class RemoveResponse(BaseModel):

    status: str

    message: str

    document_id: str

    deleted_chunks: int