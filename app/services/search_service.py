
from sqlalchemy.orm import Session

from app.models.document_chunk import DocumentChunk
from app.models.document import Document
from app.services.embedding_service import generate_embedding


def search_similar_chunks(
    db: Session,
    question: str,
    limit: int = 5
):
    # Step 1: Convert question into embedding
    question_embedding = generate_embedding(question)

    # Step 2: Calculate cosine distance
    distance = DocumentChunk.embedding.cosine_distance(
        question_embedding
    )

    # Step 3: Search chunks across all documents
    results = (
        db.query(
            DocumentChunk,
            Document.filename,
            distance.label("distance")
        )
        .join(
            Document,
            Document.id == DocumentChunk.document_id
        )
        .order_by(distance)
        .limit(limit)
        .all()
    )

    # Step 4: Format search results
    search_results = []

    for chunk, filename, distance_score in results:

        similarity = 1 - distance_score

        search_results.append({
            "document_id": chunk.document_id,
            "filename": filename,
            "chunk_id": chunk.id,
            "content": chunk.content,
            "similarity": round(similarity, 4)
        })

    return search_results
