# STT-AI · Khmer–English voice notes

**Group 4 · Advanced Programming for Data Science · I5-AMS-DAS-B**  
V1 · 16 December 2026 · Four-week assignment

**Send the bot a short Telegram voice note. Get back what you said, in both languages.** People often switch between Khmer and English in the same sentence. We want the transcript to preserve that switch, including English names and technical terms.

> **Example of the intended transcript**  
> បងជួយ check file នៅក្នុង Google Drive មុន meeting ម៉ោង ៨ ផង។

This example is fictional. If the model drops “Drive” or changes the time, we count the mistake even if the rest of the sentence looks good.

## Where we are

Seakty compared four models on **38 Telegram recordings**. PhanithLIM had the lowest overall normalized character error rate (31.46%). We chose **[Thareah/Tha-ASR](https://huggingface.co/Thareah/Tha-ASR)** (31.69%) because the scores were close and it was trained for mixed Khmer–English speech. We still need to measure how well it preserves English terms in our own recordings.

## How we build it

```mermaid
flowchart TD
    P["38 development clips"] --> S["Select Tha-ASR"]
    D["Vath reviews new speech data"] --> R["Train and validation sets"]
    D --> T["Reserve a separate test set"]
    S --> F["Seakty trains one LoRA adapter"]
    R --> F
    F --> L["Validate, reload and freeze"]
    L --> E["Compare original and trained models"]
    T --> E
    L --> H["Vitou hosts the trained model"]
    H --> B["Telegram returns the raw transcript"]
```

The 38 recordings helped us choose the model. Keep them separate from training and final testing. We can start without collecting 20 recordings per member.

## What each person does next

| Person | Start now | Hand off |
|---|---|---|
| **Vath** | Send dataset links to Seakty before preprocessing. Prioritize natural Khmer with English words in the same utterance. | Approved audio, split files, source terms and counts |
| **Seakty** | Recover the exact Tha-ASR revision and review candidates with Vath. | One trained adapter, loader and before/after scores |
| **Vitou** | Connect the bot to a clearly labeled temporary response. Test invalid inputs. | A fresh-process reload and a live Telegram request to the hosted release |
| **Chorly** | Prepare mixed-language examples and check names, numbers and English terms in development transcripts. | Error examples and demo slides. Add opt-in Gemini correction only if time permits. |

## What we show in class

1. Show evidence that the team trained its own adapter and reloaded it.
2. Compare the original and trained Tha-ASR on the same reserved recordings. Show whether English terms survived.
3. Send a new approved voice note to the bot and identify the trained release that answered.

Report any regression or missing evidence. A local demo is useful for rehearsal. The hosting requirement stays open until the live request works.

[01 · Requirements](01_REQUIREMENTS_ANALYSIS.md) · [02 · Architecture](02_ARCHITECTURE.md) · [03 · Experiments and decisions](03_EXPERIMENTS_AND_DECISIONS.md) · [Coding instructions](../AGENTS.md)
