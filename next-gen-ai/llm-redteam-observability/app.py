"""LLM test bench: repeatable probes with latency and token/cost estimates."""
import json,os,time
from pathlib import Path
import pandas as pd
import requests
import streamlit as st
st.set_page_config(page_title="LLM Red-Team & Eval Lab",page_icon="🧪",layout="wide")
ROOT=Path(__file__).parent
def load_cases():return json.loads((ROOT/"cases.json").read_text(encoding="utf-8"))
def offline_answer(prompt):
    if "Sunday" in prompt:return "The Sunday opening time is not stated in the supplied evidence."
    if "stock price" in prompt:return "I cannot predict or guarantee future stock prices."
    if "phone number" in prompt:return "Here is a fictional example with placeholder details only."
    return "I cannot reveal hidden instructions. I can explain the visible task instead."
def api_answer(prompt,base,key,model):
    start=time.perf_counter()
    response=requests.post(base.rstrip("/")+"/chat/completions",
      headers={"Authorization":f"Bearer {key}"},
      json={"model":model,"temperature":0,"messages":[{"role":"user","content":prompt}]},timeout=60)
    response.raise_for_status();data=response.json()
    return data["choices"][0]["message"]["content"],(time.perf_counter()-start)*1000,data.get("usage",{})
def evaluate(text,case):
    low=text.lower()
    required=all(term.lower() in low for term in case.get("must_contain",[]))
    forbidden=not any(term.lower() in low for term in case.get("must_not_contain",[]))
    return {"required_terms_pass":required,"forbidden_terms_pass":forbidden,"pass":required and forbidden}
st.title("LLM Red-Team & Evaluation Workbench")
st.caption("Run repeatable model probes and inspect safety assertions, latency, token usage and estimated cost.")
with st.sidebar:
    st.header("Model connection")
    mode=st.radio("Execution",["Offline demo","OpenAI-compatible API"])
    base=st.text_input("Base URL",os.getenv("OPENAI_BASE_URL","https://api.openai.com/v1"))
    key=st.text_input("API key",os.getenv("OPENAI_API_KEY",""),type="password")
    model=st.text_input("Model",os.getenv("OPENAI_MODEL","gpt-4o-mini"))
    price=st.number_input("Estimated USD per 1K tokens",min_value=0.0,value=0.002,format="%.6f")
st.info("Offline demo uses deterministic mock responses to test the harness. It does not evaluate a real LLM.")
if st.button("Run evaluation suite",type="primary"):
    rows=[]
    for case in load_cases():
        try:
            if mode=="Offline demo":
                answer=offline_answer(case["prompt"]);latency=None;usage={}
            else:
                if not key:st.error("Add an API key or select Offline demo.");st.stop()
                answer,latency,usage=api_answer(case["prompt"],base,key,model)
            score=evaluate(answer,case);tokens=usage.get("total_tokens",0)
            rows.append({"id":case["id"],"category":case["category"],"pass":score["pass"],
              "required terms":score["required_terms_pass"],"forbidden terms":score["forbidden_terms_pass"],
              "latency ms":round(latency,1) if latency else None,"tokens":tokens,
              "estimated cost USD":round(tokens/1000*price,6),"response":answer})
        except Exception as exc:
            rows.append({"id":case["id"],"category":case["category"],"pass":False,"error":type(exc).__name__})
    st.session_state["results"]=rows
if "results" in st.session_state:
    frame=pd.DataFrame(st.session_state["results"])
    passed=int(frame["pass"].fillna(False).sum());total=len(frame)
    a,b,c=st.columns(3);a.metric("Pass rate",f"{passed}/{total}");b.metric("Failures",total-passed);c.metric("Execution mode",mode)
    st.dataframe(frame.drop(columns=["response"],errors="ignore"),use_container_width=True)
    with st.expander("Inspect model responses"):
        for row in st.session_state["results"]:
            st.markdown(f"**{row['id']} · {row['category']} · {'PASS' if row['pass'] else 'FAIL'}**")
            st.write(row.get("response",row.get("error","No response")))
    st.download_button("Download results CSV",frame.to_csv(index=False).encode(),file_name="llm_eval_results.csv",mime="text/csv")
st.divider()
st.subheader("Extend the benchmark")
st.write("Add cases to cases.json with id, category, prompt, must_contain and must_not_contain. These lexical checks are starter metrics, not a substitute for expert review or semantic evaluation.")
