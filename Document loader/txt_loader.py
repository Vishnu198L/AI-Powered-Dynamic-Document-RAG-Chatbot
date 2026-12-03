from langchain_community.document_loaders import TextLoader

loader = TextLoader("company_handbook.txt")

documents = loader.load()

print("Number of documents:", len(documents))
print(documents[0].page_content)
print(documents[0].metadata)