
from dataclasses import dataclass


@dataclass
class TextChunk:
    chunk_index: int
    content: str
    word_count: int


def split_text(
    text: str,
    chunk_size: int = 500,
    overlap: int = 75,
) -> list[TextChunk]:
    """
    Split text into overlapping chunks while preserving word order.
    """

    if not text or not text.strip():
        raise ValueError("Input text cannot be empty.")

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError(
            "overlap must be non-negative and smaller than chunk_size."
        )

    words = text.split()
    chunks = []

    start = 0
    chunk_index = 0
    step = chunk_size - overlap

    while start < len(words):
        end = min(start + chunk_size, len(words))

        chunk_words = words[start:end]
        content = " ".join(chunk_words)

        chunks.append(
            TextChunk(
                chunk_index=chunk_index,
                content=content,
                word_count=len(chunk_words),
            )
        )

        chunk_index += 1
        start += step

    return chunks
