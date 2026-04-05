import io
from pdfminer.high_level import extract_text

def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extracts text from a PDF file using pdfminer."""
    # pdfminer's extract_text can take a file-like object
    with io.BytesIO(file_bytes) as f:
        text = extract_text(f)
    return text

def extract_text_from_txt(file_bytes: bytes) -> str:
    """Extracts text from a TXT file."""
    try:
        return file_bytes.decode("utf-8")
    except UnicodeDecodeError:
        # Fallback if text is not utf-8
        return file_bytes.decode("latin-1")

def extract_text(file_path: str) -> str:
    """Generic extract_text wrapper for PDF and TXT files from a file path."""
    import os
    ext = os.path.splitext(file_path)[1].lower()
    
    with open(file_path, "rb") as f:
        content = f.read()
        
    if ext == ".pdf":
        return extract_text_from_pdf(content)
    elif ext == ".txt":
        return extract_text_from_txt(content)
    else:
        raise ValueError(f"Unsupported file format: {ext}")
