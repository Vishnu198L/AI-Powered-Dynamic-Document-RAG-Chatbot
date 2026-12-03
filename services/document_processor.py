from pathlib import Path

import pandas as pd

from docx import Document as WordDocument

from langchain_core.documents import Document

from langchain_community.document_loaders import (
    TextLoader,
    PyPDFLoader,
    CSVLoader
)

from langchain_text_splitters import (
    RecursiveCharacterTextSplitter
)


# Supported file extensions

SUPPORTED_EXTENSIONS = {
    ".pdf",
    ".txt",
    ".csv",
    ".docx",
    ".xlsx",
    ".md"
}


# Load PDF document

def load_pdf(file_path):

    loader = PyPDFLoader(str(file_path))

    return loader.load()


# Load TXT and Markdown documents

def load_text(file_path):

    loader = TextLoader(
        str(file_path),
        encoding="utf-8",
        autodetect_encoding=True
    )

    return loader.load()


# Load CSV document

def load_csv(file_path):

    loader = CSVLoader(
        file_path=str(file_path),
        encoding="utf-8",
        autodetect_encoding=True
    )

    return loader.load()


# Load Word document

def load_word(file_path):

    word_document = WordDocument(str(file_path))

    content = []

    # Extract paragraphs

    for paragraph in word_document.paragraphs:

        if paragraph.text.strip():

            content.append(paragraph.text)

    # Extract tables

    for table in word_document.tables:

        for row in table.rows:

            row_text = " | ".join(
                cell.text for cell in row.cells
            )

            content.append(row_text)

    text = "\n".join(content)

    return [
        Document(
            page_content=text,
            metadata={
                "source": file_path.name
            }
        )
    ]


# Load Excel document

def load_excel(file_path):

    excel_data = pd.read_excel(
        file_path,
        sheet_name=None,
        engine="openpyxl"
    )

    documents = []

    for sheet_name, dataframe in excel_data.items():

        dataframe = dataframe.fillna("")

        for index, row in dataframe.iterrows():

            row_content = []

            for column in dataframe.columns:

                row_content.append(
                    f"{column}: {row[column]}"
                )

            text = "\n".join(row_content)

            documents.append(
                Document(
                    page_content=text,
                    metadata={
                        "source": file_path.name,
                        "sheet": sheet_name,
                        "row": int(index)
                    }
                )
            )

    return documents


# Automatically identify document type

def load_document(file_path):

    file_path = Path(file_path)

    if not file_path.is_file():

        raise FileNotFoundError(
            f"File not found: {file_path.name}"
        )

    extension = file_path.suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:

        raise ValueError(
            f"Unsupported file type: {extension}"
        )

    # Select appropriate document loader

    if extension == ".pdf":

        documents = load_pdf(file_path)

    elif extension in [".txt", ".md"]:

        documents = load_text(file_path)

    elif extension == ".csv":

        documents = load_csv(file_path)

    elif extension == ".docx":

        documents = load_word(file_path)

    elif extension == ".xlsx":

        documents = load_excel(file_path)


    # Remove empty documents

    documents = [
        document
        for document in documents
        if document.page_content.strip()
    ]

    if not documents:

        raise ValueError(
            "No readable text found in the document."
        )


    # Add document metadata

    for document in documents:

        document.metadata["source"] = file_path.name

        document.metadata["file_type"] = extension

    return documents


# Split documents into chunks

def split_documents(documents):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=150
    )

    chunks = splitter.split_documents(documents)

    # Add chunk metadata

    for index, chunk in enumerate(chunks):

        chunk.metadata["chunk_id"] = index + 1

    return chunks


# Complete document processing function

def process_document(file_path):

    documents = load_document(file_path)

    chunks = split_documents(documents)

    if not chunks:

        raise ValueError(
            "Unable to create document chunks."
        )

    return {
        "filename": Path(file_path).name,
        "file_type": Path(file_path).suffix.lower(),
        "total_documents": len(documents),
        "total_chunks": len(chunks),
        "chunks": chunks
    }


# Test document processor

if __name__ == "__main__":

    BASE_DIR = Path(__file__).resolve().parent.parent

    test_file = (
        BASE_DIR
        / "Document loader"
        / "company_handbook.txt"
    )

    try:

        result = process_document(test_file)

        print("\n================================")
        print("     DOCUMENT PROCESSING")
        print("================================")

        print("\nFilename:", result["filename"])

        print("File type:", result["file_type"])

        print("Total documents:", result["total_documents"])

        print("Total chunks:", result["total_chunks"])

        print("\nDocument processing successful!")


        # Display first chunk

        print("\nFirst Chunk:")

        print(result["chunks"][0].page_content)


        # Display metadata

        print("\nMetadata:")

        print(result["chunks"][0].metadata)

    except Exception as error:

        print("\nError:", error)