import hashlib
import uuid
import re
import unicodedata


def generate_hash(text: str) -> str:
    """
    Generate SHA256 hash.
    """
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def generate_semantic_id() -> str:
    """
    Unique semantic identifier.
    """
    return str(uuid.uuid4())


def clean_text(text: str) -> str:
    """
    Clean extracted text.
    """
    # Turn PDF ligatures like "ﬁ" back into normal letters ("fi")
    text = unicodedata.normalize("NFKC", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def heading_level(text: str) -> int:
    """
    Detect valid document headings.

    Returns:
        1 -> 1. Heading
        2 -> 1.1 Heading
        3 -> 1.1.1 Heading
        4 -> 1.1.1.1 Heading

    Everything else -> body text.
    """

    text = text.strip()

    # Reject specification values
    if re.search(
        r"(mmHg|bpm|Hz|kg|cm|mm|°C|V|DC|AC|mA|%|hour|hours|minute|minutes)",
        text,
        re.IGNORECASE,
    ):
        return 0

    # Reject ranges
    if re.match(r"^\d+\s*[-–]\s*\d+", text):
        return 0

    # Reject battery descriptions
    if re.match(r"^\d+x", text, re.IGNORECASE):
        return 0

    # Valid headings
    if re.match(r"^\d+\.\d+\.\d+\.\d+\s+\w+", text):
        return 4

    if re.match(r"^\d+\.\d+\.\d+\s+\w+", text):
        return 3

    if re.match(r"^\d+\.\d+\s+\w+", text):
        return 2

    if re.match(r"^\d+\.\s+\w+", text):
        return 1

    return 0