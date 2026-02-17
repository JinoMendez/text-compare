# text-compare

A plagiarism detection tool that compares two text files, finds matching and similar passages using fuzzy matching, and generates an interactive HTML report with color-coded highlights.

Supports English and Arabic (RTL) text. No external dependencies — stdlib only.

## Features

- **Fuzzy matching** — catches insertions, deletions, and word substitutions using word-level `SequenceMatcher`
- **Efficient** — n-gram inverted index reduces comparisons from O(S1×S2) to O(S1×C) where C≈20 candidates
- **Arabic support** — tashkeel removal, alef normalization, taa marbuta handling, RTL layout
- **Encoding detection** — tries UTF-8 → cp1256 → iso-8859-6 → latin-1
- **Interactive HTML report** — side-by-side panels, 12-color palette, click-to-highlight matching passages, responsive layout

## Usage

```bash
python plagiarism_detector.py file1.txt file2.txt [-o report.html] [-t 0.6] [--ngram-size 3] [-v]
```

### Arguments

| Argument | Description | Default |
|---|---|---|
| `file1` | Path to the first text file | required |
| `file2` | Path to the second text file | required |
| `-o, --output` | Output HTML report path | `report.html` |
| `-t, --threshold` | Similarity threshold (0.0–1.0) | `0.6` |
| `--ngram-size` | N-gram size for indexing | `3` |
| `-v, --verbose` | Show progress output | off |

### Examples

```bash
# Basic comparison
python plagiarism_detector.py essay1.txt essay2.txt

# Stricter matching
python plagiarism_detector.py essay1.txt essay2.txt -t 0.8

# More lenient matching with verbose output
python plagiarism_detector.py doc1.txt doc2.txt -t 0.5 -v -o comparison.html
```

## How It Works

1. **Read & preprocess** — read files with encoding fallback, detect Arabic, normalize text (NFC, lowercase, collapse whitespace, Arabic-specific normalization)
2. **Segment** — split into sentences on `.!?؟` boundaries, merge short fragments, sub-split long paragraphs
3. **Index** — build inverted index on file 2 using word trigrams
4. **Candidate retrieval** — for each file 1 sentence, find top candidates by shared trigram count
5. **Fuzzy compare** — `SequenceMatcher` with `quick_ratio()` pre-filter, keep best match above threshold
6. **Merge** — group consecutive matches into passages
7. **Report** — generate self-contained HTML with color-coded highlights and interactive navigation

## Project Structure

```
plagiarism_detector.py      # CLI entry point
textcompare/
    __init__.py
    models.py               # Data models (Sentence, SentenceMatch, MatchGroup, ComparisonResult)
    preprocessor.py         # File reading, normalization, tokenization, Arabic detection
    segmenter.py            # Sentence splitting
    indexer.py              # N-gram inverted index
    matcher.py              # Fuzzy comparison and match merging
    reporter.py             # HTML report generation
```

## Requirements

Python 3.10+
