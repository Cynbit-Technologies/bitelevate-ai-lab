import pytest
from app.services.chunker import split_text_into_chunks

SLA_ARTICLE = (
    "SLA Escalation Policy Guidelines\n"
    "All Priority 1 tickets must receive a first response within 15 minutes. "
    "If no response is recorded, the ticket escalates automatically to the on-call lead. "
    "Priority 2 tickets must be acknowledged within 1 hour.\n"
    "Escalations beyond the on-call lead go to the Support Manager after 30 minutes. "
    "Every escalation must be logged with a reason code and timestamp. "
    "Breached SLAs are reviewed weekly in the operations meeting. "
    "Customers affected by a breach receive a written summary within 48 hours. "
    "Repeated breaches trigger a formal root cause analysis."
)


def test_chunker_respects_max_chars():
    for chunk in split_text_into_chunks(SLA_ARTICLE, max_chars=200):
        assert len(chunk) <= 200


def test_chunker_does_not_cut_words():
    original_words = set(SLA_ARTICLE.split())
    for chunk in split_text_into_chunks(SLA_ARTICLE, max_chars=120):
        assert set(chunk.split()) <= original_words


def test_chunker_splits_at_sentence_boundaries():
    for chunk in split_text_into_chunks(SLA_ARTICLE, max_chars=200):
        assert chunk[-1] in ".!?" or chunk == "SLA Escalation Policy Guidelines"


def test_chunker_preserves_all_content():
    chunks = split_text_into_chunks(SLA_ARTICLE, max_chars=200)
    assert " ".join(chunks).split() == SLA_ARTICLE.split()


def test_chunker_empty_and_whitespace():
    assert split_text_into_chunks("") == []
    assert split_text_into_chunks("   \n  ") == []


def test_chunker_single_long_sentence_splits_on_words():
    text = " ".join(["word"] * 300)
    chunks = split_text_into_chunks(text, max_chars=50)
    assert all(len(c) <= 50 for c in chunks)
    assert " ".join(chunks) == text


def test_chunker_oversized_token_is_hard_split():
    chunks = split_text_into_chunks("x" * 120, max_chars=50)
    assert [len(c) for c in chunks] == [50, 50, 20]


def test_chunker_invalid_max_chars():
    with pytest.raises(ValueError):
        split_text_into_chunks("hello", max_chars=0)