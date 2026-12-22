
from app.database import SessionLocal
from app.services.search_service import search_similar_chunks
from app.models.document import Document

db = SessionLocal()

try:
    question = "What technologies does Cognify use?"

    results = search_similar_chunks(
        db=db,
        question=question,
        limit=5
    )

    print("\nUser Question:", question)
    print("\nRelevant Document Chunks:\n")

    for index, chunk in enumerate(results, start=1):
        print(f"Result {index}:")
        print(chunk.content)
        print("-" * 50)

finally:
    db.close()
