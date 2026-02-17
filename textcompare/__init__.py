"""textcompare - Plagiarism detection tool with fuzzy matching and HTML reporting."""

__version__ = "1.0.0"

from .models import Sentence, SentenceMatch, MatchGroup, ComparisonResult
from .preprocessor import read_file, normalize, tokenize, is_arabic
from .segmenter import segment
from .indexer import build_index, get_candidates
from .matcher import compare, merge_matches
from .reporter import generate_report
