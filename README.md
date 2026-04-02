# 🔐 PrivacyAudit AI

An AI-powered personal data exposure detector built for Indian users.

## What It Does
- Checks if your email was in any data breaches
- Finds if your name/phone is publicly listed online
- Checks your social media footprint
- Generates a Privacy Score (like CIBIL for digital safety)
- Creates a personalised cleanup plan based on Indian privacy laws

## Tech Stack
- **LangChain** — RAG pipeline
- **LangGraph** — Multi-agent orchestration
- **Groq** — Free LLM (Llama 3.3 70B)
- **FAISS** — Vector database
- **HuggingFace** — Embeddings (all-MiniLM-L6-v2)
- **LangSmith** — LLM monitoring
- **Streamlit** — Frontend
- **DPDP Act 2023 + IT Act 2000** — Knowledge base

## Setup Instructions

### 1. Clone the repo
git clone https://github.com/yourusername/privacy-audit-ai.git
cd privacy-audit-ai

### 2. Create virtual environment
python -m venv venv
venv\Scripts\activate

### 3. Install dependencies
pip install -r requirements.txt

### 4. Create .env file
GROQ_API_KEY=your_groq_key_here
LANGCHAIN_API_KEY=your_langsmith_key_here
LANGCHAIN_TRACING_V2=true
LANGCHAIN_PROJECT=privacy-audit-ai

### 5. Build knowledge base
python -m rag.ingest

### 6. Run the app
streamlit run frontend/app.py

## Project Structure
privacy-audit-ai/
├── agents/
│   ├── orchestrator.py      # LangGraph multi-agent manager
│   ├── dark_web_agent.py    # Breach detection
│   ├── broker_agent.py      # Public listing scanner
│   ├── social_agent.py      # Social footprint checker
│   ├── risk_scorer.py       # Privacy score calculator
│   └── cleanup_agent.py     # AI cleanup plan generator
├── rag/
│   ├── ingest.py            # PDF ingestion pipeline
│   ├── retriever.py         # Knowledge base search
│   └── embeddings.py        # HuggingFace embeddings
├── frontend/
│   └── app.py               # Streamlit UI
├── data/                    # Privacy law PDFs
└── evaluation/              # LangSmith evaluations