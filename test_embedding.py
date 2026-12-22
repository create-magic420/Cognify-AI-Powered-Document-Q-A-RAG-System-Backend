from app.services.embedding_service import generate_embedding

text = "React is a JavaScript library."

embedding = generate_embedding(text)

print("Embedding:", embedding)

print("Embedding dimensions:", len(embedding))
print("First 5 values:", embedding[:5])