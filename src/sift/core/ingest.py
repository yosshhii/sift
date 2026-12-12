"""Extract text from files and online sources."""

import io

from pypdf import PdfReader


def extract_txt(content: bytes) -> str:
    """Decode UTF-8 bytes into text."""
    text = content.decode("utf-8")
    return text


def extract_pdf(content: bytes) -> str:
    """Extract text from a PDF document."""
    reader = PdfReader(io.BytesIO(content))

    pages = [page.extract_text() or "" for page in reader.pages]

    return "\n\n".join(pages)


TEXT_EXTRACTORS = {
    ".txt": extract_txt,
    ".pdf": extract_pdf,
    ".md": extract_txt,
}
