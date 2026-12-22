
import os

from fastapi import FastAPI, Depends, HTTPException, UploadFile, File
from sqlalchemy import text
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field

from app.database import engine, Base, get_db
from app.models.document import Document
from app.models.document_chunk import DocumentChunk

from app.services.pdf_service import extract_text
from app.services.chunking_service import split_text_into_chunks
from app.services.embedding_service import generate_embedding
from app.services.search_service import search_similar_chunks
from app.services.llm_service import generate_answer
from fastapi.middleware.cors import CORSMiddleware

UPLOAD_DIR = "uploads"

os.makedirs(UPLOAD_DIR, exist_ok=True)


# Create FastAPI application
app = FastAPI(
    title="Cognify API",
    description="AI-powered Document Intelligence Platform",
    version="1.0.0"
)


# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://cognify-ai-powered-document-q-a-rag-psi.vercel.app"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request schema
class SearchRequest(BaseModel):
    question: str = Field(..., min_length=1)
    limit: int = Field(default=5, ge=1, le=20)


# Create database tables
Base.metadata.create_all(bind=engine)


# --------------------------------------------------
# HOME API
# --------------------------------------------------

@app.get("/")
def home():
    return {
        "message": "Welcome to Cognify API",
        "status": "running"
    }


# --------------------------------------------------
# HEALTH CHECK API
# --------------------------------------------------

@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


# --------------------------------------------------
# DATABASE TEST API
# --------------------------------------------------

@app.get("/db-test")
def test_database():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "message": "Database connected successfully!"
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# --------------------------------------------------
# DOCUMENT UPLOAD API
# --------------------------------------------------

@app.post("/documents/upload", status_code=201)
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    try:
        filename = os.path.basename(file.filename)
        file_type = filename.split(".")[-1].lower()

        # Validate file type
        if file_type not in ["pdf", "txt", "docx"]:
            raise HTTPException(
                status_code=400,
                detail="Only PDF, TXT and DOCX files are allowed"
            )

        # Check whether document already exists
        existing_document = db.query(Document).filter(
            Document.filename == filename
        ).first()

        if existing_document:
            file_path = existing_document.file_path
            document = existing_document
            message = "Document updated successfully"

        else:
            file_path = os.path.join(UPLOAD_DIR, filename)

            document = Document(
                filename=filename,
                file_type=file_type,
                file_path=file_path
            )

            db.add(document)
            message = "Document uploaded successfully"

        # Read and save uploaded file
        file_content = await file.read()

        with open(file_path, "wb") as buffer:
            buffer.write(file_content)

        # Extract document text
        extracted_text = extract_text(file_path, file_type)

        if not extracted_text.strip():
            raise HTTPException(
                status_code=400,
                detail="No readable text found in document"
            )

        # Split text into chunks
        chunks = split_text_into_chunks(extracted_text)

        if not chunks:
            raise HTTPException(
                status_code=400,
                detail="No chunks generated from document"
            )

        # Generate document ID
        db.flush()

        # Delete old chunks when updating
        if existing_document:
            db.query(DocumentChunk).filter(
                DocumentChunk.document_id == document.id
            ).delete(synchronize_session=False)

        # Generate embeddings and save chunks
        for chunk in chunks:

            embedding = generate_embedding(chunk)

            document_chunk = DocumentChunk(
                document_id=document.id,
                content=chunk,
                embedding=embedding
            )

            db.add(document_chunk)

        # Commit document and chunks
        db.commit()
        db.refresh(document)

        return {
            "message": message,
            "id": document.id,
            "filename": document.filename,
            "file_type": document.file_type,
            "total_chunks": len(chunks),
            "extracted_text": extracted_text
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception as e:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

    finally:
        await file.close()



# --------------------------------------------------
# GET ALL DOCUMENTS API
# --------------------------------------------------

@app.get("/documents")
def get_documents(db: Session = Depends(get_db)):
    try:
        documents = db.query(Document).order_by(
            Document.id.desc()
        ).all()

        return [
            {
                "id": document.id,
                "filename": document.filename,
                "file_type": document.file_type,
            }
            for document in documents
        ]

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch documents: {str(e)}"
        )


# --------------------------------------------------
# DELETE DOCUMENT API
# --------------------------------------------------

@app.delete("/documents/{document_id}")
def delete_document(
    document_id: int,
    db: Session = Depends(get_db)
):
    try:
        # Step 1: Find document
        document = db.query(Document).filter(
            Document.id == document_id
        ).first()

        # Step 2: Check whether document exists
        if not document:
            raise HTTPException(
                status_code=404,
                detail="Document not found"
            )

        # Step 3: Delete physical file
        if os.path.exists(document.file_path):
            os.remove(document.file_path)

        # Step 4: Delete document from database
        db.delete(document)
        db.commit()

        return {
            "message": "Document deleted successfully",
            "document_id": document_id,
            "filename": document.filename
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception as e:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Failed to delete document: {str(e)}"
        )


# --------------------------------------------------
# DOCUMENT SEARCH API
# --------------------------------------------------


@app.post("/search")
def search_documents(
    request: SearchRequest,
    db: Session = Depends(get_db)
):
    try:
        results = search_similar_chunks(
            db=db,
            question=request.question,
            limit=request.limit
        )

        return {
            "question": request.question,
            "total_results": len(results),
            "results": results
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

# --------------------------------------------------
# ASK QUESTION API (RAG)
# --------------------------------------------------


@app.post("/ask")
def ask_question(
    request: SearchRequest,
    db: Session = Depends(get_db)
):
    try:
        # Step 1: Retrieve relevant chunks
        chunks = search_similar_chunks(
            db=db,
            question=request.question,
            limit=request.limit
        )

        # Step 2: Check whether results exist
        if not chunks:
            return {
                "question": request.question,
                "answer": "I couldn't find relevant information in the uploaded documents.",
                "sources": []
            }

        # Step 3: Combine retrieved content into context
        context = "\n\n".join(
            chunk["content"] for chunk in chunks
        )

        # Step 4: Generate answer
        answer = generate_answer(
            context=context,
            question=request.question
        )

        # Step 5: Return answer and source information
        return {
            "question": request.question,
            "answer": answer,
            "total_sources": len(chunks),
            "sources": chunks
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate answer: {str(e)}"
        )

    except Exception as e:
        import traceback

        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate answer: {str(e)}"
        )