# Khmer Voice-to-Text AI · V1 reference

**Group 4 · 12 December 2026 · Readable copy for one chat or one reader**

The four numbered sections and repository instructions are combined here for convenience. Use this copy as context in a chat. Keep the separate files in the repository as the current versions. If a later decision is recorded there, use that newer evidence. No benchmark scores or trained checkpoint have been supplied for this edition.

**Suggested prompt**

> Read this spec and work on ClickUp task [ID]. Explain what must work in simple terms, find the linked acceptance checks and inspect the available code. Implement the smallest relevant change and verify it. If a decision is pending, use a safe temporary interface where possible and tell me what evidence is still needed. Report any tests you could not run.

[00 Overview](#00-overview) · [01 Requirements](#01-requirements) · [02 Architecture](#02-architecture) · [03 Experiments and decisions](#03-experiments-and-decisions) · [Repository instructions](#repository-instructions)

---

# 00 Overview

**Group 4 · Advanced Programming for Data Science · I5-AMS-DAS-B**  
V1 working specification · 12 December 2026 · Four-week assignment

**A user sends a short Khmer voice note to Telegram. Our team’s fine-tuned speech model returns the words they spoke.** If the user explicitly agrees, Gemini can listen to the same note and suggest a separate correction.

The course goal is to fine-tune and host our own model. The bot demonstrates that it works. We will measure whether training helps on real phone recordings and whether giving Gemini the audio helps it fix mistakes in the draft.

## What a user sees

Suppose a student says they have a meeting at eight tomorrow morning.

| What happens | Example text |
|---|---|
| The student sends a voice note | ស្អែកខ្ញុំមាន meeting ម៉ោងប្រាំបីព្រឹក។ |
| The speech model hears seven | ស្អែកខ្ញុំមាន meeting ម៉ោងប្រាំពីរព្រឹក។ |
| With permission, Gemini suggests eight | ស្អែកខ្ញុំមាន meeting ម៉ោងប្រាំបីព្រឹក។ |

This example is invented. Both versions stay visible because a correction can introduce mistakes too. The extension to the Year 4 idea is testing whether hearing the original audio helps more than editing text alone.

## How we build it

```mermaid
flowchart TD
    P["Up to 33 older messages"] --> B["Compare existing models"]
    D["16 new development clips"] --> S["Confirm a starting model"]
    B --> S
    S --> F["Fine-tune and validate"]
    T["Separate training and validation data"] --> F
    F --> R["Export and reload"]
    R --> H["Connect the host and bot"]
    H --> L["Freeze settings"]
    L --> E["Compare original and trained models"]
    X["64 untouched test clips"] --> E
```

The counts are targets. A local integration run can proceed while the teacher’s hosting platform is pending. The older messages help us shortlist models. Everyone contributes 20 **new** recordings. We keep final-test speakers separate and open the test set only after the choices are fixed. Validation data helps us choose which trained version to keep.

## What each person can start now

| Person | First ClickUp task | Main handoff |
|---|---|---|
| Vath | A1 · Plan speakers, permissions and 80 TSV rows | Reviewed data, protected test split and a usable training source |
| Seakty | S1 · Check three old recordings, then S3 · compare five models | A trained model, reproducible scores and a working loader |
| Chorly | C1 · Show a fictional correction and a failure | Optional correction that preserves the raw text, plus comparison results |
| Vitou | V1 · Initialize the repository and a clearly labeled temporary response | A Telegram bot using the independently reloaded model on the teacher’s host |

## What counts as finished

The team can show a genuine training run, reload its output in a fresh process, send a voice note to the hosted model and explain the measured change in error rate. A worse result still matters. If real hosting is unavailable, record the blocker and keep the portable package ready.

**Protect the core first.** Defer optional enhancement or optimization if needed. Meeting summaries, task creation, search, long recordings and automatic learning from user uploads are outside V1.

## Where to look next

- [01 · Requirements and acceptance](#01-requirements) defines what must work and how to check it.
- [02 · Architecture and interfaces](#02-architecture) defines what each part receives and returns.
- [03 · Experiments and decisions](#03-experiments-and-decisions) records what is still open, how to choose and where the evidence belongs.
- [Repository instructions](#repository-instructions) map a ClickUp task to a small, testable change.

---

# 01 Requirements

**Khmer Voice-to-Text AI · Group 4 · V1**  
Use this specification to decide whether a change meets the assignment. [02](#02-architecture) defines the interfaces. [03](#03-experiments-and-decisions) holds experimental choices and evidence. ClickUp holds ownership, dates and live progress.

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
| SH-02 | Chorly and Seakty compare three correction inputs | Use the same approved subset and frozen settings in [03](#03-experiments-and-decisions) |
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

---

# 02 Architecture

**Khmer Voice-to-Text AI · Group 4 · V1**  
Use one Python project. Keep the model loader independent of Telegram and Gemini so Vitou can test the bot while Seakty trains. The checkpoints, training source, exact runtime and host are open choices in [03](#03-experiments-and-decisions).

## 1. Two separate workflows

**During development**, Vath prepares reviewed audio and transcripts. Seakty compares existing models, fine-tunes one and exports it. Vitou independently loads the export. Chorly tests optional correction using approved development examples. The team freezes the release before final scoring.

**During a user request**, the deployed model is already trained. The message is used for transcription only.

```mermaid
flowchart TD
    A["Telegram voice note"] --> B{"Worker available?"}
    B -->|No| C["Reply busy"]
    B -->|Yes| D["Check size and decode"]
    D --> E{"Valid audio?"}
    E -->|No| F["Explain the problem"]
    E -->|Yes| G["Run hosted speech model"]
    G -->|Failure| F
    G -->|Success| H["Return raw text"]
    H --> I{"Enhancement enabled and approved?"}
    I -->|No| J["Clean up"]
    I -->|Yes| K["Gemini checks audio and draft"]
    K -->|Valid| L["Show separate correction"]
    K -->|Failure| M["Keep raw text and explain"]
    F --> J
    L --> J
    M --> J
```

Check file metadata before downloading. Acknowledge an accepted job promptly. Preserve the chat and request IDs across asynchronous work. Clean up every acquired resource on exit, including exceptional paths.

## 2. Ownership and interfaces

These are proposed module names. Reuse equivalent code if it already exists. Keep the interfaces stable across the temporary response, selected model and hosted version.

| Boundary | Owner | Input | Output |
|---|---|---|---|
| `app/audio.py` · `prepare_audio` | Vitou with Vath | A bounded local audio file | Mono float32 samples at 16,000 Hz plus measured duration, or an input failure |
| `app/asr.py` · `load_model` | Seakty | Release manifest and processor assets | One reusable model handle for the worker |
| `app/asr.py` · `transcribe` | Seakty with Vitou | Model handle and prepared audio | Raw text, actual revision and elapsed inference time, or a typed failure |
| `app/enhancement.py` · `enhance_transcript` | Chorly | Approved audio, raw draft and explicitly selected mode | Validated enhancement or a typed failure |
| `app/telegram_bot.py` | Vitou | Telegram update and mode choice | Help, acknowledgement, labeled text or a clear error in the original chat |
| `training/` | Seakty with Vath | Approved training and validation manifests, pinned base and run config | Saved candidates, validation log and selected export |
| `evaluation/` · `evaluate_predictions` | Seakty | Frozen IDs, references, system outputs and scoring settings | CER, counts, failures, timing and condition summaries |
| `tests/` | Task owner | Small fabricated fixtures or approved development clips | Checks linked to [acceptance IDs](#01-requirements) |

The hosting adapter exposes the same transcription function through the interface taught in class. If inference is remote, keep the model on the host and let the bot call it. A second GPU model copy in the bot is unnecessary.

## 3. Shared result format

The application constructs this object. The example is fictional. Null timings indicate measurements that have not been supplied.

```json
{
  "request_id": "example-001",
  "status": "ok",
  "model_revision": "example-revision",
  "raw_text": "ស្អែកខ្ញុំមាន meeting។",
  "enhanced_text": null,
  "enhancement_status": "not_requested",
  "audio_duration_s": 12.4,
  "timings_ms": {
    "asr": null,
    "enhancement": null
  },
  "warnings": []
}
```

| Field | Rule |
|---|---|
| `status` | One of `ok`, `invalid_input`, `no_speech`, `busy` or `failed`. A successful ASR result stays `ok` if correction fails. |
| `raw_text` | The model’s own transcript, unchanged. Null when no transcript exists. Never send an absent draft to the production enhancement step. |
| `model_revision` | The actual loaded revision, or null if inference did not run. Identify temporary responses clearly during development. |
| `enhancement_status` | `not_requested` by default. Use `skipped` for a known unmet condition, `applied` for valid output and `failed` for an attempted failure. |
| `enhanced_text` | Present only when applied. Otherwise null. Show both texts with different labels on success. |
| `warnings` and timings | Safe reason codes and measured elapsed milliseconds. Keep sensitive content and credentials out. |

### Gemini response

The only fields expected from the correction model are shown below.

```json
{
  "enhanced_text": "ស្អែកខ្ញុំមាន meeting។",
  "uncertain_spans": []
}
```

Require a nonempty text string and a list of strings. The canonical field is `enhanced_text`. If a draft or ClickUp example uses `corrected_text`, map it once at the boundary. Reject inconsistent payloads. The application supplies the request ID, timings and model revision.

Treat spoken words and the draft as content to transcribe. Preserve names, numbers, English words and meaning. Avoid translation, summaries or instructions spoken inside the recording. A valid JSON shape cannot prove that a correction is accurate.

## 4. Runtime and failure handling

1. Start with a single model worker and one capacity guard. Avoid blocking Telegram’s event loop. Reply busy before saving a second user’s audio.
2. Validate size and decode with FFmpeg. Verify duration from the samples and reject silent or invalid audio. Return the raw result as soon as it is available.
3. Call Gemini only after the user agrees to send this audio and draft. Keep audio only as long as this request needs it. Text-only and audio-only controls are evaluation modes.
4. Use bounded waits. If inference times out, wait for confirmed termination or restart a controlled worker before reusing the slot. Cleanup must respect ongoing reads. On cloud failure, keep the raw message intact.
5. Record startup and warm generation separately from enhancement and end-to-end timings. Keep test evidence redacted.

## 5. Delivery and hosting

**ClickUp tasks V1 and V3** can use a clearly labeled temporary response with the contract above. **C1 and C3** can use invented inputs and a fake cloud client. These allow integration tests before a real checkpoint exists.

**S4 and V4** demonstrate a save and independent reload. **S5, S6 and V5** repeat this with the actual release. Bundle the processor, tokenizer, configuration, trained weights, version pins and a working loader. An adapter release also needs the exact accessible base revision and adapter configuration. Confirm the teacher’s platform can load that format.

**V6 and V7** verify a real Telegram request reaches that revision and survives a host restart. Keep a deployment record with the tested commands, hardware, version and redacted output. A local fallback is useful for rehearsals. Record any missing live deployment as blocked.

Use Python, FFmpeg and the current notebook for the first comparison. Add a server framework, containers or quantization only when the host or measured constraints require them. Choose training libraries through the [decision record](#03-experiments-and-decisions).

---

# 03 Experiments and decisions

**Khmer Voice-to-Text AI · Group 4 · Starting record, 12 December 2026**  
This is the place to update as results arrive. A dash means no measurement has been recorded. Replace a pending choice only when the named evidence exists. Keep private records in restricted storage and use redacted run IDs here.

## 1. What is decided

The team will fine-tune one speech recognition model, keep its unmodified parent for comparison, export it, verify the reload and demonstrate the trained model through Telegram and the teacher’s host. Raw transcription must work independently. Optional Gemini correction has its own comparison.

**The first benchmark answers which candidates to investigate.** It cannot tell us what training data will work best, whether LoRA meets the rubric, whether Unsloth will help, or whether our training improved anything.

| Decision | Current status | Who updates it and what resolves it |
|---|---|---|
| D1 · Assignment constraints | Open | Seakty records the teacher’s answer on LoRA versus full training, whether team recordings must train the model, deadline and rubric. Vitou records the hosting interface. |
| D2 · Pilot shortlist | Pending S1 and S3 | Seakty fills the table below from the older Telegram clips and lists up to two promising candidates. |
| D3 · Data | Pending A3–A5 | Vath records approved corpus, terms, revision, hours, fixed splits, overlap risks, exclusions and actual team counts. |
| D4 · Starting checkpoint | Pending S4 | Seakty records the exact repository and revision after the new development comparison and a successful training and reload check. |
| D5 · Training recipe | Pending S4 and S5 | Seakty records the accepted method, environment, trainable parameters, run settings, validation outcome and selected export. |
| D6 · Release | Pending S6, C5, V5 and V6 | Record chosen model and processor IDs, host, preprocessing, decoding, scoring code, enhancement status, prompts and timeouts. Freeze before A7. |
| D7 · Findings | Pending S7 and optional C6 | Record paired scores and coverage, whether training helped, remaining issues and verified hosting evidence. |

If a decision changes, record the date, owner, previous choice, new choice, reason and affected runs. Keep prior measurements linked to their original configurations.

## 2. First experiment · Seakty

Use `Khmer_ASR_Telegram_Benchmark.ipynb`. It compares existing models and does no training. The first run uses up to 33 older, approved Telegram messages. Exclude known training overlaps and flag uncertain history. Preserve each original filename. Match it to the correct human transcript with `filename` and `transcript` in XLSX, CSV or TSV.

1. **S1.** Check the pairs, listen to examples and run the three-clip setup test with the original Whisper-small. A working setup says nothing about the winner.
2. **S3.** Run all five on the same eligible pairs. Save the private results ZIP. Check `khmer_status.csv` first. Fill the table from `condition=ALL` in `khmer_summary.csv`. Only compare complete runs with the same clips and count.
3. Review the private predictions for wrong times, names, numbers, English terms and possible truncation. A failed load is a compatibility issue. Preserve the error and leave the score blank.
4. **S4.** Repeat the comparison separately on the reviewed new development recordings. Keep both result folders. The notebook reuses its download filename. Preserve checkpoint revisions so a changed download does not confound the comparison.

| Exact candidate | Completed / eligible | Normalized CER % | Raw CER % | Median generation s | Peak GPU MiB | Status |
|---|---|---|---|---|---|---|
| `seanghay/whisper-small-khmer-v2` | — | — | — | — | — | Pending |
| `PhanithLIM/whisper-small-aug-28-april-lightning-v1` | — | — | — | — | — | Pending |
| `Thareah/Tha-ASR` | — | — | — | — | — | Pending |
| `sengtha/whisper-base-khmer` | — | — | — | — | — | Pending |
| `openai/whisper-small` | — | — | — | — | — | Pending |

This table is for the pilot. Copy it for team development results when available. Keep the environment file with its run to identify revisions, hardware and manifest hash.

**Record the outcome here when ready.**

| Evidence to carry forward | Value |
|---|---|
| S3 · Pilot run ID, eligible count, exclusions and unknown prior exposure | Pending |
| S3 · Shortlist and reason to retain each candidate | Pending |
| S4 · Team development run ID, counts, trade-offs and chosen base revision | Pending |
| S4 · Resource check, changed parameters and save/reload result | Pending |
| S5 · Training run ID, validation CER, selected export and known limitations | Pending |
| S6 · Frozen configuration ID, tester and release date | Pending |

**Selection rule.** First check that the candidate can legally be used for the intended work, can be trained with available resources and can be exported and reloaded. Prefer lower normalized CER on the new development set among feasible candidates. If scores are close or disagree with the pilot, inspect important errors, memory and speed. Record the trade-off and uncertainty. A small convenience sample cannot establish the best model for Khmer generally.

## 3. Data contract · Vath

| Collection | Planned use | Restriction |
|---|---|---|
| Up to 33 older Telegram messages | Preliminary comparison only | Separate from the new team counts, training and final testing |
| 16 new `team_dev` clips | Choose the starting model, debug integration and develop prompts | Keep speakers separate from final test speakers |
| 64 new `team_test` clips | Final comparison after freeze | Lock after independent annotation review. Never use for tuning. |
| Approved public train and validation | Fit weights on training pairs and select trained checkpoints on validation | Preserve published boundaries and record any prior exposure |
| Separate public test | Compare the original and trained models on another speech source | Report separately. If unsuitable or unavailable, document that gap and limit claims. |

Start with one accessible source. Khmer FLEURS, iAny Khmer Voice and DDD or NXKMER are candidates to investigate. Check permissions, quality, training overlap and compute cost before committing. Preserve source revision, sampling seed, exact counts and retained hours. If the teacher requires self-collected training, arrange additional training speakers or revise the split **before training** and preserve an independent final test.

### Collect the new 80

Each of four collectors contributes five recordings in each group. Use `clear_khmer`, `casual_khmer`, `khmer_english` and `mild_noise`. Aim for natural 10–20 second messages, one main speaker per clip. Use the blank `Team_80_New_Recordings.tsv` template.

- Per collector, use one development speaker for one clip per category and two separate test speakers for two clips each per category. Coordinate anonymous IDs across collectors. Exclude any known pilot speakers from the final test.
- If only four eligible people can record and each makes 20 clips, assign one person to development and three to testing. Update the template and all totals to 20 and 60. Check pilot-speaker overlap before applying this fallback.
- Vath reviews Seakty’s recordings, Seakty reviews Chorly’s, Chorly reviews Vitou’s, and Vitou reviews Vath’s. Reviewers verify what was said before locking the test set. Keep English words, meaningful repetitions and numbers faithful. Agree on spelling and number conventions. Re-record unintelligible items.
- Deliver files plus a UTF-8 TSV with one row per clip. No embedded tabs or newlines. Validate each path, decoded duration, stable speaker ID, permissions, reviewer and unique clip ID. Check decoded hashes, repeated content and parent recordings across splits. Augment only training originals.

| TSV columns | Required content for an accepted row |
|---|---|
| `clip_id`, `audio_path`, `transcript` | Unique ID, relative path under the approved data root, reviewed words |
| `speaker_id`, `collector`, `reviewed_by` | Stable anonymous speaker ID, collector and different reviewer |
| `condition`, `split`, `duration_sec`, `source` | One category above, `team_dev` or `team_test`, measured seconds and `team_recording` |
| `consent_project`, `consent_cloud` | Both explicitly recorded as `yes` or `no`. Only project-approved clips enter the study. Only cloud-approved ones may go to Gemini. |

The pilot notebook accepts simpler metadata. It cannot replace team review or consent checks. Give development users only the development sheet and its corresponding audio. Never upload the entire 80-row sheet to the pilot notebook.

## 4. Training and release · Seakty and Vitou

- **Prove feasibility.** Run several updates on approved training pairs. Confirm that trainable weights changed, save, reload and transcribe a development clip. Record memory and time. If accepted, LoRA is an option. Transformers with PEFT is a candidate implementation. Try Unsloth only if compatible and worth the remaining time. Measure comparable workloads before claiming a speedup.
- **Train for real.** Record model and dataset revisions, trainable modules and count, method, seed, learning rate, precision, batch size, accumulation, steps, hardware, versions and validation history. Save recovery checkpoints outside the temporary runtime. Choose by validation CER and inspect development output for collapse.
- **Freeze.** Vitou reloads the actual export independently. Record the release ID, processor, exact base revision if using adapters, inference settings and versioned evaluator. Freeze correction settings and the eligible subset if included. A7 releases test material only after the relevant choices are fixed. If the host is unavailable, record the blocker and freeze the independently verified portable version for evaluation. Confirm equivalence on the real host once available. If enhancement is deferred, record that and continue with the raw comparison.

## 5. Final comparison · S7 and C6

Use a separate final evaluator that accepts the frozen artifacts and test splits. The development notebook screens five candidates and excludes incomplete runs. It does not implement this final experiment.

| ID | System | Where to score |
|---|---|---|
| E0 | Exact unmodified checkpoint used to start training | Full team test and public test, reported separately |
| E1 | Selected team-trained checkpoint, raw text | Same IDs as E0 and identical preprocessing and decoding |
| E2 | Gemini receives the E1 draft alone | Fixed cloud-approved subset |
| E3 | Gemini receives audio and the same E1 draft | Same subset |
| E4 | Gemini receives audio alone | Same subset |

Preselect up to five cloud-approved clips per category before predictions, up to 20 in total. Use the same eligible IDs for E0–E4 in the subset table. Keep the Gemini version and instructions consistent across modes. Never supply reference answers. If permission or access is insufficient, record the smaller set or defer the experiment.

**Scoring rule aligned to the pilot notebook.** Apply Unicode NFC to both strings. Raw CER counts Unicode code points after NFC. Normalized CER additionally removes whitespace, Unicode format characters (`Cf`) and Unicode punctuation categories (`P*`). Preserve case, digits, scripts and Khmer combining marks. Keep the original text for error analysis. Freeze the exact implementation before scoring.

```text
Corpus CER (%) = 100 × sum of character edits across clips / sum of reference characters
Change in percentage points = E0 CER (%) − E1 CER (%)
```

For a simple scoring check, one edit across two reference characters and zero edits across eight others gives 1 / 10 = 10% corpus CER. Use the summed counts to avoid giving short clips extra weight. A positive change means fewer errors after training. Count insertions, deletions and substitutions. Report attempted and completed counts. For final E0, E1 and E4 failures use an empty hypothesis for the all-attempted score. For E2 and E3 score the user-visible E1 fallback, report failures and separate successful-only results. Check silence outside CER. Report warm generation time separately from full response time.

| Final set | IDs attempted | E0 CER % | E1 CER % | Change in points | Failures and run ID |
|---|---|---|---|---|---|
| Team test | — | — | — | — | Pending |
| Public test | — | — | — | — | Pending |

Add per-condition scores and the optional matched E0–E4 table when measured. Explain gains and regressions. A change after examining final examples makes a new result exploratory unless fresh held-out data is used. Only claim a Year 4 comparison if that exact earlier system was rerun fairly.

---

# Repository instructions

**Group 4 · V1**  
Build a Telegram demonstration around the team’s own fine-tuned, hosted Khmer speech model. Keep raw transcription independent of optional Gemini correction.

## Start with a task

Read the [overview](#00-overview) and the relevant row below. Choose the smallest change that satisfies the assigned task. Read the current implementation before creating files. Paths in the architecture describe a proposed layout.

| ClickUp tasks | Read first | Evidence to leave |
|---|---|---|
| A1–A5, S2, C2, V2 | [Data contract](#03-experiments-and-decisions) · FR-01 | AC-01 and AC-02, counts and private manifest reference |
| S1, S3, S4 | [First experiment](#03-experiments-and-decisions) · FR-03, FR-04 | Pilot status, reproducible comparison, then development choice and training feasibility |
| S5, S6, V4 | [Training and release](#03-experiments-and-decisions) · FR-04, FR-05, FR-09 | AC-03 and AC-04, independent reload and version IDs |
| C1, C3–C5 | [Correction contract](#02-architecture) · FR-10, SH-01 | AC-06, AC-09 and AC-10, opt-in and fallback tests |
| V1, V3, V5, V6 | [Architecture](#02-architecture) · FR-02, FR-06, FR-07, FR-10, FR-11 | Relevant AC-05 through AC-10 and AC-12. Label temporary responses. |
| A6, A7, S7, C6 | [Final comparison](#03-experiments-and-decisions) · FR-08, SH-02 | Frozen IDs, AC-11, coverage and failure accounting |
| C7, V7, S8 | [Release package](#01-requirements) · FR-12 | AC-13, redacted results and a reproducible demonstration |

## How to make a change

1. Identify the user’s requested outcome, the relevant [requirement and acceptance check](#01-requirements), and any dependency. State what can be verified.
2. Use the interface in [02](#02-architecture). Keep unrelated refactoring and extra services out of scope. Prefer existing test and setup commands discovered in the repository.
3. Add or run a focused check. Use fictional examples, a fake client or permitted development audio. Verify at least one failure path where relevant.
4. Report changed files, commands actually run, observed results and anything unverified. A mock check establishes only the behavior exercised by the test. Never report unrun tests, training, hosting or accuracy as completed.
5. Change [01](#01-requirements) when agreed behavior changes, [02](#02-architecture) when an interface changes and [03](#03-experiments-and-decisions) when measured evidence resolves a choice. Keep live task status in ClickUp.

## Guardrails for this release

- These four numbered docs form the current spec. Old proposals, earlier numbered drafts and examples are background. If a task conflicts with agreed scope, identify the exact conflict and continue any independent work.
- Do not infer a winning model, mandatory dataset, training framework, budget or hosting provider from an example. Pending choices allow temporary adapters and development fixtures. They do not authorize a final decision.
- Keep private audio, transcripts, prediction files, tokens, training artifacts and notebook outputs out of Git. A blank template or sanitized fixture is fine. Never expose private examples to an AI coding assistant.
- Never train, tune prompts, debug or choose a checkpoint on final-test recordings. Preserve the original and corrected transcripts separately. No Gemini request without permission.
- Keep the project within the assignment. Do not add summaries, task automation, databases or queues to solve a transcription ticket.

## Example task request

> Work on V3 only. Read the current project specs and inspect existing code. Connect Telegram voice-note input to a clearly labeled temporary transcriber. Check a valid message, an overlong message and cleanup after failure using local fixtures. Report what passed and which checks still require a real model or Telegram account. Leave training and Gemini unchanged.
