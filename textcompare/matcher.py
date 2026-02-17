"""Fuzzy matching and match group merging."""

import difflib
import sys
from .models import Sentence, SentenceMatch, MatchGroup
from .indexer import build_index, get_candidates


def _similarity(words1: list[str], words2: list[str]) -> float:
    """Compute word-level similarity using SequenceMatcher."""
    sm = difflib.SequenceMatcher(None, words1, words2)
    if sm.quick_ratio() < 0.4:
        return 0.0
    return sm.ratio()


def compare(
    sents1: list[Sentence],
    sents2: list[Sentence],
    threshold: float = 0.6,
    ngram_size: int = 3,
    max_candidates: int = 50,
    verbose: bool = False,
) -> list[SentenceMatch]:
    """Compare sentences from file1 against file2, returning matches above threshold."""
    index = build_index(sents2, ngram_size)
    sents2_by_idx = {s.index: s for s in sents2}
    matches = []
    total = len(sents1)

    for i, s1 in enumerate(sents1):
        if verbose and (i + 1) % 100 == 0:
            print(f"  Comparing sentence {i + 1}/{total}...", file=sys.stderr)

        if not s1.words:
            continue

        candidates = get_candidates(s1, index, ngram_size, max_candidates)
        best_sim = 0.0
        best_idx = -1

        for cand_idx, _ in candidates:
            s2 = sents2_by_idx[cand_idx]
            sim = _similarity(s1.words, s2.words)
            if sim > best_sim:
                best_sim = sim
                best_idx = cand_idx

        if best_sim >= threshold and best_idx >= 0:
            matches.append(SentenceMatch(
                sent1_index=s1.index,
                sent2_index=best_idx,
                similarity=best_sim,
            ))

    return matches


def merge_matches(matches: list[SentenceMatch], gap_tolerance: int = 1) -> list[MatchGroup]:
    """Merge consecutive sentence matches into groups.

    Two matches are consecutive if both their file1 and file2 indices
    differ by at most (1 + gap_tolerance).
    """
    if not matches:
        return []

    sorted_matches = sorted(matches, key=lambda m: (m.sent1_index, m.sent2_index))

    groups: list[MatchGroup] = []
    current = MatchGroup(
        sent1_indices=[sorted_matches[0].sent1_index],
        sent2_indices=[sorted_matches[0].sent2_index],
        avg_similarity=sorted_matches[0].similarity,
    )

    for m in sorted_matches[1:]:
        prev1 = max(current.sent1_indices)
        prev2 = max(current.sent2_indices)

        gap1 = m.sent1_index - prev1
        gap2 = m.sent2_index - prev2

        if 0 < gap1 <= 1 + gap_tolerance and 0 < gap2 <= 1 + gap_tolerance:
            current.sent1_indices.append(m.sent1_index)
            current.sent2_indices.append(m.sent2_index)
            n = len(current.sent1_indices)
            current.avg_similarity = (
                current.avg_similarity * (n - 1) + m.similarity
            ) / n
        else:
            groups.append(current)
            current = MatchGroup(
                sent1_indices=[m.sent1_index],
                sent2_indices=[m.sent2_index],
                avg_similarity=m.similarity,
            )

    groups.append(current)

    # Assign color indices
    for i, g in enumerate(groups):
        g.color_index = i % 12

    return groups
