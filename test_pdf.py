from app.services.pdf_service import extract_text_from_pdf

file_path = "uploads/ManishKumar.pdf"

text = extract_text_from_pdf(file_path)

print(text)