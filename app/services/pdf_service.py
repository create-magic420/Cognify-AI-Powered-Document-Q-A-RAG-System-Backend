
from pypdf import PdfReader
from docx import Document as DocxDocument


def extract_text(file_path: str, file_type: str):

    extracted_text = ""

    if file_type == "pdf":

        reader = PdfReader(file_path)

        for page in reader.pages:
            page_text = page.extract_text()

            if page_text:
                extracted_text += page_text + "\n"

    elif file_type == "txt":

        with open(file_path, "r", encoding="utf-8") as file:
            extracted_text = file.read()

    elif file_type == "docx":

        document = DocxDocument(file_path)

        extracted_text = "\n".join(
            paragraph.text for paragraph in document.paragraphs
        )

    return extracted_text
