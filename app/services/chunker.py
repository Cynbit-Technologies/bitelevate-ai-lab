"""Sentence-aware text chunker for RAG indexing."""
import re
from typing import List

# Split after . ! ? followed by whitespace, or on newlines.
_SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+|\n+")


def _hard_split(sentence: str, max_chars: int) -> List[str]:
    """Fallback for a single sentence longer than max_chars: split on word
    boundaries, and only slice a word if the word itself exceeds max_chars."""
    pieces, current = [], ""
    for word in sentence.split():
        while len(word) > max_chars:  # pathological token (e.g. long URL)
            if current:
                pieces.append(current)
                current = ""
            pieces.append(word[:max_chars])
            word = word[max_chars:]
        candidate = f"{current} {word}".strip()
        if len(candidate) <= max_chars:
            current = candidate
        else:
            pieces.append(current)
            current = word
    if current:
        pieces.append(current)
    return pieces


def split_text_into_chunks(text: str, max_chars: int = 500) -> List[str]:
    """Split `text` into chunks of at most `max_chars` characters,
    breaking at sentence boundaries ('.', '!', '?' or newline) so words
    are never cut in half (except a single token longer than max_chars)."""
    if max_chars <= 0:
        raise ValueError("max_chars must be a positive integer")
    if not text or not text.strip():
        return []

    sentences = [s.strip() for s in _SENTENCE_SPLIT.split(text) if s and s.strip()]

    chunks: List[str] = []
    current = ""
    for sentence in sentences:
        if len(sentence) > max_chars:
            if current:
                chunks.append(current)
                current = ""
            chunks.extend(_hard_split(sentence, max_chars))
            continue
        candidate = f"{current} {sentence}".strip() if current else sentence
        if len(candidate) <= max_chars:
            current = candidate
        else:
            chunks.append(current)
            current = sentence
    if current:
        chunks.append(current)
    return chunks