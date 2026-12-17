# Omni AI Workbench

A multi-provider AI chat studio built with Streamlit and the OpenAI-compatible Chat Completions interface. It brings several model providers into one workspace while keeping provider identity and limitations visible.

## Features

- Chat with Groq, Google Gemini, OpenRouter, OpenAI API, local Ollama, or a custom OpenAI-compatible endpoint.
- Switch model IDs without changing the application code.
- Assistant roles: general, coding/Codex-style, research, study tutor and writing.
- Task modes for chat, code generation, debugging and beginner-friendly explanations.
- Compare two configured models using the same prompt.
- Upload PDF, TXT, Markdown, source code, JSON, CSV and SQL files for prompt context.
- Session-only API-key entry; no keys are stored in the repository or database.
- Ollama support for local inference without a hosted API key.

## Quick start

Python 3.10+ recommended.

```bash
cd next-gen-ai/omni-ai-workbench
python -m venv .venv
```

Windows PowerShell:
```powershell
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

macOS/Linux:
```bash
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Open the local Streamlit URL shown in the terminal.

## Free-first setup

1. **Groq:** create a key in the Groq console and choose a currently available free model. The default model ID is configurable in the sidebar.
2. **Gemini:** create an API key in Google AI Studio. Check the current quota and data-use terms for your account.
3. **OpenRouter:** create a key and use the free-model router or a model ID ending in `:free`. Free model availability and quotas can change.
4. **Ollama:** install Ollama, pull a model such as `qwen2.5-coder:7b`, start the local service, then select Ollama. Hardware requirements depend on model size and quantization.

The app includes starter model IDs, but provider model catalogues change. If a default stops working, replace it with a currently supported ID from that provider.

## Environment variables

Copy `.env.example` to `.env` if you want local defaults. Alternatively, enter keys in the sidebar at runtime. Do not commit `.env` or share API keys.

- `GROQ_API_KEY`
- `GEMINI_API_KEY`
- `OPENROUTER_API_KEY`
- `OPENAI_API_KEY`
- `OLLAMA_BASE_URL` (optional)

## Architecture

```text
Streamlit UI
  ├── Provider selector + model ID
  ├── Persona / task-mode prompt builder
  ├── Optional document text extraction
  ├── Chat history (session state)
  └── Compare-two-models view
          |
          v
OpenAI Python SDK (compatible Chat Completions)
  ├── Groq
  ├── Gemini OpenAI-compatible endpoint
  ├── OpenRouter
  ├── OpenAI API
  ├── Ollama local endpoint
  └── User-configured compatible endpoint
```

## What this is — and is not

This is a unified interface and provider adapter, not a single model containing 89% of other AI bots. It does not copy proprietary model weights or reproduce the exact GPT, Claude, Gemini or Codex products. "Coding / Codex-style" is a coding-assistant prompt mode, not OpenAI Codex.

There is no honest universal 98% accuracy guarantee. Accuracy must be measured on a defined, representative test set for each task. The app deliberately does not display fabricated accuracy scores.

## Security and limitations

- API keys entered in the UI are held in Streamlit session state and are not written by this app to disk.
- Hosted providers receive prompts and uploaded-file text. Review each provider's privacy and data-use terms before sending sensitive information.
- Uploaded PDF/text content is extracted locally and inserted into the model prompt. This is not full retrieval-augmented generation; text is capped at 50,000 characters.
- The app does not browse the web, execute generated code, or take actions in third-party apps.
- Free tiers are quota-limited and can change or be withdrawn.
- Local inference is bounded by the machine's RAM/VRAM and model size.

## Evaluation plan

Before making an accuracy claim:
1. Create a domain-specific test set with expected answers and source references.
2. Separate factual QA, coding, reasoning, summarisation and safety cases.
3. Score exact-match tasks automatically and open-ended tasks with a documented rubric plus human review.
4. Track hallucination rate, groundedness, refusal quality, latency and cost per provider/model.
5. Report sample size, confidence intervals and failure cases. Never collapse all tasks into one unsupported percentage.

## License

Add a license before distributing this project commercially.
