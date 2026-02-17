"""File reading, Unicode/Arabic normalization, tokenization, and language detection."""

import re
import unicodedata


# Arabic Unicode ranges
_ARABIC_RANGE = re.compile(r'[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]')

# Tashkeel (diacritics) to remove
_TASHKEEL = re.compile(r'[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06DC\u06DF-\u06E4\u06E7\u06E8\u06EA-\u06ED]')

# Alef variants → bare alef
_ALEF_VARIANTS = re.compile(r'[\u0622\u0623\u0625\u0671]')  # آ أ إ ٱ

# Taa marbuta → haa
_TAA_MARBUTA = '\u0629'  # ة
_HAA = '\u0647'  # ه

_ENCODINGS = ['utf-8', 'cp1256', 'iso-8859-6', 'latin-1']

_WHITESPACE = re.compile(r'\s+')


def read_file(path: str) -> str:
    """Read a text file, trying multiple encodings."""
    for enc in _ENCODINGS:
        try:
            with open(path, 'r', encoding=enc) as f:
                return f.read()
        except (UnicodeDecodeError, UnicodeError):
            continue
    raise ValueError(f"Cannot decode file {path} with any supported encoding")


def is_arabic(text: str) -> bool:
    """Detect if text is predominantly Arabic based on character ratio."""
    if not text:
        return False
    letters = [c for c in text if c.isalpha()]
    if not letters:
        return False
    arabic_count = sum(1 for c in letters if _ARABIC_RANGE.match(c))
    return (arabic_count / len(letters)) > 0.5


def normalize(text: str, arabic: bool = False) -> str:
    """Normalize text for comparison."""
    # Unicode NFC normalization
    text = unicodedata.normalize('NFC', text)

    if arabic:
        # Remove tashkeel
        text = _TASHKEEL.sub('', text)
        # Normalize alef variants
        text = _ALEF_VARIANTS.sub('\u0627', text)
        # Taa marbuta → haa
        text = text.replace(_TAA_MARBUTA, _HAA)

    # Lowercase
    text = text.lower()
    # Collapse whitespace
    text = _WHITESPACE.sub(' ', text).strip()

    return text


def tokenize(text: str) -> list[str]:
    """Split normalized text into word tokens."""
    return text.split()
