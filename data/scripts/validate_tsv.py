r"""
Strict validator for canonical 12-column Khmer / Khmer-English ASR TSV files.

Usage:
    .\.venv\Scripts\python.exe data\scripts\validate_tsv.py data\merged\merged_50_recordings.tsv
    .\.venv\Scripts\python.exe data\scripts\validate_tsv.py   # auto-picks latest TSV in data/merged/
"""

from __future__ import annotations

import argparse
import csv
import io
import sys
from collections import Counter
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from utils import (
    ALLOWED_CONDITIONS,
    TSV_COLUMNS,
    configure_utf8_stdio,
    find_latest_tsv,
)


def main() -> None:
    configure_utf8_stdio()
    parser = argparse.ArgumentParser(
        description="Validate canonical 12-column ASR dataset TSV files."
    )
    parser.add_argument(
        "tsv_path",
        nargs="?",
        type=Path,
        default=None,
        help="Path to TSV file (defaults to latest TSV in data/merged/).",
    )
    parser.add_argument("--min-sec", type=float, default=15.0)
    parser.add_argument("--max-sec", type=float, default=30.0)
    args = parser.parse_args()

    tsv_path = args.tsv_path
    if tsv_path is None:
        tsv_path = find_latest_tsv(Path("data/merged"), "*.tsv")
        if tsv_path is None:
            print("ERROR: No TSV path provided and no TSV found in data/merged/.")
            sys.exit(1)

    if not tsv_path.exists():
        print(f"ERROR: TSV file not found: {tsv_path}")
        sys.exit(1)

    errors: list[str] = []
    warnings: list[str] = []
    durations: list[float] = []
    collectors: Counter[str] = Counter()
    splits: Counter[str] = Counter()
    conditions: Counter[str] = Counter()
    formats: Counter[str] = Counter()

    try:
        raw_text = tsv_path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        print(f"ERROR: {tsv_path} is not valid UTF-8: {exc}")
        sys.exit(1)

    lines = raw_text.splitlines()
    if not lines:
        print(f"ERROR: {tsv_path} is empty.")
        sys.exit(1)

    header_fields = lines[0].split("\t")
    if header_fields != TSV_COLUMNS:
        errors.append(
            f"Line 1: Header mismatch. Expected {TSV_COLUMNS}, got {header_fields}"
        )

    for line_no, line in enumerate(lines[1:], start=2):
        if not line:
            errors.append(f"Line {line_no}: empty line")
            continue
        col_count = len(line.split("\t"))
        if col_count != len(TSV_COLUMNS):
            errors.append(
                f"Line {line_no}: expected {len(TSV_COLUMNS)} tab-separated columns, "
                f"got {col_count} (possible stray tab or malformed row)"
            )

    rows: list[dict[str, str]] = []
    if header_fields == TSV_COLUMNS:
        reader = csv.DictReader(io.StringIO(raw_text), delimiter="\t")
        rows = list(reader)
    else:
        # Still inspect rows when possible if header count matches
        if len(header_fields) == len(TSV_COLUMNS):
            reader = csv.DictReader(
                io.StringIO(raw_text), fieldnames=TSV_COLUMNS, delimiter="\t"
            )
            next(reader, None)
            rows = list(reader)

    base_dir = tsv_path.parent
    seen_clip_ids: set[str] = set()
    seen_audio_paths: set[str] = set()

    for i, row in enumerate(rows, start=2):
        if None in row:
            errors.append(f"Line {i}: extra column(s) detected (stray tab)")
            continue

        cid = (row.get("clip_id") or "").strip()
        audio_rel = (row.get("audio_path") or "").strip()
        transcript = (row.get("transcript") or "").strip()
        collector = (row.get("collector") or "").strip()
        condition = (row.get("condition") or "").strip()
        split = (row.get("split") or "").strip()
        dur_str = (row.get("duration_sec") or "").strip()

        if not cid:
            errors.append(f"Line {i}: empty clip_id")
        elif cid in seen_clip_ids:
            errors.append(f"Line {i} ({cid}): duplicate clip_id")
        else:
            seen_clip_ids.add(cid)

        if not audio_rel:
            errors.append(f"Line {i} ({cid}): empty audio_path")
        else:
            if "\\" in audio_rel:
                errors.append(
                    f"Line {i} ({cid}): audio_path must use forward slashes '/' -> {audio_rel}"
                )
            if audio_rel in seen_audio_paths:
                errors.append(f"Line {i} ({cid}): duplicate audio_path -> {audio_rel}")
            else:
                seen_audio_paths.add(audio_rel)

            audio_file = base_dir / audio_rel
            if not audio_file.exists():
                errors.append(f"Line {i} ({cid}): audio file not found -> {audio_file}")
            elif audio_file.stat().st_size == 0:
                errors.append(f"Line {i} ({cid}): audio file is 0 bytes -> {audio_file}")
            else:
                formats[audio_file.suffix.lower()] += 1

        if not transcript:
            errors.append(f"Line {i} ({cid}): empty transcript")

        if condition not in ALLOWED_CONDITIONS:
            errors.append(
                f"Line {i} ({cid}): invalid condition '{condition}' "
                f"(allowed: {sorted(ALLOWED_CONDITIONS)})"
            )

        if not dur_str:
            errors.append(f"Line {i} ({cid}): missing duration_sec")
        else:
            try:
                dur = float(dur_str)
            except ValueError:
                errors.append(f"Line {i} ({cid}): non-numeric duration_sec '{dur_str}'")
            else:
                if dur <= 0:
                    errors.append(f"Line {i} ({cid}): non-positive duration_sec {dur}")
                else:
                    durations.append(dur)
                    if dur < args.min_sec or dur > args.max_sec:
                        warnings.append(f"{cid}: {dur:.2f}s")

        collectors[collector] += 1
        splits[split] += 1
        conditions[condition] += 1

    print(f"Validating: {tsv_path}")
    print(f"Rows checked: {len(rows)}")
    print(f"Collectors: {dict(collectors)}")
    print(f"Splits:     {dict(splits)}")
    print(f"Conditions: {dict(conditions)}")
    print(f"Formats:    {dict(formats)}")
    if durations:
        total_min = sum(durations) / 60.0
        print(
            f"Duration: total={total_min:.2f} min | "
            f"min={min(durations):.2f}s | max={max(durations):.2f}s | "
            f"avg={sum(durations)/len(durations):.2f}s"
        )

    if warnings:
        print(
            f"\n[WARNING] {len(warnings)} clip(s) outside "
            f"{args.min_sec:.0f}s-{args.max_sec:.0f}s range:"
        )
        for w in warnings:
            print(f"  - {w}")

    if errors:
        print(f"\nFound {len(errors)} error(s):")
        for err in errors:
            print(f"  - {err}")
        sys.exit(1)

    print("\nALL CHECKS PASSED!")


if __name__ == "__main__":
    main()
