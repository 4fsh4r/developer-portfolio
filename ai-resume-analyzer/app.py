import re
import streamlit as st
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

SKILLS = ["python", "java", "sql", "mysql", "flask", "django", "fastapi",
          "spring boot", "react", "javascript", "html", "css", "git",
          "docker", "aws", "machine learning", "deep learning", "tensorflow",
          "pandas", "scikit-learn", "rest api", "linux"]

def normalize(text):
    return re.sub(r"\\s+", " ", text.lower()).strip()

def compare(resume, job):
    matrix = TfidfVectorizer(stop_words="english", ngram_range=(1, 2)).fit_transform([resume, job])
    return float(cosine_similarity(matrix[0:1], matrix[1:2])[0, 0])

st.set_page_config(page_title="AI Resume Analyzer", page_icon="📄")
st.title("AI Resume Analyzer")
st.caption("A transparent text-matching aid — not a hiring or suitability decision.")
resume = st.text_area("Paste resume text", height=220)
job = st.text_area("Paste job description", height=220)
if st.button("Analyze match", type="primary"):
    if len(resume.strip()) < 30 or len(job.strip()) < 30:
        st.warning("Please enter more text in both fields.")
    else:
        score = compare(normalize(resume), normalize(job))
        r, j = normalize(resume), normalize(job)
        present = [s for s in SKILLS if s in r]
        missing = [s for s in SKILLS if s in j and s not in r]
        st.metric("Text similarity", f"{score:.0%}")
        st.write("**Skills/keywords found in resume**")
        st.write(", ".join(present) if present else "No listed keywords found.")
        st.write("**Job-description keywords not found in resume**")
        st.write(", ".join(missing) if missing else "No gaps among the built-in keywords.")
        st.info("Similarity is based on shared text patterns. It is not a probability of getting shortlisted; review the actual requirements and add only skills you genuinely have.")
