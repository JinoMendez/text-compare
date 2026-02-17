"""Data models for the plagiarism detection pipeline."""

from dataclasses import dataclass, field


@dataclass
class Sentence:
    """A sentence extracted from a document."""
    index: int
    text: str
    normalized: str
    words: list[str]
    start_char: int
    end_char: int


@dataclass
class SentenceMatch:
    """A match between a sentence in file1 and a sentence in file2."""
    sent1_index: int
    sent2_index: int
    similarity: float


@dataclass
class MatchGroup:
    """A group of consecutive sentence matches (a matched passage)."""
    sent1_indices: list[int] = field(default_factory=list)
    sent2_indices: list[int] = field(default_factory=list)
    avg_similarity: float = 0.0
    color_index: int = 0

    @property
    def sent1_range(self) -> tuple[int, int]:
        return (min(self.sent1_indices), max(self.sent1_indices))

    @property
    def sent2_range(self) -> tuple[int, int]:
        return (min(self.sent2_indices), max(self.sent2_indices))


@dataclass
class ComparisonResult:
    """Full result of comparing two documents."""
    file1_path: str
    file2_path: str
    file1_sentences: list[Sentence]
    file2_sentences: list[Sentence]
    matches: list[SentenceMatch]
    groups: list[MatchGroup]
    file1_is_rtl: bool = False
    file2_is_rtl: bool = False

    @property
    def file1_matched_sentences(self) -> int:
        return len({m.sent1_index for m in self.matches})

    @property
    def file2_matched_sentences(self) -> int:
        return len({m.sent2_index for m in self.matches})

    @property
    def similarity_pct(self) -> float:
        total = len(self.file1_sentences) + len(self.file2_sentences)
        if total == 0:
            return 0.0
        matched = self.file1_matched_sentences + self.file2_matched_sentences
        return (matched / total) * 100
