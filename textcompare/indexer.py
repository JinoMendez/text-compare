"""N-gram inverted index for efficient candidate retrieval."""

from collections import defaultdict
from .models import Sentence


def _word_ngrams(words: list[str], n: int) -> list[tuple[str, ...]]:
    """Generate word-level n-grams from a word list."""
    if len(words) < n:
        return [tuple(words)] if words else []
    return [tuple(words[i:i + n]) for i in range(len(words) - n + 1)]


def build_index(sentences: list[Sentence], ngram_size: int = 3) -> dict[tuple[str, ...], set[int]]:
    """Build an inverted index mapping n-grams to sentence indices."""
    index: dict[tuple[str, ...], set[int]] = defaultdict(set)
    for sent in sentences:
        for ngram in _word_ngrams(sent.words, ngram_size):
            index[ngram].add(sent.index)
    return dict(index)


def get_candidates(
    sentence: Sentence,
    index: dict[tuple[str, ...], set[int]],
    ngram_size: int = 3,
    max_candidates: int = 50,
) -> list[tuple[int, int]]:
    """Retrieve candidate sentence indices ranked by shared n-gram count.

    Returns list of (sentence_index, shared_count) tuples, descending by count.
    """
    counts: dict[int, int] = defaultdict(int)
    for ngram in _word_ngrams(sentence.words, ngram_size):
        if ngram in index:
            for idx in index[ngram]:
                counts[idx] += 1

    ranked = sorted(counts.items(), key=lambda x: x[1], reverse=True)
    return ranked[:max_candidates]
