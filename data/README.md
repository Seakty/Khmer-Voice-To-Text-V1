# Khmer / Khmer-English ASR Dataset (`data/`)

Standardized dataset workspace for Whisper fine-tuning and evaluation in `Khmer-Voice-To-Text-V1`.

## Directory Layout

```text
data/
├── README.md                        # Schema docs, folder rules, and PowerShell CLI commands
├── metadata/
│   ├── templates/
│   │   └── Team_80_New_Recordings.tsv   # Canonical 12-column schema template (80 team slots)
│   └── scripts_catalog.tsv              # 80-script master catalog (extensible to 160+)
├── raw/                             # IMMUTABLE original recordings (never edit or delete)
│   ├── panhavath/                   # Everyday_1..10, Food_1..10, Transportation_1..10 (+ future 50)
│   └── chorly/                      # audio_file/ (S01_01..20.wav) + 5-column source TSV
├── processed/                       # Standardized per-collector 12-column TSV + renamed audio
│   ├── vath/
│   │   ├── audio/                   # vath_001.m4a .. vath_030.m4a (up to vath_080+)
│   │   └── vath_30_recordings.tsv
│   └── chorly/
│       ├── audio/                   # chorly_001.wav .. chorly_020.wav
│       └── chorly_20_recordings.tsv
├── merged/                          # Combined team dataset ready for Whisper training/eval
│   ├── audio/                       # Combined renamed audio files
│   └── merged_50_recordings.tsv
├── scripts/                         # Modular CLI pipeline
│   ├── utils.py                     # Shared schema, NFC cleaning, indexing, duration, ffmpeg helper
│   ├── prepare_vath.py              # Dynamic catalog-driven processor (30, 50, 80, 160+ clips)
│   ├── convert_chorly.py            # Converts Chorly's 5-col TSV -> 12-col schema
│   ├── merge_datasets.py            # Merges any processed collector TSVs dynamically
│   └── validate_tsv.py              # Strict schema, file existence, 0-byte, duplicate & duration check
└── notebooks/
    └── EDA.ipynb                    # Starter notebook inspecting the latest merged TSV
```

### Folder Rules
- **`raw/` is immutable:** Never rename, overwrite, transcode, or delete files inside `data/raw/`.
- **Generated TSV format:** Every TSV under `data/processed/` and `data/merged/` MUST be UTF-8 (no BOM), use `\n` (LF) line endings, and write `audio_path` with forward slashes `/` (e.g., `audio/vath_001.m4a`).
- **Environment:** On Windows PowerShell, always run scripts from the repository root with `.\.venv\Scripts\python.exe` (do not call bare `python`).

---

## Canonical 12-Column TSV Schema

Exact column order from `data/metadata/templates/Team_80_New_Recordings.tsv`:

| # | Column | Description / Rules |
|---|---|---|
| 1 | `clip_id` | Unique ID prefixed by collector (e.g., `vath_001`, `chorly_001`) |
| 2 | `audio_path` | Relative forward-slash path from the TSV directory (e.g., `audio/vath_001.m4a`) |
| 3 | `transcript` | Non-empty Unicode NFC normalized transcript (no `\u200b`, `\ufeff`, or stray tabs/newlines) |
| 4 | `speaker_id` | Unique speaker ID across the team (e.g., `vath`, `chorly_S01`) |
| 5 | `collector` | Collector folder/name (e.g., `vath`, `chorly`, `seakty`, `vitou`) |
| 6 | `condition` | Allowed values only: `clear_khmer`, `casual_khmer`, `khmer_english`, `mild_noise` |
| 7 | `split` | Dataset split (e.g., `team_dev`, `team_test`, `team_train`) |
| 8 | `duration_sec` | Positive numeric duration in seconds, rounded to 2 decimals |
| 9 | `source` | Origin label (default: `team_recording`) |
| 10 | `consent_project` | Project consent flag (`yes` / `no` / blank if unconfirmed) |
| 11 | `consent_cloud` | Cloud processing consent flag (`yes` / `no` / blank if unconfirmed) |
| 12 | `reviewed_by` | Reviewer name/initials (blank until reviewed) |

---

## Recording & Naming Rules

### Vath's Remaining 50 Clips (31–80)
Add new recordings directly into `data/raw/panhavath/` matching the `filename_stem` column in `data/metadata/scripts_catalog.tsv` (any allowed extension: `.m4a`, `.mp3`, `.wav`, `.ogg`, `.flac`, `.aac`):

| `script_id` Range | Expected Filename Stems | Category |
|---|---|---|
| `31–40` | `Numbers_1` .. `Numbers_10` | `Numbers` |
| `41–50` | `Education_1` .. `Education_10` | `Education` |
| `51–60` | `Technology_1` .. `Technology_10` | `Technology` |
| `61–70` | `Health_1` .. `Health_10` | `Health` |
| `71–80` | `News_1` .. `News_10` | `News` |

With `--id-mode fixed` (default), `Everyday_1` stays `vath_001`, `Numbers_1` maps to `vath_031`, and `News_10` maps to `vath_080`. Re-run `prepare_vath.py --clean-old-tsv` and `merge_datasets.py --clean-old-tsv` after adding new clips.

### Adding New Teammates (`seakty`, `vitou`, etc.)
1. Put original untouched recordings (and any source TSV) in `data/raw/<collector>/`.
2. Produce a standardized 12-column TSV + `audio/` subfolder in `data/processed/<collector>/`:
   - If using `scripts_catalog.tsv` (or a custom catalog): run `prepare_vath.py --catalog <path> --raw-dir data\raw\<collector> --out-dir data\processed\<collector> --collector <collector> --speaker-id <speaker_id>`.
   - If using a 5-column TSV like Chorly's: run `convert_chorly.py --raw-dir data\raw\<collector> --out-dir data\processed\<collector> --collector <collector> --speaker-id-prefix <collector>_`.
   - Prefix `speaker_id` values (e.g., `seakty_S01`, `vitou_S01`) to avoid collisions across teammates.
3. Validate the collector TSV with `validate_tsv.py`, then run `merge_datasets.py` — it automatically picks up the latest TSV from every folder inside `data/processed/*/`.

---

## PowerShell CLI Commands

Run from the project root (`D:\ITC\Year 5\ADV-Final-Project\Khmer-Voice-To-Text-V1`):

```powershell
# 1. Process Vath's recordings (dynamic: works for 30, 50, 80, 160+)
.\.venv\Scripts\python.exe data\scripts\prepare_vath.py

# Clean old vath_*_recordings.tsv when scaling up from 30 to 80 clips:
.\.venv\Scripts\python.exe data\scripts\prepare_vath.py --clean-old-tsv

# Optional: put all clips in team_train or use sequential IDs:
.\.venv\Scripts\python.exe data\scripts\prepare_vath.py --split-mode team_train --id-mode sequential --clean-old-tsv

# 2. Convert Chorly's 5-column TSV to the canonical 12-column schema
.\.venv\Scripts\python.exe data\scripts\convert_chorly.py

# Align chorly_001..004 directly with Team_80_New_Recordings.tsv team_dev slots:
.\.venv\Scripts\python.exe data\scripts\convert_chorly.py --match-template-order --clean-old-tsv

# 3. Merge all processed collector datasets into data\merged\
.\.venv\Scripts\python.exe data\scripts\merge_datasets.py

# Merge explicit TSV files only:
.\.venv\Scripts\python.exe data\scripts\merge_datasets.py --inputs data\processed\vath\vath_30_recordings.tsv data\processed\chorly\chorly_20_recordings.tsv

# 4. Validate TSVs (strict schema, file existence, 0-byte, duplicates, duration)
.\.venv\Scripts\python.exe data\scripts\validate_tsv.py data\processed\vath\vath_30_recordings.tsv
.\.venv\Scripts\python.exe data\scripts\validate_tsv.py data\processed\chorly\chorly_20_recordings.tsv
.\.venv\Scripts\python.exe data\scripts\validate_tsv.py data\merged\merged_50_recordings.tsv
```

### Audio Format Conversion (`--to-wav`)
`--to-wav` converts clips to **16 kHz, mono, 16-bit PCM WAV** via `ffmpeg`. Currently `ffmpeg` / `ffprobe` are not required for reading durations (`mutagen` + stdlib `wave` handle `.m4a` and `.wav`), and mixed formats (`.m4a` + `.wav`) trigger a warning during `merge_datasets.py`. To enable uniform WAV conversion later, install `ffmpeg` first (e.g., `winget install Gyan.FFmpeg`), restart PowerShell, and pass `--to-wav`.

---

## GitHub vs. Google Drive Privacy Rules

Keep private recordings, filled transcripts, and dataset archives out of Git. Only pipeline code, documentation, empty-output notebooks, and blank templates belong on GitHub:

| Destination | Allowed Paths | Purpose |
|---|---|---|
| **GitHub** *(tracked)* | `data/README.md`, `data/scripts/*.py`, `data/notebooks/EDA.ipynb`, `data/metadata/templates/Team_80_New_Recordings.tsv` | Reproducible scripts, docs, starter EDA, and blank metadata template |
| **Google Drive** *(git-ignored, private)* | `data/raw/`, `data/processed/`, `data/merged/`, `data/metadata/scripts_catalog.tsv`, `data/team_merged_*.zip`, all `.m4a`/`.wav` audio, all filled `.tsv` sheets | Consented recordings and private dataset bundles for Colab training/evaluation |

---

## Packaging for Google Drive & Colab GPU

Build a Linux/Colab-safe ZIP (POSIX forward slashes `/` inside the archive) from `data/merged/` using Python's `zipfile` module:

```powershell
# Run from repo root — outputs data\team_merged_50.zip (adjust N as the team scales up)
.\.venv\Scripts\python.exe -c "
import zipfile
from pathlib import Path

merged = Path('data/merged')
tsv = sorted(merged.glob('merged_*_recordings.tsv'))[-1]
out_zip = Path('data/team_merged_50.zip')

with zipfile.ZipFile(out_zip, 'w', compression=zipfile.ZIP_DEFLATED) as zf:
    zf.write(tsv, arcname=tsv.name)
    for p in sorted((merged / 'audio').iterdir()):
        if p.is_file():
            zf.write(p, arcname=f'audio/{p.name}')
print(f'Created {out_zip} ({out_zip.stat().st_size / (1024*1024):.2f} MB)')
"
```

Recommended Google Drive layout:

```text
MyDrive/khmer-asr/
├── datasets/
│   ├── team_merged_50.zip     # Self-contained bundle (replace with train_dev + locked test after A4)
│   ├── team_test_LOCKED.zip   # Keep final team_test isolated once A4 locks splits
│   └── iany_splits.json       # Saved speaker-disjoint split IDs for sengtha/iany-khmer-voice
├── runs/                      # Colab checkpoints (saves progress across disconnects)
│   ├── run_01_iany_only/
│   └── run_02_iany_plus_team/
└── exports/                   # Final model + processor bundle for independent reload (V4 / V5)
```

Unzip onto Colab's local SSD at the start of each session (faster and more reliable than reading loose audio over Drive FUSE):

```python
!unzip -q /content/drive/MyDrive/khmer-asr/datasets/team_merged_50.zip -d /content/team_data
```

> **Note on mixed `.m4a` + `.wav`:** You do not need to convert `.m4a` locally before uploading. Google Colab already includes `ffmpeg`, so `datasets.Audio(sampling_rate=16000)` automatically decodes both 48 kHz stereo `.m4a` and 16 kHz mono `.wav` into uniform 16 kHz mono `float32` waveforms.

---

## Combining With `sengtha/iany-khmer-voice` on Colab GPU

Load [`sengtha/iany-khmer-voice`](https://huggingface.co/datasets/sengtha/iany-khmer-voice) (~5,629 clips, ~5.3 h, 79 anonymous speakers, 16 kHz mono WAV, `CC-BY-SA-4.0`) directly from Hugging Face Hub and merge it **inside Colab via `datasets`** — do **not** copy those ~5,600 clips into your local `data/` directory.

Key safeguards (aligned with `docs/03_EXPERIMENTS_AND_DECISIONS.md`):
- **Speaker-disjoint splitting:** `iany-khmer-voice` ships a single `train` split on Hugging Face. Split by its `speaker` column (~80% `public_train` / ~10% `public_val` / ~10% `public_test`, fixed seed saved to `iany_splits.json`) — never use a random row split.
- **Strict split isolation:** Never include `team_dev` or `team_test` in training. Only a dedicated, speaker-disjoint `team_train` subset may be combined with `public_train`.
- **Weighted mixing (`interleave_datasets`):** Mix ~85–90% `public_train` with ~10–15% `team_train` so ~50–80 team clips are not drowned out by ~4,500 public clips, while preserving broad Khmer speaker diversity and reducing catastrophic forgetting.
- **30-second Whisper & bot window (`2–30 s`):** Filter out or handle clips `> 30 s` before training/evaluation, and apply the same Unicode NFC `clean_transcript()` normalization (strip `\u200b` / `\ufeff`, collapse whitespace) to both datasets.
- **Overlap disclosure (`D3`):** `sengtha/iany-khmer-voice` and candidate checkpoint `sengtha/whisper-base-khmer` share the same author (`sengtha`). If using `sengtha/whisper-base-khmer` as `E0`, disclose potential prior exposure and rely on your frozen `team_test` for unbiased `E0` vs `E1` scoring.
- **2-run Colab T4 recipe:**
  1. **Run 1 (`iany` only):** Fine-tune from `E0` on `public_train` as a clean baseline and record `public_val` + `team_dev` CER.
  2. **Run 2 (`iany` + weighted `team_train`):** Fine-tune from the **same `E0`** with the 85/15 weighted mix and compare `team_dev` CER (especially `khmer_english`).
  - Use `fp16=True`, `gradient_checkpointing=True`, checkpoint every 200 steps to `MyDrive/khmer-asr/runs/` (`save_total_limit=2`), and select the best checkpoint by validation CER (`load_best_model_at_end=True`, `greater_is_better=False`).
