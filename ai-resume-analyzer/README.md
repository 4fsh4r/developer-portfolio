# AI Resume Analyzer

A lightweight Streamlit tool that compares resume text with a job description using TF-IDF and cosine similarity. It also extracts a transparent keyword-based skills checklist. It does not make hiring decisions.

## Run
```bash
cd ai-resume-analyzer
python -m venv .venv
pip install -r requirements.txt
streamlit run app.py
```
Paste resume and job-description text into the app. No document is uploaded or stored.
