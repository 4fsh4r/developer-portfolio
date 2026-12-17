import os,re,time
from pathlib import Path
import requests
from dotenv import load_dotenv
from fastapi import FastAPI
from pydantic import BaseModel,Field
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
load_dotenv()
DOCS=Path(__file__).parent/"knowledge"
app=FastAPI(title="Agentic Research Copilot",version="1.0.0")
class ResearchRequest(BaseModel):
    question:str=Field(min_length=8,max_length=2000)
    top_k:int=Field(default=4,ge=1,le=8)
def load_docs():
    return [(p.name,p.read_text(encoding="utf-8")) for p in DOCS.glob("*.md")]
def retrieve(question,k):
    chunks=[]
    for name,body in load_docs():
        for i,para in enumerate([x.strip() for x in re.split(r"\n\s*\n",body) if x.strip()]):
            if not para.startswith("#"): chunks.append((name,i,para))
    if not chunks:return []
    corpus=[c[2] for c in chunks]
    matrix=TfidfVectorizer(stop_words="english",ngram_range=(1,2)).fit_transform(corpus+[question])
    scores=cosine_similarity(matrix[-1],matrix[:-1]).ravel()
    ranked=sorted(zip(scores,chunks),key=lambda x:x[0],reverse=True)[:k]
    return [{"source":f"{c[0]}#section-{c[1]+1}","excerpt":c[2],"relevance":round(float(s),3)} for s,c in ranked if s>0]
def synthesize(question,evidence):
    base=os.getenv("LLM_BASE_URL","").rstrip("/")
    key=os.getenv("LLM_API_KEY","")
    if not base or not key or key=="replace_me":return None
    prompt=("Answer only from the evidence below. If it is insufficient, say so. Cite factual paragraphs with [source]. Do not invent citations.\n"
      f"QUESTION: {question}\nEVIDENCE:\n"+"\n".join(f"[{e['source']}] {e['excerpt']}" for e in evidence))
    try:
        r=requests.post(base+"/chat/completions",headers={"Authorization":f"Bearer {key}"},
          json={"model":os.getenv("LLM_MODEL","gpt-4o-mini"),"temperature":0.2,"messages":[{"role":"user","content":prompt}]},timeout=45)
        r.raise_for_status();return r.json()["choices"][0]["message"]["content"]
    except Exception as exc:return f"Model request failed ({type(exc).__name__}); check endpoint settings."
@app.get("/health")
def health():return {"status":"ok","documents":len(list(DOCS.glob("*.md")))}
@app.post("/research")
def research(req:ResearchRequest):
    start=time.perf_counter()
    terms=[w for w in re.findall(r"[a-zA-Z]{4,}",req.question.lower()) if w not in {"what","with","from","that","this","about"}]
    plan=["Identify key concepts: "+", ".join(terms[:6]),"Retrieve relevant local passages","Synthesize and critique evidence coverage"]
    evidence=retrieve(req.question,req.top_k)
    answer=synthesize(req.question,evidence)
    mode="llm-assisted" if answer else "evidence-only"
    if not answer:
        answer=("Relevant evidence:\n\n"+"\n\n".join(f"- [{e['source']}] {e['excerpt']}" for e in evidence)
          if evidence else "No relevant evidence found. Add trusted Markdown documents or rephrase the question.")
    return {"question":req.question,"plan":plan,"answer":answer,"evidence":evidence,
      "critic":{"evidence_found":len(evidence),"review_required":not bool(evidence),
      "warning":None if evidence else "No supporting passages were retrieved."},
      "mode":mode,"latency_ms":round((time.perf_counter()-start)*1000,1)}
