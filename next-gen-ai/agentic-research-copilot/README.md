# Agentic Research Copilot

An inspectable research workflow: plan a question, retrieve evidence from a local knowledge base, optionally synthesize with an OpenAI-compatible LLM, and return an evidence-coverage critique.

## Why it is more than a chatbot
- Visible plan / retrieve / synthesize / critique stages.
- TF-IDF retrieval with source-level evidence records.
- Optional model-provider integration; works without an API key in evidence-only mode.
- Abstains when no relevant local source is found.
- FastAPI interface with inspectable JSON trace.

## Run
```bash
cd next-gen-ai/agentic-research-copilot
python -m venv .venv
# activate, then:
pip install -r requirements.txt
cp .env.example .env
uvicorn app:app --reload
```
Open http://127.0.0.1:8000/docs. Add trusted Markdown files to the knowledge folder. Configure an OpenAI-compatible endpoint and key in .env to enable synthesis. Never commit real API keys.

## API
POST /research with JSON such as:
```json
{"question":"How should agent workflows be evaluated?","top_k":4}
```
GET /health

## Architecture
Planner → local retrieval → optional LLM synthesis → deterministic evidence critic → trace response.

## Limitations
This is a new portfolio implementation, not fully autonomous web research. Retrieval is local TF-IDF, the critic is a simple evidence-presence check, and the system does not browse the internet or execute external actions. Independently verify important conclusions.
