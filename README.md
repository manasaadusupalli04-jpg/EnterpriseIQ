# EnterpriseIQ
### AI-Powered Enterprise Knowledge Management & Document Intelligence

EnterpriseIQ is an AI-powered knowledge management platform that allows users to upload enterprise documents and interact with their content through an intelligent question-answering assistant.

It uses Retrieval-Augmented Generation (RAG) to retrieve relevant information from uploaded documents and generate context-aware answers.

---

## Overview

EnterpriseIQ combines document processing, semantic search, vector storage and local LLM inference into one platform.

Instead of manually searching through multiple company documents, users can ask questions in natural language and receive answers grounded in their uploaded knowledge base.

## Key Features

- **Document Management:** Upload and manage PDF, DOCX and TXT files.
- **Document Processing:** Extract and prepare document content for retrieval.
- **Semantic Search:** Retrieve relevant document content using embeddings.
- **AI-Powered Assistant:** Ask natural-language questions about enterprise documents.
- **Source References:** Display supporting document sources with answers.
- **Vector Database:** Store and retrieve document embeddings using ChromaDB.
- **Local AI Inference:** Generate responses using Ollama.
- **Celebration Themes:** Calendar-based visual themes across the application.
- **Automated Testing:** Backend functionality covered by pytest tests.

## Architecture

```text
             ENTERPRISEIQ
                   |
          React Frontend
                   |
             FastAPI Backend
                   |
          Document Processing
                   |
          Text Extraction
                   |
           Text Chunking
                   |
             Embeddings
                   |
              ChromaDB
                   |
          Semantic Retrieval
                   |
           Ollama LLM
                   |
          Generated Answer
                   |
          React Interface
```

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React, Vite, JavaScript |
| Backend | Python, FastAPI |
| AI / LLM | Ollama, Llama 3.2 |
| Embeddings | Nomic Embed Text |
| Vector Database | ChromaDB |
| API Communication | REST API |
| Testing | Pytest |
| Version Control | Git, GitHub |

## Project Structure

```text
EnterpriseIQ/
│
├── backend/
│   ├── api/
│   ├── core/
│   ├── database/
│   ├── models/
│   ├── rag/
│   └── services/
│
├── frontend/
│   ├── public/
│   └── src/
│       ├── components/
│       ├── hooks/
│       └── utils/
│
├── tests/
│
├── data/
│
├── .env.example
├── .gitignore
├── requirements.txt
├── run.py
└── README.md
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/manasaadusupalli04-jpg/EnterpriseIQ.git
cd EnterpriseIQ
```

### 2. Set up the Python environment

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 3. Configure environment variables

```powershell
Copy-Item .env.example .env
```

Update `.env` if you need to change the default configuration.

### 4. Set up Ollama

Install Ollama and pull the required models:

```bash
ollama pull llama3.2:3b
ollama pull nomic-embed-text
```

Make sure the Ollama service is running.

### 5. Start the backend

From the project root:

```bash
python run.py
```

### 6. Start the frontend

Open another terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open the local URL displayed by Vite in your browser.

## Testing

Run the backend test suite from the project root:

```bash
pytest -v
```

## Configuration

EnterpriseIQ uses environment variables for its application configuration.

Important settings include:

- `AI_PROVIDER` – AI provider selection.
- `OLLAMA_BASE_URL` – Ollama service URL.
- `OLLAMA_MODEL` – Language model.
- `EMBEDDING_MODEL` – Embedding model.
- `CHROMA_PERSIST_DIRECTORY` – Vector database storage path.
- `COLLECTION_NAME` – ChromaDB collection name.

See `.env.example` for the configuration template.

## Future Improvements

- Advanced document analytics.
- Multi-user authentication and role-based access.
- Improved retrieval relevance and response evaluation.
- Enterprise document access controls.
- Cloud deployment and scalable storage.

## Author

**Manasa Adusupalli**

Computer Science Engineering | Artificial Intelligence

GitHub: [@manasaadusupalli04-jpg](https://github.com/manasaadusupalli04-jpg)

---

*EnterpriseIQ — Turning enterprise documents into accessible knowledge.*
