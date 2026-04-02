import os
import faiss
import pickle
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from rag.embeddings import get_embeddings

def ingest_documents():
    """
    Reads all PDFs from the data/ folder,
    splits them into chunks,
    converts to embeddings,
    and saves to FAISS vector database.
    Run this once to build the knowledge base.
    """

    # Step 1 - Load all PDFs from data/ folder
    print("Loading PDFs...")
    documents = []
    data_folder = "data"

    for filename in os.listdir(data_folder):
        if filename.endswith(".pdf"):
            filepath = os.path.join(data_folder, filename)
            loader = PyPDFLoader(filepath)
            docs = loader.load()
            documents.extend(docs)
            print(f"Loaded: {filename} - {len(docs)} pages")

    if not documents:
        print("No PDFs found in data/ folder!")
        return

    # Step 2 - Split documents into small chunks
    print("\nSplitting into chunks...")
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,      # each chunk = 500 characters
        chunk_overlap=50     # 50 characters overlap between chunks
    )
    chunks = splitter.split_documents(documents)
    print(f"Total chunks created: {len(chunks)}")

    # Step 3 - Create embeddings and save to FAISS
    print("\nCreating embeddings (this may take a few minutes)...")
    embeddings = get_embeddings()
    vectorstore = FAISS.from_documents(chunks, embeddings)

    # Step 4 - Save to disk
    vectorstore.save_local("faiss_index")
    print("\nKnowledge base saved to faiss_index/")
    print("Ingestion complete!")

if __name__ == "__main__":
    ingest_documents()