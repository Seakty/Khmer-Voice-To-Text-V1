# 03 · Experiments and decisions

**STT-AI · Group 4 · V1 · 16 December 2026**  
[Overview](00_PROJECT_OVERVIEW.md) · [Requirements](01_REQUIREMENTS_ANALYSIS.md) · [Architecture](02_ARCHITECTURE.md)

**Decision** · Fine-tune **`Thareah/Tha-ASR`** once for Khmer–English voice notes. The immediate task is to find approved, transcribed speech that resembles real conversations. Vath sends links to Seakty **before preprocessing**.

**Question for the final experiment** · Compared with the same Tha-ASR revision before training, does our adapter reduce character errors and preserve English words inside Khmer speech?

## 1. Decision log

| ID | Status | Decision or evidence needed |
|---|---|---|
| D1 · Course | Confirmed goal | Fine-tune and host the team’s model. Seakty confirms the teacher accepts LoRA. Vitou confirms how the teaching platform loads the base and adapter. |
| D2 · Pilot | Four results reported | 38 Telegram recordings used for development. Confirm the 38 matches and permissions. Save the run ID and hardware privately. |
| D3 · Dataset | Open · Vath | Find one suitable source, verify permitted uses and exposure, agree on reviewed splits and send counts. No mandatory new collection round. |
| D4 · Model | Selected · Seakty | Tha-ASR for mixed speech. Recover the exact commit from the saved pilot. PhanithLIM remains the aggregate pilot leader. |
| D5 · Training | Planned | One LoRA run in Colab with Transformers and PEFT. No measured training outcome yet. Defer Unsloth and augmentation comparisons. |
| D6 · Release | Pending | Verify the exported loader independently. Freeze release, preprocessing, decoding, evaluator and held-out IDs. Record host and optional Gemini status separately. |
| D7 · Findings | Pending | Compare the original and trained release on matched test inputs. Verify a live Telegram request after restart. Report gains, regressions and missing evidence. |

Keep prior experimental results under their original settings. Record a date, owner, reason and affected run IDs whenever a decision changes. Use only redacted identifiers here.

## 2. Pilot results and selection

Seakty supplied these figures from the first Fast Track run. Four checkpoints produced results on the same reported count. Generation time is the **total for 38 clips**. GPU memory is peak allocated MiB. Neither number measures deployed bot performance.

| Checkpoint | Clips | Norm. CER % ↓ | Raw CER % ↓ | Total s | Peak MiB | Blanks | Old length flags |
|---|---:|---:|---:|---:|---:|---:|---:|
| `PhanithLIM/whisper-small-aug-28-april-lightning-v1` | 38 | **31.46** | 32.99 | 42.43 | 772 | 0 | 0 |
| **`Thareah/Tha-ASR`** | 38 | 31.69 | **32.97** | 43.46 | 780 | 0 | 4 |
| `sengtha/whisper-base-khmer` | 38 | 43.41 | 44.39 | **23.61** | **254** | 0 | 0 |
| `openai/whisper-small` | 38 | 148.17 | 253.71 | 64.22 | 781 | 0 | 38 |
| `seanghay/whisper-small-khmer-v2` | — | — | — | — | — | — | — |

**Why Tha-ASR?** Its normalized CER was 0.23 percentage points above PhanithLIM and its raw CER was 0.02 points lower. The [Tha-ASR model card](https://huggingface.co/Thareah/Tha-ASR) describes additional Khmer–English training on top of [PhanithLIM](https://huggingface.co/PhanithLIM/whisper-small-aug-28-april-lightning-v1). That matches the intended use. The pilot did not report a mixed-only score. We have no measured evidence yet that Tha-ASR handles the team’s English terms better.

- The initial estimate was 33 clips. Verify the 38 actual pairs against the ZIP and sheet. Correct any mismatch and label any rerun separately. Use the pilot for selection, debugging and approved demos only.
- Seanghay has no reported score. Check the original `status.csv` if needed. Leave it unranked. Repeating a five-model benchmark is outside the core plan.
- The old notebook flagged whole padded batches. Four flags can arise from one long output. Inspect private predictions for repetition, missing words or numbers. Flags alone cannot establish truncation. CER can exceed 100% when the output adds many characters.
- Preserve the pilot settings, original ranking, model revisions and private prediction files. The 31.69% pilot score cannot serve as the before score on a different final set.

## 3. Data handoff · Vath

### Before downloading or preprocessing

Send a short candidate list to Seakty. Start with **natural Khmer–English in the same utterance**, then casual Khmer phone speech. Separate Khmer-only and English-only recordings do not demonstrate switching. If only monolingual sources are available, agree on the narrower goal before training and state the limitation.

| Include with each link | What to check |
|---|---|
| Source, revision and terms | Access, Colab use, fine-tuning and sharing or hosting the resulting model. Flag anything unclear. |
| Speech and transcripts | Natural conversation versus scripted or synthetic speech, Latin-script English labels, names, numbers, sample quality and usable hours |
| Prior exposure | Compare with both model cards. Check repeated text, audio, speakers and related corpora across splits. Mark anything unknown. |
| Proposed split | Available train, validation and test counts, mixed examples, speakers and any published split boundaries |

The Tha-ASR card lists sources including `seanghay/km-speech-corpus`, `rinabuoy/khm-asr-open`, FLEURS Khmer and English, MPWT and GRKPP, plus additional speech. A public corpus may overlap earlier training. Check exact splits where possible. The card also describes a constructed code-switch evaluation set. Its score cannot be transferred to conversational Telegram audio.

### After choosing a source

Keep the working data under **My Drive / STT-AI** in restricted storage. The repository contains only code and redacted results.

| Location | Purpose |
|---|---|
| `pilot/` | Existing ZIP plus one UTF-8 CSV, TSV or first-sheet XLSX with `filename` and `transcript`. Preserve original filenames. |
| `new_data/train.tsv` | Update adapter weights. Use only permitted, reviewed pairs. |
| `new_data/validation.tsv` | Check before/after performance and decide readiness. |
| `new_data/test.tsv` | Reserve before training. Vath can deliver it with its audio after freeze. Section C needs both. |
| `new_data/audio/` | Suggested audio folder. Resolve every path relative to `new_data/`. |
| `exports/` and `results/` | Private model packages, scores and predictions. Share only the intended release with Vitou. |

Use UTF-8, one row per recording and no embedded tabs or newlines. The first two fields are required. Add stable anonymous `speaker_id` when known. Use `condition` for human-reviewed grouping. Label an utterance `khmer_english` only if both languages are spoken, `khmer` for Khmer alone, or `unknown` if unreviewed. The notebook defaults missing labels to `unknown`.

**Fictional TSV example**

```tsv
audio_path	transcript	speaker_id	condition
audio/001.wav	បងជួយ check file នៅក្នុង Google Drive ផង។	spk_01	khmer_english
audio/002.wav	ស្អែកខ្ញុំទៅសាលា។	spk_02	khmer
```

- Keep human references faithful to speech. Preserve real repetitions, English spelling, names and numbers. Agree on number conventions before scoring. Prefer short, clear 16 kHz mono PCM WAV clips of 2–30 seconds. Verify exact pairing, duration and approvals.
- Preserve official splits where applicable. Otherwise split by speaker, for example 80% train, 10% validation and 10% test if feasible. Reserve mixed examples for evaluation. Keep all copies, segments and derivatives of an original together. Never reuse any pilot clip.
- Audit known speakers and decoded audio hashes against the pilot and all splits. Investigate overlapping speakers and remove affected material without moving test examples into training. Disclose unknown identities, near-duplicates and uncertain prior exposure.
- Deliver counts, hours, excluded rows and reasons, mixed counts, source revision, split method and any sampling seed. Keep private identifiers and consent records separate. A blank consent column or absent metadata cannot grant permission.

## 4. Training and release · Seakty and Vitou

Use [the V1 notebook](../notebooks/STT_AI_Tha_ASR_V1.ipynb) in VS Code with the Colab GPU kernel and Drive mounted. Keep all outputs private.

1. **A · Recover the starting point.** Load the pilot and match the saved Tha-ASR result to its manifest. Record the exact commit. If several runs match, choose the original folder. Do not silently use a newer checkpoint.
2. **B · Train once.** Confirm acceptable data terms and adapter format. Fill `DATA_SOURCE` with source, revision, usage terms and exposure notes. Set `TRAIN = True` only for the intended run. Check positive updates, finite loss and changed weights. Return the switch to false afterward.
3. **Validate and reload.** Compare original and trained raw output on validation. Inspect mixed examples privately for losses, repetition and changed numbers. Check the complete export in a new process using the [loader contract](02_ARCHITECTURE.md). Resolve problems on development data.
4. **Freeze.** Record release ID, base commit, processor, software, data hashes, generation settings, scoring rules and test membership. Vath then releases the reserved set. If the host is pending, preserve the tested package and verify the same release on the real host later.
5. **C · Score once.** Enable `FINAL_TEST` only after freeze. Use `SAVED_RELEASE` to reconnect to a trained folder. Reuse saved results. Avoid retuning on test errors.

| Planned setting | Starting value |
|---|---|
| Fine-tuning | Transformers + PEFT LoRA on `q_proj` and `v_proj`, rank 8, alpha 16, dropout 0.05 |
| Optimization | One epoch, AdamW, learning rate 0.0001, seed 42, microbatch 2, accumulation 4, up to 8 examples per update |
| Shared decoding | 16 kHz mono, `language="km"`, `task="transcribe"`, one beam, no sampling or timestamps, up to 440 new tokens |
| Evidence | Record hardware, actual package versions, update and skipped-step counts, training time, trainable parameters, data sizes, validation scores and export ID |

These are starting settings. Use the actual release metadata for reporting. Neither the adapter alone nor a base-model-only response demonstrates the full assignment.

## 5. Paired evaluation

**E0** is the unmodified Tha-ASR commit used for training. **E1** is that commit with the reloaded team adapter. Score raw transcripts with identical audio, references, preprocessing, decoding and metric code. Exclude Gemini from both systems.

| Measure | Rule |
|---|---|
| Normalized CER · primary | Normalize Unicode to NFC, remove whitespace, format characters (`Cf`) and punctuation (`P*`). Keep case, digits, scripts and combining marks. |
| Raw CER | Apply NFC only. Count substitutions, deletions and insertions over Unicode code points. |
| Mixed-language CER | Apply the same formula to all pre-labeled `khmer_english` rows. Report the clip count and unknown labels. If none qualify, report unavailable. |
| English-term check · Chorly | Before viewing predictions, list the English words or phrases in each mixed reference. Count each occurrence once. Match case-insensitively, in order, ignoring surrounding punctuation. No credit for dropped, translated or misspelled terms. Report retained / expected for each system. Record invented words and number mistakes separately. This is a manual review. |
| Coverage and time | Report attempts, failed calls, blanks, length warnings and total generation time. Score failed calls as empty text. Keep bot latency separate. |

```text
Corpus CER (%) = 100 × sum of edits / sum of reference characters
Change in percentage points = E0 normalized CER − E1 normalized CER
```

Use totals across clips. A positive change means fewer errors. One edit across ten reference characters gives 10% CER. Never average percentages across clips. Use the same reserved IDs for both systems, including failures.

| Evidence | Clips | E0 norm. CER % | E1 norm. CER % | Change in points | E0 / E1 English terms retained | Run ID |
|---|---:|---:|---:|---:|---|---|
| Validation · all | — | — | — | — | See mixed review | Pending |
| Validation · mixed | — | — | — | — | — | Pending |
| Final test · all | — | — | — | — | See mixed review | Pending |
| Final test · mixed | — | — | — | — | — | Pending |

Attach aggregate raw CER, timing and failure counts from the saved comparisons. Record the independent reload tester, release ID, host, restart evidence and demo date. A dash means unmeasured. If only validation exists, report validation only. A public test measures that source. Claim Telegram improvement only with independent Telegram evidence. A comparison with Year 4 requires a matched rerun of that system.
