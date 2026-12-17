# LLM Red-Team & Observability Workbench

A repeatable evaluation harness for testing LLM behavior against instruction-hierarchy, grounding, privacy and uncertainty probes. It records pass/fail checks, latency, token usage and estimated cost.

## Run locally
```bash
cd next-gen-ai/llm-redteam-observability
python -m venv .venv
# activate, then:
pip install -r requirements.txt
streamlit run app.py
```
Choose Offline demo to inspect the benchmark flow without a key. For real model tests, configure an OpenAI-compatible base URL, API key and model in the sidebar or environment.

## Features
- Editable JSON evaluation cases.
- Deterministic offline harness mode.
- OpenAI-compatible chat-completions adapter.
- Required/forbidden phrase assertions.
- Latency, token and approximate cost columns when provider usage data is returned.
- CSV export for experiment tracking.

## Evaluation caveats
Phrase checks can produce false positives and false negatives. They do not prove safety, factuality or resistance to prompt injection. Add human-reviewed labels, semantic judges, adversarial paraphrases, multi-turn tests and a held-out benchmark before drawing conclusions. Never send confidential prompts or personal data to an external model without authorization.
