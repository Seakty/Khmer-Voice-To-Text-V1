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
