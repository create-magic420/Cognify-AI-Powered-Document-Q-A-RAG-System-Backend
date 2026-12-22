from app.services.chunking_service import split_text_into_chunks
from app.services.pdf_service import extract_text_from_pdf

file_path = "uploads/ManishKumar.pdf"

# Extract PDF text
extracted_text = extract_text_from_pdf(file_path)

# Split extracted text
chunks = split_text_into_chunks(extracted_text)

# Display results
print("Total chunks:", len(chunks))

for index, chunk in enumerate(chunks):
    print(f"\nChunk {index + 1}:")
    print(chunk)