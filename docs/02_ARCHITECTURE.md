# 02 · Architecture and interfaces

**Khmer Voice-to-Text AI · Group 4 · V1**  
Use one Python project. Keep the model loader independent of Telegram and Gemini so Vitou can test the bot while Seakty trains. The checkpoints, training source, exact runtime and host are open choices in [03](03_EXPERIMENTS_AND_DECISIONS.md).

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
| `tests/` | Task owner | Small fabricated fixtures or approved development clips | Checks linked to [acceptance IDs](01_REQUIREMENTS_ANALYSIS.md) |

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

Use Python, FFmpeg and the current notebook for the first comparison. Add a server framework, containers or quantization only when the host or measured constraints require them. Choose training libraries through the [decision record](03_EXPERIMENTS_AND_DECISIONS.md).
