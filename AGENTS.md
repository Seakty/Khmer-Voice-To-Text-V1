# Working on STT-AI

**Group 4 · V1 · 16 December 2026**  
Build one hosted Khmer–English speech recognizer for short Telegram voice notes. Keep the words and scripts the speaker used. The team chose `Thareah/Tha-ASR` for code-switching. The reference implementation is the [Tha-ASR notebook](notebooks/STT_AI_Tha_ASR_V1.ipynb).

## Start here

Read the [one-page overview](docs/00_PROJECT_OVERVIEW.md) and the section relevant to the task. Inspect the actual implementation before adding files. Proposed module names are examples.

| Work | Owner | Read first | Leave evidence |
|---|---|---|---|
| Find data and check overlap | Vath | [Data handoff](docs/03_EXPERIMENTS_AND_DECISIONS.md) · FR-01 | Candidate links before preprocessing. Then source terms, split counts and AC-01–02. |
| Pin, train and compare | Seakty | [Experiment record](docs/03_EXPERIMENTS_AND_DECISIONS.md) · FR-03, 04, 08, 09 | Revision, changed weights, validation, frozen comparison. AC-03, 04, 11. |
| Integrate, reload and host | Vitou with Seakty | [Interfaces](docs/02_ARCHITECTURE.md) · FR-02, 05–07, 10, 11 | Correct chat, failure handling, independent reload and live evidence. AC-04–08, 12. |
| Check mixed speech and prepare the demo | Chorly | [Acceptance checks](docs/01_REQUIREMENTS_ANALYSIS.md) · FR-08, 10, 12 | Reviewed examples and English-term errors. AC-05, 06, 11, 13. AC-09–10 only for optional Gemini. |

Use ClickUp for ownership and dates. Existing S3 evidence is the 38-clip pilot. S4 now pins the chosen revision and checks readiness. A3–A5 cover new data and its splits. The old 20-clips-per-person tasks A2, S2, C2 and V2 no longer block V1. Earlier proposals, combined references, templates and notebooks are historical where they disagree with these specs.

## Decisions to preserve

- Keep **one** training path. Use Transformers and PEFT LoRA in a Colab GPU runtime from VS Code, subject to the teacher accepting the adapter format. Keep the pinned, unmodified Tha-ASR as the comparison model. Never select the first row of a leaderboard automatically.
- Use the 38 Telegram clips for development only. Keep new train, validation and test material separate. Only train on approved training pairs. Keep test data closed until the model, decoding and scoring are frozen. Never select a model or prompt on final results.
- Leave `TRAIN = False` and `FINAL_TEST = False` in committed notebooks. A documentation or bot task does not authorize training, test scoring, a public upload or deployment.
- Keep the loader usable without Telegram or Gemini. Preserve the exact raw text. No translation, automatic correction or training on user uploads. Gemini is an optional, separately labeled suggestion with explicit permission for the individual recording.
- Keep audio, references, predictions, credentials, private manifests, outputs and model artifacts out of Git and public task comments. Use fictional fixtures for coding and redact logs. Do not send private examples to coding assistants.
- Defer Unsloth, multi-model training, augmentation experiments, extra services, summaries and task automation. Do not invent a dataset, revision, host, score or training outcome.

## Make one testable change

1. Identify the relevant [FR and AC IDs](docs/01_REQUIREMENTS_ANALYSIS.md). Reuse the existing project setup and [interface](docs/02_ARCHITECTURE.md).
2. Check one normal path and one relevant failure path. A fake response must be visibly labeled. It cannot prove real ASR, hosting or an accuracy gain.
3. Update 01 for behavior, 02 for interfaces and 03 for measured decisions. Keep 00 brief. Record exactly which commands ran, what passed, what is pending and which files changed.

**Example task** · Connect Telegram input to a temporary transcriber. Test a valid mixed-language note, excessive length and cleanup after a timeout. Report which checks still need the trained release. Leave the training code and Gemini unchanged.
