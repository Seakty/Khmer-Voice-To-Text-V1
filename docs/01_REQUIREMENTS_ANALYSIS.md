# 01 · Requirements and acceptance

**Khmer Voice-to-Text AI · Group 4 · V1**  
Use this specification to decide whether a change meets the assignment. [02](02_ARCHITECTURE.md) defines the interfaces. [03](03_EXPERIMENTS_AND_DECISIONS.md) holds experimental choices and evidence. ClickUp holds ownership, dates and live progress.

## 1. Goal and scope

Students and demonstration participants need a faithful transcript of a short Khmer voice message, including everyday English words. Our teacher requires the group to fine-tune a model and learn to host it. The group chose Telegram as the demonstration interface. The exact grading rubric, training method and platform are still open.

A working model, a fair comparison and a real deployment are separate outcomes. A demonstration of better-looking text cannot establish that training improved the model. No accuracy or response-time improvement is guaranteed.

## 2. Required behavior

| ID | The team will deliver | Owner | Check |
|---|---|---|---|
| FR-01 | Reviewed speech and transcripts, with sources, permissions, protected splits and counts | Vath | AC-01, AC-02 |
| FR-02 | A common audio preparation step with clear rejection messages | Vitou, Vath | AC-07 |
| FR-03 | An unchanged copy of the exact starting checkpoint as the baseline | Seakty | AC-11 |
| FR-04 | Substantive supervised training that changes trainable weights and saves candidate checkpoints | Seakty | AC-03 |
| FR-05 | A fresh-process transcription using the exported package independently of the training notebook | Vitou, Seakty | AC-04 |
| FR-06 | Telegram help, acknowledgement and clearly labeled raw model text | Vitou | AC-05 |
| FR-07 | Safe handling of invalid audio, busy workers, errors and temporary files | Vitou | AC-07, AC-08 |
| FR-08 | A reproducible original-versus-trained comparison on frozen tests | Seakty, Vath | AC-11 |
| FR-09 | Handoff with loader, weights, processor, exact versions, configuration and model card | Seakty, Vitou | AC-04, AC-13 |
| FR-10 | Raw transcription works without Gemini credentials and survives enhancement failures | Vitou, Chorly | AC-06, AC-09, AC-10 |
| FR-11 | A fresh request reaches the team’s trained model on the teacher’s actual platform | Vitou, Seakty | AC-12 |
| FR-12 | A report and demo that identify the version shown, findings, limitations and individual contributions | All four | AC-13 |

### Planned extensions

| ID | Add if feasible | How to demonstrate it |
|---|---|---|
| SH-01 | Chorly adds opt-in correction using the recording and raw draft | AC-09 and AC-10, plus a valid response shown separately |
| SH-02 | Chorly and Seakty compare three correction inputs | Use the same approved subset and frozen settings in [03](03_EXPERIMENTS_AND_DECISIONS.md) |
| SH-03 | Vath and Seakty test one training-only compression or noise transformation | Keep parent IDs and compare with the unaugmented run if compute permits |

Defer extra runtimes, larger models and augmentation first if time is short. If correction is deferred, record it as deferred. Keep the training, reload, raw evaluation, bot and hosting work visible.

## 3. Product limits and data handling

- Accept Telegram voice notes and local WAV test inputs. The team’s proposed file limit is **5 MB** (5,000,000 bytes in this spec). Accept the boundary and reject larger files. Check both metadata and downloaded content. Check the decoded duration, inclusive from **2 to 30 seconds**.
- Use 16 kHz mono audio. Reject unreadable, empty, fully silent or out-of-range inputs with a useful next step. Never silently crop an overlong message. Noise alone can still be misheard as words. Test and report that case separately.
- Allow one active speech job. A second request receives a busy message. Bound decoding, inference and cloud calls. Record measured timeout values in the release configuration. A timed-out worker still owns its slot until it stops.
- Tell the user what will be sent to Gemini before they choose enhancement. With no permission, send nothing to Gemini. Project participation and optional external correction are separate choices.
- Delete temporary bot files on success, failure and worker recovery. Clean abandoned files at startup. Never turn normal user uploads into training examples. Keep secrets, message content, identifying filenames and private files out of Git, shared task comments and routine logs.
- Use restricted storage for consented research data. Vath records who can access it and the agreed deletion or review date. Obtain appropriate permission for the actual processing environment, including Colab.

## 4. Acceptance scenarios

Run only the relevant checks while developing. For release, log the outcome, version, date and evidence location for each applicable check. Keep **pending**, **passed**, **failed**, **blocked** and **deferred** distinct.

| Check | Action | Observable evidence |
|---|---|---|
| AC-01 | Validate one collector’s files and the combined TSV | Each accepted row resolves to one audio file with reviewed reference, permissions, ID and duration. Exclusions are counted. |
| AC-02 | Audit IDs, decoded hashes, original recordings, derivatives and speakers across splits | No known training or development material leaks into final testing. Unknown prior exposure is disclosed. |
| AC-03 | Inspect the substantive training run | Updated parameter evidence, steps, validation history and saved weights exist. Reviewed development speech produces meaningful output. |
| AC-04 | A second member loads the selected export in a clean process with no bot or Gemini | A fixed development clip reproduces the expected transcript under the recorded settings. Explain discrepancies before release. |
| AC-05 | Open help and send a valid Khmer-English voice note | Bot explains limits, acknowledges receipt and returns the trained model’s raw transcript to the right chat. |
| AC-06 | Remove Gemini credentials and send a valid note | Raw mode still returns text and makes zero Gemini calls. |
| AC-07 | Exercise 2 s and 30 s boundaries, just-outside lengths, excessive size, corrupt input, silence and ASR failure | Valid boundaries pass. Invalid cases produce a clear response, no invented transcript and no abandoned files. |
| AC-08 | Overlap two chats and simulate an inference timeout | One job runs. The other receives busy. No reply crosses chats or frees an active worker prematurely. |
| AC-09 | If enabled, force a cloud timeout and invalid JSON | Raw text remains visible. A failure message replaces only the enhancement. |
| AC-10 | Decline external processing | No data goes to Gemini. A client spy records zero calls. |
| AC-11 | Recompute both raw-model scores from fixed predictions and references | Identical test IDs, decoding and normalization, correct totals, coverage, failures, condition breakdown and timing. |
| AC-12 | Restart the real host and send a fresh approved recording | A request reaches the selected trained revision. Save a redacted response and hosting evidence. Local-only runs leave this check open. |
| AC-13 | Rehearse from the handoff package and compare the report against saved evidence | A teammate can follow the instructions. Counts, versions, scores and limitations agree across artifacts. |

## 5. Release package

- **Model card and loader** with the original revision, trained artifact, processor, training sources and rights, intended use, evaluation, limitations and reproducible loading steps.
- **Training and evaluation record** with split IDs, configurations, versions, validation history, aggregate comparisons and restricted evidence locations.
- **Deployment instructions** with tested setup, required environment variable names, startup, restart, sample input, expected response and verified platform. Mark any outstanding hosting dependency.
- **Class report and demo** showing the model’s own output first. Report enhancement separately if completed. Only show approved examples.

Write the final model card and run instructions from the actual run and the host that worked. Keep the checklist here until that evidence exists.
