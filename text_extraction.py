# text_extraction.py
import os
import magic
import fitz  # PyMuPDF

def extract_text_from_pdf(path: str) -> str:
    text_parts = []
    with fitz.open(path) as doc:
        for page in doc:
            txt = page.get_text()
            if txt:
                text_parts.append(txt)
    return "\n".join(text_parts)

def read_file_text(path: str) -> str:
    try:
        mtype = magic.from_file(path, mime=True)
    except Exception:
        mtype = None

    ext = os.path.splitext(path)[1].lower()
    if ext == ".pdf" or (mtype and "pdf" in mtype):
        return extract_text_from_pdf(path)
    else:
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                return f.read()
        except Exception:
            return ""