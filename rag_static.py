from langchain_google_genai import (
    GoogleGenerativeAIEmbeddings,
    ChatGoogleGenerativeAI,
)

from langchain_chroma import Chroma

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from dotenv import load_dotenv
from pathlib import Path
import os


# Load environment variables

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env file")


# Combined ChromaDB path

DB_PATH = BASE_DIR / "VectorStore" / "combined_chroma_db"

if not DB_PATH.exists():
    raise FileNotFoundError("Combined ChromaDB not found")


# Load embedding model

embeddings = GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-001",
    google_api_key=api_key
)


# Load existing ChromaDB

vectorstore = Chroma(
    persist_directory=str(DB_PATH),
    embedding_function=embeddings
)


# Check stored chunks

stored_chunks = vectorstore.get()["ids"]

if not stored_chunks:
    raise ValueError("Combined ChromaDB is empty")

print("Combined ChromaDB loaded successfully!")
print("Total stored chunks:", len(stored_chunks))


# Create retriever

retriever = vectorstore.as_retriever(
    search_kwargs={"k": 3}
)


# Load Gemini LLM

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    google_api_key=api_key
)


# Question rewriting prompt

rewrite_prompt = ChatPromptTemplate.from_template("""
Given the conversation history and the latest user question,
rewrite the latest question into a standalone question.

If the question is already clear and independent,
return it unchanged.

Do not answer the question.
Return only the rewritten question.

Conversation history:
{chat_history}

Latest question:
{question}

Standalone question:
""")


# Question rewriting chain

rewrite_chain = (
    rewrite_prompt
    | llm
    | StrOutputParser()
)


# Answer generation prompt

prompt = ChatPromptTemplate.from_template("""
You are a helpful document-based AI assistant.

Answer the question using only the provided context.

Cite relevant source numbers in your answer,
such as [1] or [2].

If the answer is not available in the context,
say "I could not find the answer in the provided documents."

Do not invent information or source references.

Provide a clear and accurate answer.

Context:
{context}

Question:
{question}

Answer:
""")


# Format retrieved documents

def format_documents(documents):

    formatted_documents = []

    for i, document in enumerate(documents, start=1):

        formatted_documents.append(
            f"[{i}]\n{document.page_content}"
        )

    return "\n\n".join(formatted_documents)


# Extract document sources

def extract_sources(documents):

    sources = []

    for i, document in enumerate(documents, start=1):

        metadata = document.metadata

        source = Path(
            metadata.get("source", "Unknown")
        ).name

        source_info = f"[{i}] {source}"

        if metadata.get("page") is not None:

            source_info += (
                f" | Page: {metadata['page'] + 1}"
            )

        if metadata.get("row") is not None:

            source_info += (
                f" | Data row: {metadata['row'] + 1}"
            )

        sources.append(source_info)

    return sources


# Format conversation history

def format_chat_history(chat_history):

    history = []

    for message in chat_history[-10:]:

        history.append(
            f"User: {message['question']}"
        )

        history.append(
            f"Assistant: {message['answer']}"
        )

    return "\n".join(history)


# RAG generation chain

rag_chain = (
    prompt
    | llm
    | StrOutputParser()
)


# Generate answer with conversation memory

def get_answer(question, chat_history):

    # Rewrite follow-up question

    if chat_history:

        standalone_question = rewrite_chain.invoke({
            "chat_history": format_chat_history(chat_history),
            "question": question
        }).strip()

    else:

        standalone_question = question


    # Retrieve relevant documents

    documents = retriever.invoke(
        standalone_question
    )


    # Format retrieved documents

    context = format_documents(documents)


    # Generate answer

    answer = rag_chain.invoke({
        "context": context,
        "question": standalone_question
    })


    # Extract sources

    sources = extract_sources(documents)


    # Update conversation history

    chat_history.append({
        "question": question,
        "answer": answer
    })


    # Return final result

    return {
        "answer": answer,
        "sources": sources,
        "standalone_question": standalone_question
    }


# Terminal chatbot

if __name__ == "__main__":

    chat_history = []

    print("\n====================================")
    print("     MULTI-DOCUMENT RAG CHATBOT")
    print("====================================")

    print("\nAvailable documents:")
    print("1. Company Handbook (TXT)")
    print("2. Nimbus Incident Report (PDF)")
    print("3. Product Catalog (CSV)")

    print("\nConversation memory enabled!")

    print("\nCommands:")
    print("exit  - Close chatbot")
    print("clear - Clear conversation history")

    print("\nChatbot is ready!")


    while True:

        question = input("\nYou: ").strip()


        # Exit chatbot

        if question.lower() == "exit":

            print("\nChatbot closed.")
            break


        # Clear conversation history

        if question.lower() == "clear":

            chat_history.clear()

            print("\nConversation history cleared!")
            continue


        # Check empty input

        if not question:

            print("Please enter a question.")
            continue


        # Generate response

        try:

            result = get_answer(
                question,
                chat_history
            )

            print(
                "\nSearch Question:",
                result["standalone_question"]
            )

            print(
                "\nChatbot:",
                result["answer"]
            )

            print("\nRetrieved Sources:")

            for source in result["sources"]:

                print(source)

        except Exception as error:

            print("\nError:", error)