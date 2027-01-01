# Data Preparation (`data/`)

Guide for turning consented Khmer–English team recordings (`team_merged_50.zip` on Google Drive) into a clean, leak-free Hugging Face `DatasetDict` for fine-tuning **`Thareah/Tha-ASR`** using [`notebooks/Data_Preparation.ipynb`](../notebooks/Data_Preparation.ipynb) on Google Colab (T4 GPU).

---

## Quick Load for Fine-Tuning (Colab Notebook 2)

> **Important:** Pin `"datasets<4.0.0"` to avoid TorchCodec decoding crashes in Colab.

```python
!pip install -q "datasets<4.0.0" soundfile librosa transformers accelerate peft jiwer

from google.colab import drive
from datasets import load_from_disk

drive.mount("/content/drive")
ds = load_from_disk("/content/drive/MyDrive/khmer-asr/prepared_dataset")
print(ds)
```

Key training rules from Step 6 of `notebooks/Data_Preparation.ipynb`:
- **Baseline eval first:** Score raw `Thareah/Tha-ASR` CER on `test_khmer` and `test_codeswitch` (`max_new_tokens=440`, NFC + space/zero-width normalized CER) before fine-tuning.
- **In-memory upsampling:** `team_merged_50` is stored at **1x** on Drive; upsample it **5x–8x** in memory inside `train` only.
- **Source-specific augmentation (`train` only, zero augmentation on Val/Test):** heavy on `codeswitch_tts_llm` (noise/reverb/speed/phone filter), moderate on `team_merged_50`, light on `iany_khmer_voice`.
- **Gentle fine-tuning:** Use LoRA or low-LR full fine-tuning (`LR <= 5e-6`, `bf16`/`fp16`) to avoid catastrophic forgetting.

---

## Inside `notebooks/Data_Preparation.ipynb`

Upload `team_merged_50.zip` to `MyDrive/khmer-asr/team_merged_50.zip`, open [`notebooks/Data_Preparation.ipynb`](../notebooks/Data_Preparation.ipynb) in Colab (T4 GPU), and run Steps 1–6 in order:

| Step | What It Does | Output |
|---|---|---|
| **Step 1** | Mount Google Drive, pin `datasets<4.0.0`, install deps, verify GPU/`ffmpeg`/ZIP | `/content/work` ready |
| **Step 2** | Unzip `team_merged_<N>.zip` and audit formats, durations & `Thareah/Tha-ASR` token lengths | Flags clips `> 15s` or `> 360` tokens |
| **Step 3A** | Standardize team clips to 16 kHz, mono, 16-bit PCM WAV with `parent_id` & `speaker_id` | `/content/work/team_wav16k_full` |
| **Step 3B** | Split long clips at Silero VAD silence pauses (RMS energy fallback) to `<= 14.8s` | `/content/work/team_wav16k_split` |
| **Step 3C** | Globally align gold transcripts with greedy `Thareah/Tha-ASR` anchors on Khmer/English boundaries | `MyDrive/khmer-asr/team_split_review.tsv` |
| **Step 3D** | Spot-check the 5 lowest-confidence split chunks, apply optional `MANUAL_FIXES` | Verified `df_team_clean` |
| **Step 4A** | Inspect `sengtha/iany-khmer-voice` metadata & sample 1,400 stratified `Panhapich/khmer-english-codeswitch-tts-llm` clips | Filtered metadata + 1,400 TTS clips |
| **Step 4B** | Batch-download `sengtha/iany-khmer-voice` WAVs via Git LFS (avoids HF rate limits) | Verified local `iany` WAVs |
| **Step 5** | NFC normalize, build zero-leakage splits & embed 16 kHz WAV bytes into Arrow | `DatasetDict` in RAM |
| **Step 6** | Atomic two-step save to Drive, cold reload check & write handoff docs | `MyDrive/khmer-asr/prepared_dataset/` + `DATASET_README.md` + `dataset_summary.json` |

### Zero-Leakage Splits

| Split | Sources | Isolation Rule |
|---|---|---|
| `train` | `iany_khmer_voice` + `team_merged_50` (70% parents) + `codeswitch_tts_llm` (1,400 clips) | Disjoint speakers (`iany`) & disjoint `parent_id` (`team`) |
| `validation` | `iany_khmer_voice` only | Held-out speakers, zero synthetic TTS |
| `test_khmer` | `iany_khmer_voice` only | Held-out speakers, zero synthetic TTS |
| `test_codeswitch` | `team_merged_50` (30% parents per speaker) | Disjoint `parent_id`, zero synthetic TTS |

---

## Google Drive Layout & Git Privacy Rules

```text
MyDrive/khmer-asr/
├── team_merged_50.zip         # Uploaded consented team bundle
├── team_split_review.tsv      # Saved by Step 3C / updated by Step 3D
├── prepared_dataset/          # Atomic DatasetDict output (Step 6)
├── DATASET_README.md          # Generated handoff doc for Notebook 2
└── dataset_summary.json       # Generated split & duration stats
```

| Destination | Allowed Paths | Purpose |
|---|---|---|
| **GitHub** *(tracked)* | `data/README.md`, `data/templates/Team_80_New_Recordings.tsv`, `notebooks/Data_Preparation.ipynb` *(empty outputs)* | Docs, blank template, and reproducible Colab pipeline |
| **Google Drive / Local** *(git-ignored, private)* | Raw/processed/merged audio, filled TSVs, ZIP bundles, checkpoints, executed notebook outputs | Consented recordings and generated artifacts |

---

## Canonical 12-Column Team TSV Schema

Exact column order from [`data/templates/Team_80_New_Recordings.tsv`](templates/Team_80_New_Recordings.tsv):

| # | Column | Rule |
|---|---|---|
| 1 | `clip_id` | Unique ID prefixed by collector (`vath_001`, `chorly_001`) |
| 2 | `audio_path` | Relative forward-slash path (`audio/vath_001.m4a`) |
| 3 | `transcript` | Non-empty Unicode NFC text (no `\u200b`, `\ufeff`, tabs, or newlines) |
| 4 | `speaker_id` | Unique speaker ID across the team (`vath`, `chorly_S01`) |
| 5 | `collector` | Collector name (`vath`, `chorly`, `seakty`, `vitou`) |
| 6 | `condition` | `clear_khmer`, `casual_khmer`, `khmer_english`, or `mild_noise` |
| 7 | `split` | `team_dev`, `team_test`, or `team_train` |
| 8 | `duration_sec` | Positive duration in seconds (2 decimals) |
| 9 | `source` | Origin label (default: `team_recording`) |
| 10 | `consent_project` | `yes` / `no` / blank if unconfirmed |
| 11 | `consent_cloud` | `yes` / `no` / blank if unconfirmed |
| 12 | `reviewed_by` | Reviewer name/initials (blank until reviewed) |

Format rules: UTF-8 (no BOM), LF (`\n`) line endings, forward slashes `/` in `audio_path`, and never commit private audio, filled TSVs, ZIPs, or executed notebook outputs.
