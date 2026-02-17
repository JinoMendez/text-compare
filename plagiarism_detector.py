#!/usr/bin/env python3
"""Plagiarism detection CLI - compare two text files and generate an HTML report."""

import argparse
import sys
import time

from textcompare.preprocessor import read_file, is_arabic
from textcompare.segmenter import segment
from textcompare.matcher import compare, merge_matches
from textcompare.reporter import generate_report
from textcompare.models import ComparisonResult


def main():
    parser = argparse.ArgumentParser(
        description='Compare two text files for plagiarism and generate an HTML report.',
    )
    parser.add_argument('file1', help='Path to the first text file')
    parser.add_argument('file2', help='Path to the second text file')
    parser.add_argument('-o', '--output', default='report.html',
                        help='Output HTML report path (default: report.html)')
    parser.add_argument('-t', '--threshold', type=float, default=0.6,
                        help='Similarity threshold 0.0-1.0 (default: 0.6)')
    parser.add_argument('--ngram-size', type=int, default=3,
                        help='N-gram size for indexing (default: 3)')
    parser.add_argument('-v', '--verbose', action='store_true',
                        help='Show progress output')

    args = parser.parse_args()

    if not 0.0 <= args.threshold <= 1.0:
        parser.error('Threshold must be between 0.0 and 1.0')

    start = time.time()

    # Step 1: Read files
    if args.verbose:
        print(f'Reading {args.file1}...', file=sys.stderr)
    text1 = read_file(args.file1)

    if args.verbose:
        print(f'Reading {args.file2}...', file=sys.stderr)
    text2 = read_file(args.file2)

    # Detect language
    is_rtl1 = is_arabic(text1)
    is_rtl2 = is_arabic(text2)

    if args.verbose:
        print(f'File 1: {"Arabic (RTL)" if is_rtl1 else "LTR"}, {len(text1)} chars', file=sys.stderr)
        print(f'File 2: {"Arabic (RTL)" if is_rtl2 else "LTR"}, {len(text2)} chars', file=sys.stderr)

    # Step 2: Segment
    if args.verbose:
        print('Segmenting text...', file=sys.stderr)
    sents1 = segment(text1)
    sents2 = segment(text2)

    if args.verbose:
        print(f'File 1: {len(sents1)} sentences', file=sys.stderr)
        print(f'File 2: {len(sents2)} sentences', file=sys.stderr)

    # Step 3-5: Compare
    if args.verbose:
        print(f'Comparing (threshold={args.threshold}, ngram_size={args.ngram_size})...', file=sys.stderr)
    matches = compare(
        sents1, sents2,
        threshold=args.threshold,
        ngram_size=args.ngram_size,
        verbose=args.verbose,
    )

    if args.verbose:
        print(f'Found {len(matches)} sentence matches', file=sys.stderr)

    # Step 6: Merge
    groups = merge_matches(matches)

    if args.verbose:
        print(f'Merged into {len(groups)} match groups', file=sys.stderr)

    # Step 7: Report
    result = ComparisonResult(
        file1_path=args.file1,
        file2_path=args.file2,
        file1_sentences=sents1,
        file2_sentences=sents2,
        matches=matches,
        groups=groups,
        file1_is_rtl=is_rtl1,
        file2_is_rtl=is_rtl2,
    )

    generate_report(result, args.output)

    elapsed = time.time() - start

    print(f'Report written to {args.output}')
    print(f'Overall similarity: {result.similarity_pct:.1f}%')
    print(f'Match groups: {len(groups)}')
    print(f'Time: {elapsed:.2f}s')


if __name__ == '__main__':
    main()
