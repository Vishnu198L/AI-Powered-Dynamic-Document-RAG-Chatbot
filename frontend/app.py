import streamlit as st
import requests
import uuid
import os


# Backend configuration

API_URL = os.getenv(
    "API_URL",
    "http://127.0.0.1:8000"
).rstrip("/")

MAX_FILE_SIZE = 20 * 1024 * 1024


# Page configuration

st.set_page_config(
    page_title="Document AI",
    page_icon="🤖",
    layout="wide"
)


# Supported file formats

SUPPORTED_TYPES = [
    "pdf",
    "txt",
    "csv",
    "docx",
    "xlsx",
    "md"
]


# Initialize session

if "session_id" not in st.session_state:

    st.session_state.session_id = str(uuid.uuid4())


if "messages" not in st.session_state:

    st.session_state.messages = []


# Backend connection

def check_backend():

    try:

        response = requests.get(
            f"{API_URL}/health",
            timeout=5
        )

        return response.status_code == 200

    except requests.RequestException:

        return False


# Upload document

def upload_document(uploaded_file):

    if uploaded_file.size > MAX_FILE_SIZE:

        raise ValueError(
            "Maximum file size is 20 MB."
        )

    files = {
        "file": (
            uploaded_file.name,
            uploaded_file.getvalue(),
            uploaded_file.type
            or "application/octet-stream"
        )
    }

    data = {
        "session_id": st.session_state.session_id
    }

    response = requests.post(
        f"{API_URL}/upload",
        files=files,
        data=data,
        timeout=300
    )

    response.raise_for_status()

    return response.json()


# Get uploaded documents

def get_documents():

    response = requests.get(
        f"{API_URL}/documents",
        params={
            "session_id": st.session_state.session_id
        },
        timeout=15
    )

    response.raise_for_status()

    return response.json()["documents"]


# Remove selected document

def remove_document(document_id):

    response = requests.delete(
        f"{API_URL}/documents/{document_id}",
        params={
            "session_id": st.session_state.session_id
        },
        timeout=30
    )

    response.raise_for_status()

    return response.json()


# Remove all uploaded documents

def remove_all_documents():

    response = requests.delete(
        f"{API_URL}/documents",
        params={
            "session_id": st.session_state.session_id
        },
        timeout=30
    )

    response.raise_for_status()

    return response.json()


# Clear conversation memory

def clear_chat():

    response = requests.post(
        f"{API_URL}/clear",
        json={
            "session_id": st.session_state.session_id
        },
        timeout=30
    )

    response.raise_for_status()

    st.session_state.messages = []


# Start new conversation

def new_chat():

    remove_all_documents()

    st.session_state.session_id = str(uuid.uuid4())

    st.session_state.messages = []


# Send question to backend

def send_question(question):

    response = requests.post(
        f"{API_URL}/chat",
        json={
            "question": question,
            "session_id": st.session_state.session_id
        },
        timeout=120
    )

    response.raise_for_status()

    return response.json()


# Display document sources

def display_sources(sources):

    if sources:

        with st.expander("Retrieved Document Sources"):

            for source in sources:

                st.text(source)


# Display file icon

def get_file_icon(filename):

    extension = filename.split(".")[-1].lower()

    icons = {
        "pdf": "📕",
        "txt": "📄",
        "csv": "📊",
        "docx": "📝",
        "xlsx": "📗",
        "md": "📃"
    }

    return icons.get(extension, "📁")


# Backend status

backend_status = check_backend()


# Load current uploaded documents

documents = []

if backend_status:

    try:

        documents = get_documents()

    except requests.RequestException:

        st.error(
            "Unable to retrieve uploaded documents."
        )


# Sidebar

with st.sidebar:

    st.title("🤖 Document AI")

    st.caption(
        "AI-Powered Dynamic RAG Chatbot"
    )


    # New chat button

    if st.button(
        "＋ New Chat",
        use_container_width=True,
        disabled=not backend_status
    ):

        try:

            new_chat()

            st.rerun()

        except requests.RequestException:

            st.error("Unable to start a new chat.")


    st.divider()


    # Backend status

    if backend_status:

        st.success("Backend Connected")

    else:

        st.error("Backend Disconnected")


    st.divider()


    # Uploaded document list

    st.subheader("Uploaded Documents")

    if not documents:

        st.caption("No documents uploaded")


    else:

        st.caption(
            f"{len(documents)} document(s) available"
        )

        for document in documents:

            col1, col2 = st.columns([5, 1])

            filename = document["filename"]

            icon = get_file_icon(filename)

            with col1:

                st.text(f"{icon} {filename}")

                st.caption(
                    f"Chunks: {document['total_chunks']}"
                )


            with col2:

                if st.button(
                    "✕",
                    key=f"remove_{document['document_id']}",
                    help="Remove document"
                ):

                    try:

                        remove_document(
                            document["document_id"]
                        )

                        st.session_state.messages = []

                        st.rerun()

                    except requests.RequestException:

                        st.error(
                            "Unable to remove document."
                        )


    st.divider()


    # Conversation controls

    if st.button(
        "🗑️ Clear Chat",
        use_container_width=True,
        disabled=not backend_status
    ):

        try:

            clear_chat()

            st.rerun()

        except requests.RequestException:

            st.error("Unable to clear chat.")


    # Remove all documents

    if st.button(
        "Remove All Documents",
        use_container_width=True,
        disabled=not backend_status or not documents
    ):

        try:

            remove_all_documents()

            st.session_state.messages = []

            st.rerun()

        except requests.RequestException:

            st.error("Unable to remove documents.")


    st.divider()


    # Supported file formats

    st.subheader("Supported Files")

    st.markdown("""
    - PDF
    - TXT
    - CSV
    - Word
    - Excel
    - Markdown
    """)

    st.caption(
        "Maximum file size: 20 MB per document"
    )


# Main heading

st.title("Document AI")

st.caption(
    "Upload documents, ask questions and explore information."
)


# Welcome screen

if not st.session_state.messages:

    st.markdown("## How can I help you today?")

    if not documents:

        st.info(
            "Attach a document using the attachment "
            "button in the chat input and submit it "
            "to get started."
        )

    else:

        st.success(
            "Your documents are ready. "
            "Ask a question to get started."
        )


    with st.expander("Example Questions"):

        st.markdown("""
        - Summarize this document.
        - Explain the main concepts.
        - What are the important points?
        - Explain this in simple English.
        - Generate interview questions from this document.
        - What information is available in this file?
        """)


# Display previous messages

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


        # Display attached files

        for filename in message.get("files", []):

            st.caption(
                f"📎 {filename}"
            )


        # Display sources

        if message["role"] == "assistant":

            display_sources(
                message.get("sources", [])
            )

            standalone_question = message.get(
                "standalone_question"
            )

            if standalone_question:

                with st.expander("Search Question"):

                    st.write(standalone_question)


# Chat input with attachment support

submission = st.chat_input(

    "Ask anything about your documents...",

    accept_file="multiple",

    file_type=SUPPORTED_TYPES,

    max_chars=10000,

    disabled=not backend_status
)


# Process submitted files and question

if submission:

    question = submission.text.strip()

    uploaded_files = submission.files

    successful_files = []

    upload_messages = []

    upload_failed = False


    # Process uploaded documents

    if uploaded_files:

        with st.spinner(
            "Processing documents and generating embeddings..."
        ):

            for uploaded_file in uploaded_files:

                try:

                    result = upload_document(
                        uploaded_file
                    )

                    if result["status"] == "success":

                        successful_files.append(
                            uploaded_file.name
                        )

                        upload_messages.append(
                            f"✅ {uploaded_file.name} "
                            f"indexed successfully "
                            f"({result['total_chunks']} chunks)."
                        )


                    elif result["status"] == "duplicate":

                        successful_files.append(
                            uploaded_file.name
                        )

                        upload_messages.append(
                            f"ℹ️ {uploaded_file.name} "
                            "is already uploaded."
                        )


                except Exception as error:

                    upload_failed = True

                    upload_messages.append(
                        f"❌ {uploaded_file.name}: {error}"
                    )


    # Store user message

    if question or uploaded_files:

        st.session_state.messages.append({

            "role": "user",

            "content": question or "Uploaded documents",

            "files": [
                file.name
                for file in uploaded_files
            ]
        })


    # Store upload status

    if upload_messages:

        st.session_state.messages.append({

            "role": "assistant",

            "content": "\n\n".join(upload_messages),

            "sources": []
        })


    # Generate response for user question

    if question and not upload_failed:

        with st.spinner(
            "Searching documents and generating answer..."
        ):

            try:

                result = send_question(question)

                standalone_question = result.get(
                    "standalone_question",
                    question
                )

                st.session_state.messages.append({

                    "role": "assistant",

                    "content": result["answer"],

                    "sources": result.get(
                        "sources",
                        []
                    ),

                    "standalone_question": (
                        standalone_question
                        if standalone_question != question
                        else None
                    )
                })


            except requests.exceptions.Timeout:

                st.session_state.messages.append({

                    "role": "assistant",

                    "content": (
                        "The request timed out. "
                        "Please try again."
                    ),

                    "sources": []
                })


            except Exception as error:

                st.session_state.messages.append({

                    "role": "assistant",

                    "content": (
                        f"Unable to generate answer: {error}"
                    ),

                    "sources": []
                })


    elif question and upload_failed:

        st.session_state.messages.append({

            "role": "assistant",

            "content": (
                "One or more attachments failed to upload. "
                "Please check the upload results before "
                "submitting your question again."
            ),

            "sources": []
        })


    # Upload-only response

    elif uploaded_files and successful_files:

        st.session_state.messages.append({

            "role": "assistant",

            "content": (
                "Your uploaded documents are ready. "
                "You can now ask questions about them."
            ),

            "sources": []
        })


    # Refresh interface

    st.rerun()