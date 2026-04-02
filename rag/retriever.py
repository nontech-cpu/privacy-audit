from langchain_community.vectorstores import FAISS
from rag.embeddings import get_embeddings

def get_retriever():
    """
    Loads the saved FAISS knowledge base
    and returns a retriever object.
    The retriever is what the agents use to
    search through the documents.
    """

    # Load the saved FAISS index from disk
    embeddings = get_embeddings()
    vectorstore = FAISS.load_local(
        "faiss_index",
        embeddings,
        allow_dangerous_deserialization=True
    )

    # Return a retriever that fetches top 3 most relevant chunks
    retriever = vectorstore.as_retriever(
        search_kwargs={"k": 3}
    )
    return retriever


def search_knowledge_base(query):
    """
    Takes a question and returns the most
    relevant chunks from our documents.
    Example:
    query = "What is the DPDP Act?"
    returns = 3 most relevant paragraphs
    """
    retriever = get_retriever()
    results = retriever.invoke(query)

    context = ""
    for i, doc in enumerate(results):
        context += f"\nChunk {i+1}:\n{doc.page_content}\n"

    return context


if __name__ == "__main__":
    # Test the retriever
    query = "What are the penalties under DPDP Act?"
    print(f"Query: {query}\n")
    result = search_knowledge_base(query)
    print(result)