r"""
Convert Chorly's 5-column TSV recordings into the canonical 12-column schema.

Default paths are relative to the repository root:
    .\.venv\Scripts\python.exe data\scripts\convert_chorly.py
    .\.venv\Scripts\python.exe data\scripts\convert_chorly.py --match-template-order
"""

from __future__ import annotations

import argparse
import shutil
import sys
from collections import Counter, defaultdict
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from utils import (
    ALLOWED_AUDIO_EXTS,
    TSV_COLUMNS,
    clean_transcript,
    configure_utf8_stdio,
    convert_to_wav_16k,
    ensure_ffmpeg,
    get_duration_sec,
    handle_existing_tsvs,
    index_audio_by_stem,
    read_tsv,
    to_posix_relpath,
    write_tsv,
)

REQUIRED_INPUT_COLS = ["audio_file", "speaker_id", "category", "transcript"]

CONDITION_MAP: dict[str, str] = {
    "clear_khmer": "clear_khmer",
    "casual_khmer": "casual_khmer",
    "khmer_english": "khmer_english",
    "mild_noise": "mild_noise",
    "noisy_khmer": "mild_noise",
}

CANONICAL_CONDITION_ORDER: list[str] = [
    "clear_khmer",
    "casual_khmer",
    "khmer_english",
    "mild_noise",
]


def resolve_input_tsv(raw_dir: Path, input_tsv: Path | None) -> Path:
    """Resolve explicit --input-tsv or auto-discover the single TSV inside raw_dir."""
    if input_tsv is not None:
        if not input_tsv.exists():
            raise FileNotFoundError(f"Input TSV not found: {input_tsv}")
        return input_tsv

    candidates = sorted(p for p in raw_dir.glob("*.tsv") if p.is_file())
    if not candidates:
        raise FileNotFoundError(f"No .tsv file found in {raw_dir}")
    if len(candidates) > 1:
        names = ", ".join(p.name for p in candidates)
        raise ValueError(
            f"Multiple .tsv files found in {raw_dir}: {names}. Specify one with --input-tsv."
        )
    return candidates[0]


def extract_stem(audio_file_value: str) -> str:
    """Extract stem from audio_file column, handling hidden/omitted extensions."""
    raw = audio_file_value.strip().replace("\\", "/")
    p = Path(raw)
    if p.suffix.lower() in ALLOWED_AUDIO_EXTS:
        return p.stem
    return p.name


def main() -> None:
    configure_utf8_stdio()
    parser = argparse.ArgumentParser(
        description="Convert Chorly's 5-column TSV to the canonical 12-column template schema."
    )
    parser.add_argument("--raw-dir", type=Path, default=Path("data/raw/chorly"))
    parser.add_argument("--input-tsv", type=Path, default=None)
    parser.add_argument("--audio-dir", type=Path, default=None)
    parser.add_argument("--out-dir", type=Path, default=Path("data/processed/chorly"))
    parser.add_argument("--audio-prefix", type=str, default="audio")
    parser.add_argument("--collector", type=str, default="chorly")
    parser.add_argument("--speaker-id-prefix", type=str, default="chorly_")
    parser.add_argument("--source", type=str, default="team_recording")
    parser.add_argument("--consent-project", type=str, default="")
    parser.add_argument("--consent-cloud", type=str, default="")
    parser.add_argument("--reviewed-by", type=str, default="")
    parser.add_argument("--dev-per-condition", type=int, default=1)
    parser.add_argument(
        "--match-template-order",
        action="store_true",
        help=(
            "Order output IDs so chorly_001..004 are the 4 team_dev slots "
            "(clear_khmer, casual_khmer, khmer_english, mild_noise) followed by team_test "
            "grouped by condition, matching Team_80_New_Recordings.tsv."
        ),
    )
    parser.add_argument(
        "--to-wav",
        action="store_true",
        help="Convert audio to 16 kHz mono 16-bit PCM WAV via ffmpeg.",
    )
    parser.add_argument(
        "--clean-old-tsv",
        action="store_true",
        help="Remove older <collector>_*_recordings.tsv files in --out-dir.",
    )
    args = parser.parse_args()

    if args.to_wav:
        ensure_ffmpeg()

    input_tsv = resolve_input_tsv(args.raw_dir, args.input_tsv)
    audio_dir = args.audio_dir
    if audio_dir is None:
        candidate = args.raw_dir / "audio_file"
        audio_dir = candidate if candidate.exists() else args.raw_dir

    fieldnames, raw_rows = read_tsv(input_tsv)
    missing_cols = [c for c in REQUIRED_INPUT_COLS if c not in fieldnames]
    if missing_cols:
        raise ValueError(f"Input TSV {input_tsv} is missing required columns: {missing_cols}")

    audio_map = index_audio_by_stem(audio_dir)

    records: list[dict[str, object]] = []
    matched_stems: set[str] = set()
    cond_seen: dict[str, int] = defaultdict(int)

    for idx, row in enumerate(raw_rows, start=2):
        raw_audio_name = (row.get("audio_file") or "").strip()
        if not raw_audio_name:
            raise ValueError(f"Line {idx}: empty audio_file value in {input_tsv}")

        stem = extract_stem(raw_audio_name)
        src = audio_map.get(stem.lower())
        if src is None:
            raise FileNotFoundError(
                f"Line {idx}: audio file for '{raw_audio_name}' (stem '{stem}') "
                f"not found under {audio_dir}"
            )
        matched_stems.add(stem.lower())

        raw_category = (row.get("category") or "").strip()
        condition = CONDITION_MAP.get(raw_category.lower())
        if condition is None:
            raise ValueError(
                f"Line {idx}: unknown category '{raw_category}'. "
                f"Allowed values: {sorted(CONDITION_MAP)}"
            )

        raw_speaker = (row.get("speaker_id") or "").strip()
        if args.speaker_id_prefix and raw_speaker and not raw_speaker.startswith(args.speaker_id_prefix):
            speaker_id = f"{args.speaker_id_prefix}{raw_speaker}"
        else:
            speaker_id = raw_speaker

        transcript = clean_transcript(row.get("transcript") or "")
        if not transcript:
            raise ValueError(f"Line {idx}: empty transcript for '{raw_audio_name}'")

        split = "team_dev" if cond_seen[condition] < args.dev_per_condition else "team_test"
        cond_seen[condition] += 1

        records.append(
            {
                "orig_idx": idx,
                "src": src,
                "speaker_id": speaker_id,
                "condition": condition,
                "split": split,
                "transcript": transcript,
            }
        )

    if args.match_template_order:
        cond_rank = {c: i for i, c in enumerate(CANONICAL_CONDITION_ORDER)}
        split_rank = {"team_dev": 0, "team_test": 1}
        records.sort(
            key=lambda r: (
                split_rank.get(str(r["split"]), 99),
                cond_rank.get(str(r["condition"]), 99),
                int(r["orig_idx"]),
            )
        )

    out_audio_dir = args.out_dir / args.audio_prefix
    out_audio_dir.mkdir(parents=True, exist_ok=True)

    tsv_rows: list[dict[str, str]] = []
    out_of_range: list[tuple[str, float]] = []

    for i, rec in enumerate(records, start=1):
        src = rec["src"]
        assert isinstance(src, Path)
        clip_id = f"{args.collector}_{i:03d}"
        ext = ".wav" if args.to_wav else src.suffix.lower()
        dst_filename = f"{clip_id}{ext}"
        dst_path = out_audio_dir / dst_filename

        if args.to_wav:
            convert_to_wav_16k(src, dst_path)
        else:
            shutil.copy2(src, dst_path)

        duration = get_duration_sec(dst_path)
        if duration is not None and (duration < 15.0 or duration > 30.0):
            out_of_range.append((clip_id, duration))

        tsv_rows.append(
            {
                "clip_id": clip_id,
                "audio_path": to_posix_relpath(args.audio_prefix, dst_filename),
                "transcript": str(rec["transcript"]),
                "speaker_id": str(rec["speaker_id"]),
                "collector": args.collector,
                "condition": str(rec["condition"]),
                "split": str(rec["split"]),
                "duration_sec": "" if duration is None else f"{duration:.2f}",
                "source": args.source,
                "consent_project": args.consent_project,
                "consent_cloud": args.consent_cloud,
                "reviewed_by": args.reviewed_by,
            }
        )

    out_tsv = args.out_dir / f"{args.collector}_{len(tsv_rows)}_recordings.tsv"
    write_tsv(tsv_rows, out_tsv, fieldnames=TSV_COLUMNS)
    handle_existing_tsvs(
        args.out_dir,
        f"{args.collector}_*_recordings.tsv",
        out_tsv,
        clean_old=args.clean_old_tsv,
    )

    extra_audio = sorted(p.name for k, p in audio_map.items() if k not in matched_stems)
    print(f"Converted {len(tsv_rows)} rows from {input_tsv}")
    print(f"Speakers:   {dict(Counter(r['speaker_id'] for r in tsv_rows))}")
    print(f"Conditions: {dict(Counter(r['condition'] for r in tsv_rows))}")
    print(f"Splits:     {dict(Counter(r['split'] for r in tsv_rows))}")
    print(f"Template order: {args.match_template_order}")
    print(f"TSV saved:   {out_tsv}")
    print(f"Audio saved: {out_audio_dir}")

    if extra_audio:
        print(f"\n[WARNING] {len(extra_audio)} unmatched audio file(s) in {audio_dir}:")
        for name in extra_audio:
            print(f"  - {name}")

    if out_of_range:
        print("\n[WARNING] Clips outside 15s-30s range:")
        for cid, dur in out_of_range:
            print(f"  - {cid}: {dur:.2f}s")


if __name__ == "__main__":
    main()
