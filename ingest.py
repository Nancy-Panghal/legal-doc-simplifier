import fitz
import re

def read_document(file_path):
    """For TXT — returns single string as before."""
    with open(file_path, "r", encoding="utf-8") as f:
        text = f.read()
    return re.sub(r'\s+', ' ', text).strip()

def read_document_by_pages(file_path):
    """For PDF — returns list of (page_number, page_text) tuples."""
    pages = []
    doc = fitz.open(file_path)
    for i, page in enumerate(doc):
        text = page.get_text()
        text = re.sub(r'\s+', ' ', text).strip()
        if text:  # skip blank pages
            pages.append((i + 1, text))
    doc.close()
    return pages