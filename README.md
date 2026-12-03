# AI-Powered Dynamic Document RAG Chatbot

## Project Overview

The AI-Powered Dynamic Document RAG Chatbot is an intelligent document-based question-answering system built using Retrieval-Augmented Generation (RAG), LangChain, Google Gemini, ChromaDB, FastAPI, and Streamlit.

The application allows users to upload their own documents through a ChatGPT-style attachment interface and ask questions based on the uploaded content.

The system automatically performs document loading, text extraction, text splitting, embedding generation, vector storage, semantic search, and answer generation with source references.

Unlike traditional static document chatbots, this application supports dynamic document uploading without requiring predefined documents.

---

## Key Features

- ChatGPT-style interactive chatbot interface
- Dynamic document uploading
- Single and multiple document attachments
- Automatic document type detection
- Automatic text extraction and preprocessing
- Text splitting and chunking
- Gemini embedding generation
- ChromaDB vector storage
- Semantic similarity search
- Retrieval-Augmented Generation (RAG)
- Conversation memory
- Context-aware question answering
- Source citations
- Duplicate document detection using SHA-256 hashing
- Session-specific document storage
- Dynamic uploaded documents sidebar
- Individual document removal
- Remove all documents functionality
- Clear Chat and New Chat functionality
- FastAPI REST API integration
- Interactive Swagger API documentation

---

## Supported Document Formats

| Document Type | Extension |
|---------------|-----------|
| PDF | .pdf |
| Text | .txt |
| CSV | .csv |
| Microsoft Word | .docx |
| Microsoft Excel | .xlsx |
| Markdown | .md |

Maximum supported file size: 20 MB per document.

---

## Technologies Used

| Technology | Purpose |
|------------|---------|
| Python | Programming language |
| LangChain | RAG application development |
| Google Gemini | Large Language Model |
| Gemini Embeddings | Text embedding generation |
| ChromaDB | Vector database |
| FastAPI | Backend API development |
| Streamlit | Frontend chatbot interface |
| Pydantic | Request and response validation |
| PyPDF | PDF document processing |
| Pandas | CSV and Excel processing |
| Python-docx | Word document processing |
| OpenPyXL | Excel document processing |
| Requests | Frontend and backend communication |
| Python-dotenv | Environment variable management |
| Git | Version control |
| GitHub | Source code repository |

---

## System Architecture

```mermaid
flowchart TD
    A[User] --> B[Streamlit Frontend]
    B --> C[FastAPI Backend]
    C --> D[Document Processor]
    D --> E[Text Extraction]
    E --> F[Text Splitting]
    F --> G[Gemini Embeddings]
    G --> H[(ChromaDB)]
    C --> I[RAG Engine]
    I --> J[Question Rewriting]
    J --> K[Similarity Search]
    H --> K
    K --> L[Retrieved Context]
    L --> M[Gemini LLM]
    M --> N[Answer Generation]
    N --> O[Source Citations]
    O --> C
    C --> B
```

---

## Project Workflow

1. User uploads one or multiple documents.
2. FastAPI receives and validates the uploaded files.
3. The document processor automatically detects the file type.
4. Text is extracted from the uploaded documents.
5. Extracted text is divided into smaller chunks.
6. Gemini generates embeddings for each text chunk.
7. Embeddings and metadata are stored in ChromaDB.
8. The user enters a question through the Streamlit interface.
9. Conversation history is used to understand follow-up questions.
10. Relevant document chunks are retrieved using similarity search.
11. Gemini generates an answer using the retrieved context.
12. The chatbot displays the answer along with source references.

---

## RAG Configuration

| Parameter | Configuration |
|-----------|---------------|
| Chunk Size | 1000 characters |
| Chunk Overlap | 150 characters |
| Text Splitter | RecursiveCharacterTextSplitter |
| Embedding Model | gemini-embedding-001 |
| LLM | gemini-3.5-flash-lite |
| Vector Database | ChromaDB |
| Retrieval Method | Similarity Search |
| Retrieved Chunks | Up to 5 |
| Conversation History | Last 10 question-answer pairs |
| Duplicate Detection | SHA-256 |
| Maximum File Size | 20 MB |

---

## Project Structure

```text
AI-Powered-Dynamic-Document-RAG-Chatbot/
│
├── backend/
│   ├── __init__.py
│   ├── main.py
│   └── schemas.py
│
├── frontend/
│   └── app.py
│
├── services/
│   ├── __init__.py
│   ├── document_processor.py
│   └── vector_manager.py
│
├── Document loader/
│   ├── company_handbook.txt
│   ├── nimbus_incident_report.pdf
│   ├── product_catalog.csv
│   ├── csv_loader.py
│   ├── pdfloader.py
│   └── txt_loader.py
│
├── VectorStore/
│   ├── Chromadb.py
│   ├── FAISS.py
│   ├── combined_vectorstore.py
│   └── session_databases/
│
├── evaluation/
│   ├── evaluate_rag.py
│   └── test_questions.csv
│
├── reports/
│   └── evaluation_results.csv
│
├── uploads/
│
├── embeddings.py
├── text_spliter.py
├── rag.py
├── rag_static.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

Note: Generated vector databases, temporary uploads, virtual environments, and API keys are excluded from the GitHub repository. Sample documents are optional and should only be included if they are safe to share publicly.

---

## Installation and Setup

### 1. Prerequisites

- Python 3.11
- Git
- Google Gemini API Key
- Internet Connection
- Visual Studio Code (optional)

### 2. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/AI-Powered-Dynamic-Document-RAG-Chatbot.git
```

Navigate to the project directory:

```bash
cd AI-Powered-Dynamic-Document-RAG-Chatbot
```

Replace YOUR_USERNAME with your actual GitHub username.

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Linux or macOS:

```bash
source venv/bin/activate
```

### 5. Install Required Libraries

```bash
python -m pip install --upgrade pip
```

```bash
pip install -r requirements.txt
```

The requirements must include a Streamlit version that supports file attachments in st.chat_input().

---

## Gemini API Key Configuration

Create a `.env` file in the root directory of the project.

Add your Gemini API key:

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

You can generate a Gemini API key from Google AI Studio:

https://aistudio.google.com/apikey

Never upload your actual `.env` file or API key to GitHub.

---

## Running the Application

The application consists of two components:

- FastAPI Backend
- Streamlit Frontend

Open two separate terminals in Visual Studio Code.

### Terminal 1: Start FastAPI Backend

Activate the virtual environment:

```powershell
.\venv\Scripts\Activate.ps1
```

Run the backend:

```bash
python -m uvicorn backend.main:app --reload
```

Backend URL:

http://127.0.0.1:8000

Swagger API Documentation:

http://127.0.0.1:8000/docs

Health Check:

http://127.0.0.1:8000/health

### Terminal 2: Start Streamlit Frontend

Activate the virtual environment:

```powershell
.\venv\Scripts\Activate.ps1
```

Run the Streamlit application:

```bash
streamlit run frontend/app.py
```

Frontend URL:

http://localhost:8501

---

## How to Use the Chatbot

1. Start the FastAPI backend.
2. Start the Streamlit frontend.
3. Verify the Backend Connected status.
4. Click the attachment button in the chat input.
5. Select one or multiple supported documents.
6. Submit the uploaded documents.
7. Wait for automatic document processing and embedding generation.
8. Verify the uploaded documents in the sidebar.
9. Enter a question related to the uploaded documents.
10. View the generated answer and retrieved document sources.

---

## Example Questions

### Resume Document

- What are the technical skills mentioned in this resume?
- What projects has the candidate completed?
- Generate a self-introduction based on this resume.

### Company Handbook

- What is the remote work policy?
- When are performance reviews conducted?
- What is the parental leave policy?

### Incident Report

- What incidents are mentioned in the document?
- What was the root cause of incident INC-2026-027?
- Which region was affected?
- What preventive measures are mentioned?

### Product Catalog

- What products are available?
- What are the product prices mentioned in the document?
- Explain the features of a particular product.

### General Document Questions

- Summarize this document.
- Explain the main concepts.
- What are the important points?
- Explain this document in simple English.
- Generate interview questions based on this document.

---

## FastAPI Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | / | Application information |
| GET | /health | Backend health status |
| POST | /upload | Upload and index documents |
| GET | /documents | Retrieve uploaded document list |
| DELETE | /documents/{document_id} | Remove selected document |
| DELETE | /documents | Remove all session documents |
| POST | /chat | Generate chatbot response |
| POST | /clear | Clear conversation history |

---

## Example API Request

POST `/chat`

Upload a relevant document using the same session ID before sending the question.

```json
{
  "question": "When are performance reviews conducted?",
  "session_id": "demo_session_001"
}
```

### Example API Response

```json
{
  "session_id": "demo_session_001",
  "question": "When are performance reviews conducted?",
  "standalone_question": "When are performance reviews conducted?",
  "answer": "Performance reviews occur twice yearly, in June and December. [1]",
  "sources": [
    "[1] company_handbook.txt | Chunk: 4"
  ],
  "retrieved_chunks": 4
}
```

The response above is illustrative. Actual answers and source references depend on the uploaded documents.

---

## Dynamic Document Processing

The application automatically processes uploaded documents based on their file extensions.

### Document Processing Steps

- File type detection
- File validation
- Text extraction
- Empty content removal
- Metadata generation
- Text splitting
- Embedding generation
- Vector indexing

The extracted metadata includes document name, file type, document ID, chunk ID, session ID, and page, sheet or row information where available.

---

## Vector Database

ChromaDB is used to store document embeddings and associated metadata.

Each user session has a separate vector collection.

### Vector Database Features

- Dynamic document indexing
- Session-specific collections
- Semantic similarity search
- Duplicate document detection
- Metadata storage
- Individual document deletion
- Bulk document deletion
- Persistent local vector storage

---

## Conversation Memory

The chatbot supports conversation memory to understand follow-up questions.

Recent conversation history is used to rewrite follow-up questions into standalone questions before retrieving relevant document chunks.

Conversation history is stored in backend memory and is cleared when the backend restarts.

---

## Document Management

| Functionality | Description |
|---------------|-------------|
| Upload Document | Upload and process new documents |
| List Documents | Display uploaded documents |
| Remove Document | Remove a selected document and its indexed chunks |
| Remove All Documents | Remove all indexed documents in a session |
| Clear Chat | Clear conversation history while retaining documents |
| New Chat | Remove previous session documents and start a new session |

---

## Testing and Evaluation

The dynamic vector manager has been tested using a sample company handbook.

### Verified Vector Manager Results

- Indexed documents: 1
- Total stored chunks: 4
- Retrieved chunks during test search: 3
- Duplicate document detection: Successful
- Document metadata storage: Successful
- Similarity search: Successful

### Evaluation Criteria

- Document processing
- Retrieval relevance
- Answer correctness
- Source citation accuracy
- Conversation memory
- Duplicate document detection
- Session isolation
- Document removal
- Response time
- Handling unrelated questions

The final dynamic RAG evaluation is pending. Previous static RAG evaluation results are not considered the accuracy of the upgraded dynamic chatbot.

---

## Applications

- Intelligent document question answering
- Educational learning assistants
- Resume analysis
- Company policy assistants
- Research document analysis
- Technical documentation assistants
- Product catalog exploration
- Business report analysis
- Knowledge management systems
- Interview preparation assistants

---

## Limitations

- Requires an internet connection and a valid Gemini API key.
- API usage limits may affect chatbot responses.
- Scanned PDFs and images are not currently supported.
- Retrieval is limited to a small number of relevant document chunks.
- Complete document summaries may require additional processing.
- Large documents may require longer processing times.
- Generated answers and citations should be verified against source documents.
- Conversation history is not permanently stored.
- User authentication and authorization are not implemented.
- Uploaded document content is processed through the Gemini API.
- The application is designed as a local demonstration rather than a production-ready multi-user service.

---

## Future Enhancements

- OCR support for scanned PDFs and images
- Advanced document summarization
- Hybrid search and reranking
- Improved retrieval accuracy
- Automatic citation validation
- User authentication and authorization
- Persistent conversation history
- Advanced spreadsheet analysis
- Document comparison functionality
- Automatic evaluation framework
- Multilingual document support
- Automatic storage cleanup
- Cloud deployment

---

## Conclusion

The AI-Powered Dynamic Document RAG Chatbot demonstrates the practical implementation of Retrieval-Augmented Generation, large language models, vector databases, document processing, semantic search, and full-stack AI application development.

By integrating LangChain, Google Gemini, ChromaDB, FastAPI, and Streamlit, the application provides a flexible and interactive platform for retrieving information from user-uploaded documents.

---

## Author

**Vishnu S J**

B.Tech - Information Technology

Data Science | Machine Learning | Generative AI

---

## Acknowledgements

- Google Gemini
- LangChain
- ChromaDB
- FastAPI
- Streamlit
- Python Open Source Community