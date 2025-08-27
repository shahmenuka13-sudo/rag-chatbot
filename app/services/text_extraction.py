import io
from typing import IO
import PyPDF2

def extract_text_from_pdf(file: IO[bytes]) -> str:
    """
    Extracts text from a PDF file.
    """
    reader = PyPDF2.PdfReader(file)
    text = ""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"
    return text.strip()

def extract_text_from_txt(file: IO[bytes]) -> str:
    """
    Extracts text from a TXT file.
    """
    return file.read().decode("utf-8")

def extract_text_from_file(file: IO[bytes], filename: str) -> str:
    """
    Extracts text from a file based on its extension.
    """
    if filename.lower().endswith(".pdf"):
        return extract_text_from_pdf(file)
    elif filename.lower().endswith(".txt"):
        return extract_text_from_txt(file)
    else:
        raise ValueError(f"Unsupported file type: {filename}. Only .pdf and .txt are supported.")
