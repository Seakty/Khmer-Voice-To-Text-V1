"""Shared schema, text normalization, audio indexing, duration, and TSV helpers."""

from __future__ import annotations

import csv
import re
import shutil
import subprocess
import sys
import unicodedata
import wave
from pathlib import Path
from typing import Iterable, Sequence

# Canonical 12-column schema from Team_80_New_Recordings.tsv
TSV_COLUMNS: list[str] = [
    "clip_id",
    "audio_path",
    "transcript",
    "speaker_id",
    "collector",
    "condition",
    "split",
    "duration_sec",
    "source",
    "consent_project",
    "consent_cloud",
    "reviewed_by",
]

ALLOWED_CONDITIONS: set[str] = {
    "clear_khmer",
    "casual_khmer",
    "khmer_english",
    "mild_noise",
}

ALLOWED_AUDIO_EXTS: set[str] = {
    ".mp3",
    ".wav",
    ".m4a",
    ".ogg",
    ".flac",
    ".aac",
}


def configure_utf8_stdio() -> None:
    """Reconfigure stdout/stderr to UTF-8 so Khmer text prints safely on Windows."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def clean_transcript(text: str) -> str:
    """Normalize Khmer + English text safely for TSV storage and ASR training."""
    text = unicodedata.normalize("NFC", text)
    text = text.replace("\u200b", "").replace("\ufeff", "")
    return re.sub(r"\s+", " ", text).strip()


def index_audio_by_stem(folder: Path) -> dict[str, Path]:
    """Recursively scan folder and map lowercase filename stem -> audio Path."""
    if not folder.exists():
        raise FileNotFoundError(f"Audio folder not found: {folder}")

    audio_map: dict[str, Path] = {}
    for p in sorted(folder.rglob("*")):
        if p.is_file() and p.suffix.lower() in ALLOWED_AUDIO_EXTS:
            key = p.stem.lower()
            if key in audio_map:
                print(
                    f"[WARNING] Duplicate stem '{p.stem}': "
                    f"keeping {audio_map[key]}, ignoring {p}"
                )
            else:
                audio_map[key] = p
    return audio_map


def get_duration_sec(audio_path: Path) -> float | None:
    """Read audio duration in seconds via mutagen, wave (for WAV), or ffprobe."""
    try:
        from mutagen import File as MutagenFile

        audio = MutagenFile(str(audio_path))
        # Note: check `is not None` explicitly because tagless MP4 objects are falsy dicts.
        if audio is not None and audio.info is not None:
            return round(float(audio.info.length), 2)
    except Exception:
        pass

    if audio_path.suffix.lower() == ".wav":
        try:
            with wave.open(str(audio_path), "rb") as wf:
                rate = wf.getframerate()
                if rate > 0:
                    return round(wf.getnframes() / float(rate), 2)
        except Exception:
            pass

    ffprobe = shutil.which("ffprobe")
    if ffprobe:
        try:
            cmd = [
                ffprobe,
                "-v",
                "error",
                "-show_entries",
                "format=duration",
                "-of",
                "default=noprint_wrappers=1:nokey=1",
                str(audio_path),
            ]
            out = subprocess.check_output(
                cmd, text=True, stderr=subprocess.DEVNULL
            ).strip()
            return round(float(out), 2)
        except Exception:
            pass

    return None


def ensure_ffmpeg() -> str:
    """Return path to ffmpeg executable or raise RuntimeError with install hint."""
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError(
            "ffmpeg not found on PATH. Install ffmpeg "
            "(e.g., `winget install Gyan.FFmpeg`) before using --to-wav."
        )
    return ffmpeg


def convert_to_wav_16k(src: Path, dst: Path) -> None:
    """Convert audio file to 16 kHz, mono, 16-bit PCM WAV via ffmpeg."""
    ffmpeg = ensure_ffmpeg()
    dst.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        ffmpeg,
        "-y",
        "-i",
        str(src),
        "-ac",
        "1",
        "-ar",
        "16000",
        "-sample_fmt",
        "s16",
        str(dst),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def to_posix_relpath(prefix: str, filename: str) -> str:
    """Join a relative audio folder prefix and filename using forward slashes."""
    clean_prefix = prefix.replace("\\", "/").strip("/")
    clean_name = filename.replace("\\", "/").lstrip("/")
    if not clean_prefix:
        return clean_name
    return f"{clean_prefix}/{clean_name}"


def write_tsv(
    rows: Iterable[dict[str, str]],
    path: Path,
    fieldnames: Sequence[str] = TSV_COLUMNS,
) -> None:
    """Write rows to a UTF-8 (no BOM) TSV with LF line endings and forward-slash audio_path."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=fieldnames,
            delimiter="\t",
            lineterminator="\n",
            extrasaction="ignore",
        )
        writer.writeheader()
        for row in rows:
            out_row = {col: ("" if row.get(col) is None else str(row.get(col))) for col in fieldnames}
            if "audio_path" in out_row and out_row["audio_path"]:
                out_row["audio_path"] = out_row["audio_path"].replace("\\", "/")
            writer.writerow(out_row)


def read_tsv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    """Read a TSV file using UTF-8 (handling optional BOM) and return (fieldnames, rows)."""
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        fieldnames = list(reader.fieldnames or [])
        rows = list(reader)
    return fieldnames, rows


def find_latest_tsv(folder: Path, pattern: str = "*.tsv") -> Path | None:
    """Return the most recently modified matching TSV directly inside folder, or None."""
    if not folder.exists() or not folder.is_dir():
        return None
    candidates = [p for p in folder.glob(pattern) if p.is_file()]
    if not candidates:
        return None
    candidates.sort(key=lambda p: (p.stat().st_mtime, p.name), reverse=True)
    return candidates[0]


def handle_existing_tsvs(
    folder: Path,
    pattern: str,
    keep: Path,
    clean_old: bool = False,
) -> None:
    """Warn about or remove older matching TSV files in folder."""
    keep_resolved = keep.resolve()
    older = sorted(
        p for p in folder.glob(pattern)
        if p.is_file() and p.resolve() != keep_resolved
    )
    if not older:
        return

    if clean_old:
        for p in older:
            p.unlink()
            print(f"[CLEAN] Removed old TSV: {p}")
    else:
        names = ", ".join(p.name for p in older)
        print(
            f"[WARNING] Multiple TSV files found in {folder}: {names} "
            "(pass --clean-old-tsv to remove older files)."
        )
