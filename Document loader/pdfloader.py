from langchain_community.document_loaders import PyPDFLoader

loader =PyPDFLoader("nimbus_incident_report.pdf")

documents = loader.load()

print("Number of documents:", len(documents))

print("\nContent:")
print(documents[0].page_content)

print("\nMetadata:")
print(documents[0].metadata)