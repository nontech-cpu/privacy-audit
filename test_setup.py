import os
from dotenv import load_dotenv

load_dotenv()

print("Testing setup....\n")


groq_key=os.getenv("GROQ_API_KEY")
langsmith_key=os.getenv("LANGCHAIN_API_KEY")

if groq_key:
    print("Groq API key loaded")
else:
    print("Groq API key MISSING - check your .env file")

if langsmith_key:
    print("LangSmith API key loaded")
else:
    print("LangSmith API key MISSING - check your .env file")

# Test 2 - LangChain
try:
    import langchain
    print(f"LangChain installed - version {langchain.__version__}")
except:
    print("LangChain NOT installed")


# Test 3 - LangGraph
try:
    import langgraph
    print("LangGraph installed - ready")
except:
    print("LangGraph NOT installed")


# Test 4 - FAISS
try:
    import faiss
    print("FAISS installed - vector database ready")
except:
    print("FAISS NOT installed")

# Test 5 - Sentence Transformers
try:
    from sentence_transformers import SentenceTransformer
    print("Sentence Transformers installed - HuggingFace embeddings ready")
except:
    print("Sentence Transformers NOT installed")

# Test 6 - Groq connection
try:
    from langchain_groq import ChatGroq
    llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0)
    response = llm.invoke("Say hello in one word")
    print(f"Groq LLM connected - test response: {response.content}")
except Exception as e:
    print(f"Groq connection failed: {e}")

print("\nSetup test complete!")