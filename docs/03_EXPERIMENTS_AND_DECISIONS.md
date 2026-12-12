# 03 · Experiments and decisions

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
