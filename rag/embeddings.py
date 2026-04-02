from langchain_huggingface import HuggingFaceEmbeddings

def get_embeddings():
    """
    
    Loads the HuggingFace embedding model locally.
    No API key needed - runs on your laptop.
    This model converts text into numbers (vectors)
    so we can search through documents later.
    """
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings":True}

    )
    return embeddings