# 01 · Requirements and acceptance

**STT-AI · Group 4 · V1 · 16 December 2026**  
[Overview](00_PROJECT_OVERVIEW.md) · [Architecture](02_ARCHITECTURE.md) · [Experiments](03_EXPERIMENTS_AND_DECISIONS.md)

## 1. What the team is building

A Telegram user speaks mainly Khmer and switches to English within a sentence. The bot should return the original words in order, with Khmer in Khmer script and English in Latin script. It should preserve names, times and numbers. It should never translate the message or execute spoken instructions.

> **Fictional reference** · ស្អែកយើងមាន meeting តាម Google Meet ម៉ោង ៩។  
> **Review question** · Did the transcript keep “meeting”, “Google Meet” and the time? A plausible sentence can still lose important information.

The course requires the team to fine-tune and host a model. We selected **`Thareah/Tha-ASR`** for Khmer–English code-switching. We plan one supervised LoRA run with Transformers and PEFT. Confirm the teacher accepts the adapter and can host the pinned base with it. The dataset, exact revision, hosting platform and measured outcome remain open.

## 2. Required behavior

| ID | Deliverable | Owner | Check |
|---|---|---|---|
| FR-01 | Approved speech and verbatim references, with source terms, reviewed language labels, protected splits and counts | Vath | AC-01, AC-02 |
| FR-02 | Common audio preparation and clear rejection messages | Vitou, Vath | AC-07 |
| FR-03 | Preserve the exact, unmodified Tha-ASR revision and processor for comparison | Seakty | AC-11 |
| FR-04 | Supervised fine-tuning on new approved training pairs. Save changed adapter weights and validation results. | Seakty | AC-03 |
| FR-05 | Load and transcribe from the exported package in a fresh process outside the training notebook | Vitou, Seakty | AC-04 |
| FR-06 | Telegram help, acknowledgement and labeled raw transcript, preserving mixed scripts | Vitou | AC-05 |
| FR-07 | Handle invalid audio, busy workers, timeouts, failures and temporary files | Vitou | AC-07, AC-08 |
| FR-08 | Compare the original and trained model on identical held-out clips. Report overall and mixed-speech results with English-term checks where possible. | Seakty, Vath, Chorly | AC-11 |
| FR-09 | Handoff with loader, adapter, processor, base revision, versions, settings and model card | Seakty, Vitou | AC-04, AC-13 |
| FR-10 | Raw transcription works independently. Preserve it if optional correction fails or is declined. | Vitou, Chorly | AC-06, AC-09, AC-10 |
| FR-11 | A fresh Telegram request reaches the team’s actual trained release on the teaching platform | Vitou, Seakty | AC-12 |
| FR-12 | Demonstrate the hosted model and explain the experiments, limitations and each member’s contribution | All four | AC-13 |

### Scope under the four-week deadline

- **Required now** · Vath sends links before processing. Seakty confirms the source and pinned model. Vitou can develop against a labeled stub. Chorly prepares mixed-language checks and approved demo examples.
- **SH-01, optional** · After raw transcription works, Chorly may add one opt-in Gemini correction using the recording and draft. Preserve both texts and test refusal and failure.
- **Deferred** · SH-02 (three Gemini modes), SH-03 (augmentation comparisons), Unsloth, training several models, summaries and task automation. The earlier 80-recording plan is retired. A new collection round is unnecessary for starting V1.

## 3. Product limits and data handling

- Accept Telegram voice notes and local WAV fixtures. The V1 limit is **5,000,000 bytes** inclusive. Check metadata and actual bytes. Accept **2–30 seconds** inclusive after decoding. Never silently trim an overlong message.
- Convert to mono 16 kHz audio. Reject corrupt, non-finite, empty, fully silent and out-of-range inputs. Ask for another recording on an empty transcript. Test noise separately because a model can mistake it for speech.
- Allow one active speech job. Reply busy to another request. Bound download, decode, inference and any cloud call. Record actual limits in the release configuration. Keep the worker occupied until it really stops.
- Explain where audio is processed. Obtain appropriate permission for the research environment, including Colab. For optional Gemini, get separate permission to send this recording and its raw draft. A missing choice means no external correction.
- Delete temporary bot audio on success, failure and worker recovery. Clean abandoned files at startup. Keep normal bot uploads out of training. Vath records access and deletion or review dates for approved research data. Keep private content, identifying filenames and secrets out of Git, routine logs and shared task comments.

## 4. Acceptance checks

Record version, date, tester and restricted evidence location. Use **pending**, **passed**, **failed**, **blocked** or **deferred**. An example in this document is not a test result.

| Check | Run this check | Evidence that satisfies it |
|---|---|---|
| AC-01 | Validate the new source and TSVs | Accepted rows resolve to reviewed audio and reference pairs. Terms, counts, hours, mixed-clip counts and exclusions are recorded. |
| AC-02 | Audit the pilot and new splits | No known duplicate recordings, derivatives or shared identified speakers cross splits. Disclose unknown speakers and possible prior model exposure. |
| AC-03 | Review the training export | Positive optimizer updates, changed adapter weights, finite loss, saved artifacts and a validation comparison exist. |
| AC-04 | Vitou reloads in a clean process with no bot or Gemini | The same approved development clip reproduces the recorded raw text with the saved settings. Investigate discrepancies. |
| AC-05 | Open help and send a valid Khmer–English note | Correct chat receives acknowledgement and the trained model’s unedited output. Compare both scripts, English terms and numbers with the reference and log recognition mistakes separately. |
| AC-06 | Run without Gemini credentials | Raw mode works with zero Gemini calls. |
| AC-07 | Test byte and duration boundaries, corrupt audio, silence, empty output and ASR failure | Valid limits pass. Invalid cases get a useful response. No invented transcript or abandoned files. |
| AC-08 | Overlap chats and simulate timeout | One job runs, the second gets busy, no reply crosses chats, and the slot stays protected through recovery. |
| AC-09 | If SH-01 ships, simulate valid correction, timeout and invalid JSON | Valid output appears separately. Failure leaves raw text visible. |
| AC-10 | If SH-01 ships, decline or omit consent | A client spy records zero calls. |
| AC-11 | Recompute the paired comparison described in [03](03_EXPERIMENTS_AND_DECISIONS.md) | Identical test IDs, settings and references. Report CER, timing, failures, coverage and mixed-language evidence. Mark missing evidence explicitly. |
| AC-12 | Restart the host and send a new approved voice note | Trace the response to the exported release ID and save redacted evidence. A local or temporary response leaves this check open. |
| AC-13 | A teammate follows the release instructions | Counts, versions and scores match the evidence. Demo, limitations and contributions are reproducible. |

## 5. Submission

Submit a model card and loading instructions, training record, aggregate comparison, deployment instructions and short demo. Include the actual host, startup and restart steps, required variable names, one approved example and known limitations. Show raw output first. Report worse results honestly. If only validation exists, leave the final comparison open. If the host is unavailable, record the blocker and demonstrate the portable export locally.
