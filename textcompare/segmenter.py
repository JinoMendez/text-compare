"""Sentence splitting for English and Arabic text."""

import re
from .models import Sentence
from .preprocessor import normalize, tokenize, is_arabic

# Sentence-ending punctuation (English + Arabic)
_SENT_END = re.compile(r'([.!?؟]+)\s+')

# Common English abbreviations that shouldn't split sentences
_ABBREVIATIONS = frozenset({
    'mr', 'mrs', 'ms', 'dr', 'prof', 'sr', 'jr', 'st',
    'vs', 'etc', 'inc', 'ltd', 'co', 'corp',
    'jan', 'feb', 'mar', 'apr', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec',
    'fig', 'eq', 'vol', 'no', 'pp', 'ed', 'rev',
    'e.g', 'i.e', 'cf', 'al',
})

# Sub-split on semicolons/colons for very long segments
_SUB_SPLIT = re.compile(r'([;:،])\s+')

MIN_WORDS = 4
MAX_WORDS = 500


def _split_raw(text: str) -> list[tuple[str, int, int]]:
    """Split text into raw sentence chunks with character offsets."""
    chunks = []
    last = 0
    for m in _SENT_END.finditer(text):
        end = m.end()
        chunk = text[last:end].strip()
        if chunk:
            # Check for abbreviation — don't split if word before '.' is an abbreviation
            if m.group(1) == '.':
                words_before = chunk.lower().split()
                if words_before:
                    last_word = words_before[-1].rstrip('.')
                    if last_word in _ABBREVIATIONS:
                        continue
            chunks.append((chunk, last, end))
        last = end

    # Remaining text
    remainder = text[last:].strip()
    if remainder:
        chunks.append((remainder, last, len(text)))

    return chunks


def _sub_split(text: str, start: int) -> list[tuple[str, int, int]]:
    """Sub-split a long segment on semicolons/colons."""
    parts = []
    last = 0
    for m in _SUB_SPLIT.finditer(text):
        end = m.end()
        part = text[last:end].strip()
        if part:
            parts.append((part, start + last, start + end))
        last = end
    remainder = text[last:].strip()
    if remainder:
        parts.append((remainder, start + last, start + len(text)))
    return parts if len(parts) > 1 else [(text, start, start + len(text))]


def segment(text: str) -> list[Sentence]:
    """Split text into sentences, returning Sentence objects."""
    arabic = is_arabic(text)
    raw_chunks = _split_raw(text)

    # Merge short fragments into predecessor
    merged = []
    for chunk_text, start, end in raw_chunks:
        words = chunk_text.split()
        if merged and len(words) < MIN_WORDS:
            prev_text, prev_start, _ = merged[-1]
            merged[-1] = (prev_text + ' ' + chunk_text, prev_start, end)
        else:
            merged.append((chunk_text, start, end))

    # Sub-split very long segments
    final = []
    for chunk_text, start, end in merged:
        words = chunk_text.split()
        if len(words) > MAX_WORDS:
            final.extend(_sub_split(chunk_text, start))
        else:
            final.append((chunk_text, start, end))

    # Build Sentence objects
    sentences = []
    for i, (chunk_text, start, end) in enumerate(final):
        norm = normalize(chunk_text, arabic=arabic)
        words = tokenize(norm)
        sentences.append(Sentence(
            index=i,
            text=chunk_text,
            normalized=norm,
            words=words,
            start_char=start,
            end_char=end,
        ))

    return sentences
