"""Extract text from files and online sources."""


def extract_txt(content: bytes) -> str:
    """Decode UTF-8 bytes into text."""
    text = content.decode("utf-8")
    return text
