r"""
Merge standardized collector TSV datasets into data/merged/.

Automatically discovers the latest TSV inside each collector folder under
data/processed/*/ (or accepts explicit --inputs paths).

Usage:
    .\.venv\Scripts\python.exe data\scripts\merge_datasets.py
    .\.venv\Scripts\python.exe data\scripts\merge_datasets.py --inputs data\processed\vath\vath_30_recordings.tsv data\processed\chorly\chorly_20_recordings.tsv
"""

from __future__ import annotations

import argparse
import shutil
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
    convert_to_wav_16k,
    ensure_ffmpeg,
    find_latest_tsv,
    get_duration_sec,
    handle_existing_tsvs,
    read_tsv,
    to_posix_relpath,
    write_tsv,
)


def discover_input_tsvs(processed_dir: Path) -> list[Path]:
    """Find the latest TSV file inside each subdirectory of processed_dir."""
    if not processed_dir.exists():
        raise FileNotFoundError(f"Processed directory not found: {processed_dir}")

    discovered: list[Path] = []
    for subdir in sorted(p for p in processed_dir.iterdir() if p.is_dir()):
        all_tsvs = sorted(p for p in subdir.glob("*.tsv") if p.is_file())
        if not all_tsvs:
            continue
        latest = find_latest_tsv(subdir, "*.tsv")
        if latest is None:
            continue
        if len(all_tsvs) > 1:
            names = ", ".join(p.name for p in all_tsvs)
            print(
                f"[WARNING] Multiple TSVs in {subdir}: {names}. "
                f"Using latest: {latest.name}"
            )
        discovered.append(latest)

    if not discovered:
        raise FileNotFoundError(f"No collector TSV files found under {processed_dir}/*/")
    return discovered


def main() -> None:
    configure_utf8_stdio()
    parser = argparse.ArgumentParser(
        description="Merge standardized 12-column collector TSV datasets."
    )
    parser.add_argument("--processed-dir", type=Path, default=Path("data/processed"))
    parser.add_argument(
        "--inputs",
        nargs="+",
        type=Path,
        default=None,
        help="Explicit list of collector TSV paths to merge.",
    )
    parser.add_argument("--out-dir", type=Path, default=Path("data/merged"))
    parser.add_argument("--audio-prefix", type=str, default="audio")
    parser.add_argument(
        "--to-wav",
        action="store_true",
        help="Convert all merged audio to 16 kHz mono 16-bit PCM WAV via ffmpeg.",
    )
    parser.add_argument(
        "--clean-old-tsv",
        action="store_true",
        help="Remove older merged_*_recordings.tsv files in --out-dir.",
    )
    args = parser.parse_args()

    if args.to_wav:
        ensure_ffmpeg()

    input_tsvs = args.inputs if args.inputs else discover_input_tsvs(args.processed_dir)

    # First pass: validate all schemas, duplicates, and source audio files before writing output.
    staged: list[tuple[Path, dict[str, str]]] = []
    seen_clip_ids: dict[str, Path] = {}
    seen_dst_paths: dict[str, str] = {}
    errors: list[str] = []
    input_counts: list[tuple[Path, int]] = []

    for tsv_path in input_tsvs:
        if not tsv_path.exists():
            errors.append(f"Input TSV not found: {tsv_path}")
            continue

        fieldnames, rows = read_tsv(tsv_path)
        if fieldnames != TSV_COLUMNS:
            errors.append(
                f"{tsv_path}: schema mismatch. Expected {TSV_COLUMNS}, got {fieldnames}"
            )
            continue

        input_counts.append((tsv_path, len(rows)))
        base_dir = tsv_path.parent

        for line_no, row in enumerate(rows, start=2):
            cid = (row.get("clip_id") or "").strip()
            audio_rel = (row.get("audio_path") or "").strip()
            transcript = (row.get("transcript") or "").strip()
            condition = (row.get("condition") or "").strip()

            if not cid:
                errors.append(f"{tsv_path}:{line_no}: empty clip_id")
                continue
            if cid in seen_clip_ids:
                errors.append(
                    f"{tsv_path}:{line_no}: duplicate clip_id '{cid}' "
                    f"(already seen in {seen_clip_ids[cid]})"
                )
                continue
            seen_clip_ids[cid] = tsv_path

            if not transcript:
                errors.append(f"{tsv_path}:{line_no} ({cid}): empty transcript")
            if condition not in ALLOWED_CONDITIONS:
                errors.append(
                    f"{tsv_path}:{line_no} ({cid}): invalid condition '{condition}'"
                )
            if not audio_rel:
                errors.append(f"{tsv_path}:{line_no} ({cid}): empty audio_path")
                continue

            src_audio = base_dir / audio_rel.replace("\\", "/")
            if not src_audio.exists():
                errors.append(f"{tsv_path}:{line_no} ({cid}): missing audio file -> {src_audio}")
                continue
            if src_audio.stat().st_size == 0:
                errors.append(f"{tsv_path}:{line_no} ({cid}): 0-byte audio file -> {src_audio}")
                continue

            ext = ".wav" if args.to_wav else src_audio.suffix.lower()
            dst_rel = to_posix_relpath(args.audio_prefix, f"{cid}{ext}")
            if dst_rel in seen_dst_paths:
                errors.append(
                    f"{tsv_path}:{line_no} ({cid}): duplicate destination audio_path '{dst_rel}' "
                    f"(conflicts with {seen_dst_paths[dst_rel]})"
                )
                continue
            seen_dst_paths[dst_rel] = cid

            staged.append((src_audio, row))

    if errors:
        print(f"Merge aborted with {len(errors)} error(s):")
        for err in errors:
            print(f"  - {err}")
        sys.exit(1)

    out_audio_dir = args.out_dir / args.audio_prefix
    out_audio_dir.mkdir(parents=True, exist_ok=True)

    merged_rows: list[dict[str, str]] = []
    ext_counts: Counter[str] = Counter()

    for src_audio, row in staged:
        cid = row["clip_id"].strip()
        ext = ".wav" if args.to_wav else src_audio.suffix.lower()
        dst_filename = f"{cid}{ext}"
        dst_audio = out_audio_dir / dst_filename

        if args.to_wav:
            convert_to_wav_16k(src_audio, dst_audio)
        else:
            shutil.copy2(src_audio, dst_audio)

        ext_counts[ext] += 1

        dur_raw = (row.get("duration_sec") or "").strip()
        if args.to_wav or not dur_raw:
            dur_val = get_duration_sec(dst_audio)
            dur_str = "" if dur_val is None else f"{dur_val:.2f}"
        else:
            dur_str = f"{float(dur_raw):.2f}"

        out_row = {col: (row.get(col) or "") for col in TSV_COLUMNS}
        out_row["audio_path"] = to_posix_relpath(args.audio_prefix, dst_filename)
        out_row["duration_sec"] = dur_str
        merged_rows.append(out_row)

    out_tsv = args.out_dir / f"merged_{len(merged_rows)}_recordings.tsv"
    write_tsv(merged_rows, out_tsv, fieldnames=TSV_COLUMNS)
    handle_existing_tsvs(
        args.out_dir,
        "merged_*_recordings.tsv",
        out_tsv,
        clean_old=args.clean_old_tsv,
    )

    print("Merged input TSVs:")
    for path, count in input_counts:
        print(f"  - {path} ({count} rows)")
    print(f"\nTotal rows merged: {len(merged_rows)}")
    print(f"Collectors: {dict(Counter(r['collector'] for r in merged_rows))}")
    print(f"Conditions: {dict(Counter(r['condition'] for r in merged_rows))}")
    print(f"Splits:     {dict(Counter(r['split'] for r in merged_rows))}")
    print(f"Extensions: {dict(ext_counts)}")
    print(f"TSV saved:   {out_tsv}")
    print(f"Audio saved: {out_audio_dir}")

    if len(ext_counts) > 1 and not args.to_wav:
        exts = ", ".join(sorted(ext_counts))
        print(
            f"\n[WARNING] Mixed audio formats detected ({exts}). "
            "Install ffmpeg and re-run with --to-wav if you want uniform 16 kHz mono WAV."
        )


if __name__ == "__main__":
    main()
