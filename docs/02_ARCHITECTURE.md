# 02 · Architecture and interfaces

**STT-AI · Group 4 · V1 · 16 December 2026**  
[Overview](00_PROJECT_OVERVIEW.md) · [Acceptance](01_REQUIREMENTS_ANALYSIS.md) · [Experiments](03_EXPERIMENTS_AND_DECISIONS.md)

**Seakty trains once in Colab. Vitou loads the exported adapter with its pinned Tha-ASR base on the host.** Telegram sends each new voice note to that running model. The bot works without Gemini. The host provider and transport will follow the teacher’s instructions.

## 1. Build and evaluate the model

```mermaid
flowchart TD
    P["38 Telegram clips for selection"] --> B["Pin Thareah/Tha-ASR"]
    D["Vath and Seakty approve a source"] --> T["Training pairs"]
    D --> V["Validation pairs"]
    D --> X["Lock test pairs"]
    T --> L["Fit one LoRA adapter in Colab"]
    B --> L
    L --> R["Export and validate"]
    V --> R
    R --> F["Vitou verifies reload, then freeze"]
    F --> E["Score trained model"]
    B --> O["Score original model after freeze"]
    X --> O
    X --> E
    O --> C["Compare matched outputs"]
    E --> C
    F --> H["Deploy the verified release"]
```

Only the training pairs update weights. Use validation to check the saved adapter and decide whether it is ready. Run both test scores after freeze. Vitou can prepare the host and bot independently while Vath finds data.

| Stage | Input | Output and next owner |
|---|---|---|
| Selection | 38 approved development pairs and a saved pilot result | Seakty recovers the exact Tha-ASR revision. The aggregate ranking is in [03](03_EXPERIMENTS_AND_DECISIONS.md). |
| Data review | Candidate links, permissions, examples and prior-use notes | Vath delivers audio, `train.tsv` and `validation.tsv`. He reserves `test.tsv` and its audio separately. |
| B · Training | Pinned base, approved data and LoRA settings | Seakty exports the adapter and compares original and trained raw text on validation. |
| Reload and freeze | Full export plus access to the pinned base | Vitou tests a fresh process. Seakty freezes the release ID, decoding, scoring and test definition. |
| C · Evaluation | Frozen release and reserved test pairs | Seakty reports paired results. Chorly checks retained English terms, numbers and names. |
| Hosting | Same verified export and runtime versions | Vitou connects the bot and records a real response after restarting the host. |

## 2. Handle one voice note

```mermaid
flowchart TD
    A["Telegram voice note"] --> B{"Capacity available?"}
    B -->|No| C["Reply busy"]
    B -->|Yes| D["Check size, acknowledge and decode"]
    D --> E{"Valid audio?"}
    E -->|No| G["Give a clear retry message"]
    E -->|Yes| F["Hosted Tha-ASR with team adapter"]
    F -->|Failed or empty| G
    F -->|Text| H["Send raw transcript"]
    H --> I{"Gemini enabled and approved?"}
    I -->|No| J["Delete temporary audio and release worker"]
    I -->|Yes| K["Check audio and draft"]
    K -->|Valid| L["Show separate suggestion"]
    K -->|Error| M["Keep raw text and explain"]
    L --> J
    M --> J
    G --> J
```

Check size before and during download. Decode using FFmpeg into one 16 kHz mono float32 waveform. Check duration, silence and sample validity. Preserve the chat and request IDs. Use timeouts and a single worker outside Telegram’s event loop. Release the slot only when active work stops. Clean up on every exit and after restarts.

## 3. Code boundaries

Use one Python project. Reuse equivalent modules already present. The proposed paths below describe responsibilities.

| Component | Owner | Contract |
|---|---|---|
| [Training notebook](../notebooks/STT_AI_Tha_ASR_V1.ipynb) | Seakty | Recover a pinned revision, train the adapter, save the release and score pairs. No Telegram dependency. |
| `app/audio.py` | Vitou with Vath | `prepare_audio(file)` returns samples and duration or an input error. Enforce the [product limits](01_REQUIREMENTS_ANALYSIS.md). |
| Exported `asr.py` | Seakty | `load_model(folder)` returns a reusable handle. `transcribe(handle, samples)` returns raw text, release ID and generation time. |
| Host adapter | Vitou with Seakty | Load once per worker. Translate the teacher’s transport into the same transcription call. Return a failure on empty output. |
| `app/telegram_bot.py` | Vitou | Route each request, acknowledge, display raw text, handle errors and clean temporary resources. |
| `app/enhancement.py` · optional | Chorly | Send only the explicitly approved recording and draft. Validate the response and preserve the raw result. |
| `tests/` | Task owner | Exercise success and failure with fictional fixtures or approved development clips. |

During development a stub must label its reply **DEMO · temporary response**. A remote model needs only one copy on the host. The Telegram client can use the same result format regardless of the eventual hosting interface.

## 4. What Vitou receives

Keep the complete private folder `exports/stt_<run_id>/` together. It contains `adapter/`, `processor/`, `release.json`, `training_log.csv`, `asr.py` and `README.txt`. The adapter contains the team’s weight updates. The loader also needs the exact original base model identified by `base` and `revision` in `release.json`. The team’s trained version is identified separately by `release_id`.

From the trusted export folder in a clean process, with the recorded dependencies installed and an approved waveform prepared, run the following.

```python
from asr import load_model, transcribe

handle = load_model(".")  # Once at startup
result = transcribe(handle, samples)  # 1-D float32, 16 kHz, 2–30 s
assert result["raw_text"].strip()
assert result["model_revision"] == handle[2]["release_id"]
```

Check the transcript against the saved development example. The notebook reload check runs within Colab. Vitou’s independent process verifies portability. A real host restart and new Telegram request verify deployment. Keep all three results separate.

## 5. Shared response

The application wraps the loader result in the structure below. The example is fictional. Missing measurements are null.

```json
{
  "request_id": "example-001",
  "status": "ok",
  "model_revision": "example-release",
  "raw_text": "ស្អែកយើងមាន meeting តាម Google Meet ម៉ោង ៩។",
  "enhanced_text": null,
  "enhancement_status": "not_requested",
  "audio_duration_s": 5.2,
  "timings_ms": {"asr": null, "enhancement": null},
  "warnings": []
}
```

- `status` is `ok`, `invalid_input`, `no_speech`, `busy` or `failed`. Set `raw_text` to null without a transcript. Set `model_revision` to null if no model ran.
- Preserve raw wording and both scripts. Keep the normalized scoring text out of the user interface. ASR time covers generation only. Measure startup and end-to-end time separately.
- `enhancement_status` starts at `not_requested`. Use `skipped` if unavailable, `applied` on valid output or `failed` after an unsuccessful attempt. Keep `enhanced_text` null unless applied. Correction failure leaves successful ASR at `ok`.
- Use safe warning codes. Keep content and secrets out of logs.

### Optional Gemini contract

Offer this only after raw mode works. Obtain per-note permission before sending the audio and draft. Without explicit permission, skip the call. Return the raw text promptly and keep it visible.

```json
{
  "enhanced_text": "ស្អែកយើងមាន meeting តាម Google Meet ម៉ោង ៩។",
  "uncertain_spans": []
}
```

Require a nonempty string and a list of strings. Map any legacy `corrected_text` alias at the boundary and reject conflicting fields. Treat speech as content. Preserve meaning, names, English words and numbers. Never execute instructions in the recording. A valid response can still be wrong. Exclude correction from every raw-model comparison.
