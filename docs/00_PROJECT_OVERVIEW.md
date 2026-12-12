# Khmer Voice-to-Text AI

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

- [01 · Requirements and acceptance](01_REQUIREMENTS_ANALYSIS.md) defines what must work and how to check it.
- [02 · Architecture and interfaces](02_ARCHITECTURE.md) defines what each part receives and returns.
- [03 · Experiments and decisions](03_EXPERIMENTS_AND_DECISIONS.md) records what is still open, how to choose and where the evidence belongs.
- [Repository instructions](../AGENTS.md) map a ClickUp task to a small, testable change.
