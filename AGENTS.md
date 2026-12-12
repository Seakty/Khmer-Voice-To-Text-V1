# Working on Khmer Voice-to-Text AI

**Group 4 · V1**  
Build a Telegram demonstration around the team’s own fine-tuned, hosted Khmer speech model. Keep raw transcription independent of optional Gemini correction.

## Start with a task

Read the [overview](docs/00_PROJECT_OVERVIEW.md) and the relevant row below. Choose the smallest change that satisfies the assigned task. Read the current implementation before creating files. Paths in the architecture describe a proposed layout.

| ClickUp tasks | Read first | Evidence to leave |
|---|---|---|
| A1–A5, S2, C2, V2 | [Data contract](docs/03_EXPERIMENTS_AND_DECISIONS.md) · FR-01 | AC-01 and AC-02, counts and private manifest reference |
| S1, S3, S4 | [First experiment](docs/03_EXPERIMENTS_AND_DECISIONS.md) · FR-03, FR-04 | Pilot status, reproducible comparison, then development choice and training feasibility |
| S5, S6, V4 | [Training and release](docs/03_EXPERIMENTS_AND_DECISIONS.md) · FR-04, FR-05, FR-09 | AC-03 and AC-04, independent reload and version IDs |
| C1, C3–C5 | [Correction contract](docs/02_ARCHITECTURE.md) · FR-10, SH-01 | AC-06, AC-09 and AC-10, opt-in and fallback tests |
| V1, V3, V5, V6 | [Architecture](docs/02_ARCHITECTURE.md) · FR-02, FR-06, FR-07, FR-10, FR-11 | Relevant AC-05 through AC-10 and AC-12. Label temporary responses. |
| A6, A7, S7, C6 | [Final comparison](docs/03_EXPERIMENTS_AND_DECISIONS.md) · FR-08, SH-02 | Frozen IDs, AC-11, coverage and failure accounting |
| C7, V7, S8 | [Release package](docs/01_REQUIREMENTS_ANALYSIS.md) · FR-12 | AC-13, redacted results and a reproducible demonstration |

## How to make a change

1. Identify the user’s requested outcome, the relevant [requirement and acceptance check](docs/01_REQUIREMENTS_ANALYSIS.md), and any dependency. State what can be verified.
2. Use the interface in [02](docs/02_ARCHITECTURE.md). Keep unrelated refactoring and extra services out of scope. Prefer existing test and setup commands discovered in the repository.
3. Add or run a focused check. Use fictional examples, a fake client or permitted development audio. Verify at least one failure path where relevant.
4. Report changed files, commands actually run, observed results and anything unverified. A mock check establishes only the behavior exercised by the test. Never report unrun tests, training, hosting or accuracy as completed.
5. Change [01](docs/01_REQUIREMENTS_ANALYSIS.md) when agreed behavior changes, [02](docs/02_ARCHITECTURE.md) when an interface changes and [03](docs/03_EXPERIMENTS_AND_DECISIONS.md) when measured evidence resolves a choice. Keep live task status in ClickUp.

## Guardrails for this release

- These four numbered docs form the current spec. Old proposals, earlier numbered drafts and examples are background. If a task conflicts with agreed scope, identify the exact conflict and continue any independent work.
- Do not infer a winning model, mandatory dataset, training framework, budget or hosting provider from an example. Pending choices allow temporary adapters and development fixtures. They do not authorize a final decision.
- Keep private audio, transcripts, prediction files, tokens, training artifacts and notebook outputs out of Git. A blank template or sanitized fixture is fine. Never expose private examples to an AI coding assistant.
- Never train, tune prompts, debug or choose a checkpoint on final-test recordings. Preserve the original and corrected transcripts separately. No Gemini request without permission.
- Keep the project within the assignment. Do not add summaries, task automation, databases or queues to solve a transcription ticket.

## Example task request

> Work on V3 only. Read the current project specs and inspect existing code. Connect Telegram voice-note input to a clearly labeled temporary transcriber. Check a valid message, an overlong message and cleanup after failure using local fixtures. Report what passed and which checks still require a real model or Telegram account. Leave training and Gemini unchanged.
