<div align="center">

# Khmer Voice-to-Text AI

**Group 4 · Advanced Programming for Data Science (`I5-AMS-DAS-B`) · V1 Specification**

*A Telegram demonstration around our team's fine-tuned, hosted Khmer speech recognition model — with optional, opt-in Gemini correction kept strictly separate from raw transcription.*

![Status](https://img.shields.io/badge/Status-Project%20Initialization-blue)
![Spec](https://img.shields.io/badge/Spec-V1-informational)
![Language](https://img.shields.io/badge/Language-Python-3776AB?logo=python&logoColor=white)
![Interface](https://img.shields.io/badge/Demo-Telegram%20Bot-26A5E4?logo=telegram&logoColor=white)

[Overview](#overview) · [Objectives](#project-objectives) · [Workflow](#runtime-workflow) · [Team](#team-members--responsibilities) · [Structure](#repository-structure) · [Getting Started](#getting-started--git-workflow) · [Docs](#documentation--task-index) · [Status](#current-status)

</div>

---

## Overview

Users send a short Khmer voice message (including everyday English words) to Telegram, and our team's fine-tuned speech recognition model transcribes what was spoken. If — and only if — the user explicitly grants cloud permission, Gemini can listen to the same recording alongside the draft transcript and suggest a separate correction.

| Stage | Illustrative Fictional Example |
|---|---|
| **Spoken voice note** | `ស្អែកខ្ញុំមាន meeting ម៉ោងប្រាំបីព្រឹក។` |
| **Raw ASR output** *(team model)* | `ស្អែកខ្ញុំមាន meeting ម៉ោងប្រាំពីរព្រឹក។` |
| **Optional Gemini correction** *(opt-in)* | `ស្អែកខ្ញុំមាន meeting ម៉ោងប្រាំបីព្រឹក។` |

> [!IMPORTANT]
> **Raw transcription is always independent.** The bot and speech model must work with zero Gemini credentials and make zero cloud calls unless the user explicitly opts in. Both raw and corrected transcripts remain visibly separate.

---

## Project Objectives

| Focus Area | Goal |
|---|---|
| **Consented Data & Splits** | Curate reviewed speech/transcript pairs (`33` older pilot clips, `16` new `team_dev` clips, `64` untouched `team_test` clips, plus approved public train/val data) with strict speaker and hash isolation. |
| **Fair ASR Benchmarking & Fine-Tuning** | Screen candidate speech models, fine-tune one chosen checkpoint with reproducible training logs, and preserve the exact unmodified starting checkpoint (`E0`) as the baseline. |
| **Independent Reload & Hosting** | Export the trained model package and reload it in a clean Python process, then serve it via Telegram with bounded audio checks (`<= 5 MB`, `2–30 s`, `16 kHz` mono), single-worker concurrency, and full temp-file cleanup. |
| **Controlled Evaluation** | Measure normalized and raw corpus CER (`E0` vs `E1`) on frozen tests, plus optional matched comparison of Gemini correction modes (`E2`–`E4`) on cloud-approved clips. |

---

## Runtime Workflow

```mermaid
flowchart LR
    A["Telegram Voice Note"] --> B{"Worker Free?"}
    B -- "No" --> C["Reply Busy"]
    B -- "Yes" --> D["Validate <= 5 MB, 2-30 s & Decode 16 kHz Mono"]
    D -- "Invalid / Silent" --> E["Explain Error & Clean Up"]
    D -- "Valid" --> F["Hosted Fine-Tuned ASR Model"]
    F -- "Error" --> E
    F -- "Success" --> G["Return Raw Transcript"]
    G --> H{"Opt-In Enhancement?"}
    H -- "No" --> I["Delete Temp Files"]
    H -- "Yes" --> J["Gemini Audio + Draft Check"]
    J -- "Valid JSON" --> K["Show Separate Correction"]
    J -- "Failure / Timeout" --> L["Keep Raw Text & Explain"]
    K --> I
    L --> I
```

---

## Team Members & Responsibilities

| Member | Ownership | ClickUp Track | Key Deliverables |
|---|---|---|---|
| **Vath** | Data Curation & Governance | `A1`–`A7` | Speaker plan, consent tracking, cross-review verification, train/val manifests, and locked dev/test splits |
| **Seakty** | ASR Benchmarking, Training & Scoring | `S1`–`S8` | Pilot & dev model comparisons, fine-tuning runs, model export & model card, and frozen baseline-vs-trained evaluation |
| **Chorly** | Optional Gemini Enhancement & Slides | `C1`–`C7` | Opt-in audio/draft correction with safe fallback (`raw_text` preserved), mode comparison (`E2`–`E4`), and final presentation |
| **Vitou** | Repo Setup, Bot Integration & Hosting | `V1`–`V7` | Repository setup, FFmpeg audio prep, Telegram bot workflow, independent reload check, and hosted service deployment |

> [!NOTE]
> **Shared Data Duty:** All four members contribute `20` new recordings each (`5` per condition: `clear_khmer`, `casual_khmer`, `khmer_english`, `mild_noise`) and cross-review one teammate's recordings (`Vath → Seakty → Chorly → Vitou → Vath`).

---

## Repository Structure

```text
khmer-voice-to-text-ai/
├── README.md                                  # Project overview, workflow, roles, and setup guide
├── AGENTS.md                                  # Task-to-spec mapping and engineering guardrails
├── .gitignore                                 # Excludes secrets, venvs, private audio/data, weights, and outputs
├── .env.example                               # Empty placeholders for local environment variables
├── app/                                       # Application code (audio prep, ASR loader, enhancement, Telegram bot)
├── data/                                      # Local private datasets & recordings (git-ignored)
│   └── templates/
│       └── Team_80_New_Recordings.tsv         # Tracked blank collection metadata template
├── docs/                                      # V1 specifications, architecture, experiment logs, and ClickUp plan
│   ├── 00_PROJECT_OVERVIEW.md
│   ├── 01_REQUIREMENTS_ANALYSIS.md
│   ├── 02_ARCHITECTURE.md
│   ├── 03_EXPERIMENTS_AND_DECISIONS.md
│   ├── Khmer_ASR_V1_Reference.md
│   └── Khmer_ASR_ClickUp_4_Members.csv
├── evaluation/                                # Frozen final evaluation and corpus CER scripts (outputs ignored)
├── notebooks/
│   └── Khmer_ASR_Telegram_Benchmark.ipynb     # Pilot/development 5-model benchmark notebook
├── tests/                                     # Unit & integration tests mapped to AC-01–AC-13
└── training/                                  # Fine-tuning configs, training scripts, and export tools (weights ignored)
```

> [!CAUTION]
> **Never commit private or generated artifacts:** keep `.env`, API tokens, voice recordings, filled transcript sheets, `khmer_predictions.csv` / benchmark ZIPs, executed notebook outputs, and model checkpoints out of Git. Only blank templates (in `data/templates/`) and sanitized test fixtures belong in version control.

---

## Getting Started & Git Workflow

### 1. Clone and Prepare Local Config

```bash
git clone https://github.com/Seakty/Khmer-Voice-To-Text-V1.git
cd Khmer-Voice-To-Text-V1
cp .env.example .env
```

Fill in `.env` locally only for the services you are testing. Raw ASR development must remain runnable even when `GEMINI_API_KEY` is empty.

### 2. Branch Per ClickUp Task

```bash
git checkout main
git pull origin main
git checkout -b task/<clickup-id>-<short-description>
# Example: git checkout -b task/v3-telegram-audio-prep
```

### 3. Verify Before Committing

```bash
git status
git add <specific-files>
git commit -m "[<clickup-id>] Brief summary of change"
git push -u origin task/<clickup-id>-<short-description>
```

Open a pull request against `main` for teammate review. Keep commits scoped to one ClickUp task and never push unredacted private outputs or secrets.

---

## Documentation & Task Index

| Document | Purpose | Read First For |
|---|---|---|
| [00 · Project Overview](docs/00_PROJECT_OVERVIEW.md) | Goal, user flow, and team starting points | All tasks |
| [01 · Requirements & Acceptance](docs/01_REQUIREMENTS_ANALYSIS.md) | `FR-01`–`FR-12`, limits (`5 MB`, `2–30 s`), and `AC-01`–`AC-13` | `C7`, `V7`, `S8`, all checks |
| [02 · Architecture & Interfaces](docs/02_ARCHITECTURE.md) | Module boundaries, shared JSON schema, and failure handling | `C1`, `C3`–`C5`, `V1`, `V3`, `V5`, `V6` |
| [03 · Experiments & Decisions](docs/03_EXPERIMENTS_AND_DECISIONS.md) | Open choices (`D1`–`D7`), data contract, and scoring rules | `A1`–`A7`, `S1`–`S7`, `C2`, `C6`, `V2`, `V4` |
| [V1 Combined Reference](docs/Khmer_ASR_V1_Reference.md) | Single-file readable copy of the full V1 spec | Quick offline/chat reference |
| [ClickUp 4-Member Plan](docs/Khmer_ASR_ClickUp_4_Members.csv) | 30-task schedule, owners, dates, and checklists | Task coordination |
| [Repository Guidelines](AGENTS.md) | Engineering rules and repository guardrails | Every code or doc change |

---

## Current Status

**Current status: `Project initialization`**

- [x] Repository directory layout initialized (`app/`, `data/templates/`, `docs/`, `evaluation/`, `notebooks/`, `tests/`, `training/`)
- [x] ML & privacy `.gitignore` and empty `.env.example` configured
- [x] V1 specification documents, blank `Team_80_New_Recordings.tsv` template, and pilot benchmark notebook organized
- [ ] Week 1 kickoff tasks in progress (`A1`, `S1`, `C1`, `V1`) — no application code, dependencies, training runs, or hosted services implemented yet
