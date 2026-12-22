
# Cognify – AI-Powered Document Q&A Backend

The backend for Cognify, an AI-powered document question-answering platform built with Python and FastAPI. It implements Retrieval-Augmented Generation (RAG) to process PDF documents, retrieve relevant information through semantic search, and generate context-aware answers with source citations.

## Features

- PDF document upload and processing
- Automatic text extraction and chunking
- HuggingFace-based embedding generation
- Vector storage using PostgreSQL and PGVector
- Semantic similarity search
- Retrieval-Augmented Generation (RAG) pipeline
- Context-aware responses using Groq LLM
- Source citations with document chunks
- Document listing and deletion
- RESTful APIs with FastAPI

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Backend development |
| FastAPI | REST API framework |
| SQLAlchemy | Database ORM |
| LangChain | RAG pipeline and integrations |
| HuggingFace | Text embedding generation |
| Sentence Transformers | Embedding model |
| Supabase PostgreSQL | Relational database |
| PGVector | Vector storage and similarity search |
| Groq | LLM inference |
| PyPDF | PDF text extraction |

## Architecture

### Document Ingestion

1. Upload a PDF document.
2. Extract text from the PDF.
3. Split extracted text into smaller chunks.
4. Generate embeddings using HuggingFace.
5. Store document information, chunks, and embeddings in PostgreSQL with PGVector.

### Question Answering

1. Receive a user's question.
2. Generate an embedding for the question.
3. Retrieve relevant chunks using PGVector similarity search.
4. Pass the retrieved context and question to the Groq LLM.
5. Generate a context-aware response.
6. Return the answer with relevant source citations.

## Project Structure

```text
backend/
├── app/
│   ├── models/
│   │   ├── document.py
│   │   └── document_chunk.py
│   │
│   ├── services/
│   │   ├── chunking_service.py
│   │   ├── embedding_service.py
│   │   ├── llm_service.py
│   │   ├── pdf_service.py
│   │   └── search_service.py
│   │
│   ├── database.py
│   └── main.py
│
├── uploads/
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Environment Variables

Create a `.env` file in the backend root directory.

Configure the required credentials:

```env
GROQ_API_KEY=your_groq_api_key
DATABASE_URL=your_database_connection_url
```

Never commit actual credentials or environment files to GitHub.

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_BACKEND_REPOSITORY_URL
cd cognify-ai-document-qa-backend
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create `.env` and add your Groq API key and database connection URL.

### 6. Run the application

```bash
python -m uvicorn app.main:app --reload
```

The backend will run at:

http://127.0.0.1:8000

Interactive API documentation:

http://127.0.0.1:8000/docs

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/documents/upload` | Upload and process a PDF |
| GET | `/documents` | Retrieve uploaded documents |
| DELETE | `/documents/{document_id}` | Delete a document and its chunks |
| POST | `/ask` | Ask questions about documents |

## Embedding Model

The project uses:

`sentence-transformers/all-MiniLM-L6-v2`

The model generates 384-dimensional embeddings for document chunks and user queries.

## Frontend

The Cognify frontend is built using React, TypeScript, and Tailwind CSS.

Frontend Repository: YOUR_FRONTEND_REPOSITORY_URL

## Author

Manish Kumar
