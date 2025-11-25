import os
import requests
import streamlit as st
import pandas as pd


BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")


st.set_page_config(page_title="Oil Spill Lite", layout="wide")
st.title("🛢️ Oil Spill — Lite")


with st.sidebar:
st.write("Backend:", BACKEND_URL)
if st.button("Health Check"):
try:
r = requests.get(f"{BACKEND_URL}/health", timeout=10)
st.success(r.json())
except Exception as e:
st.error(e)


st.header("1) Upload PDF → Parse")
uploaded = st.file_uploader("Upload PDF", type=["pdf"])
if uploaded and st.button("Process PDF"):
files = {"file": (uploaded.name, uploaded.getvalue(), "application/pdf")}
r = requests.post(f"{BACKEND_URL}/process_pdf", files=files)
if r.ok:
data = r.json()
st.success(data.get("message"))
st.dataframe(pd.DataFrame(data.get("csv_preview", [])))
else:
st.error(r.text)


st.header("2) Analyze (local or Claude)")
rows_json = st.text_area("Rows JSON (optional)", value="")
if st.button("Analyze"):
try:
rows = [] if not rows_json.strip() else pd.read_json(rows_json).to_dict(orient="records")
except Exception:
rows = []
if not rows:
st.info("Using the last parsed preview is not wired in Lite. Paste rows JSON if needed.")
r = requests.post(f"{BACKEND_URL}/analyze", json=rows)
st.write(r.json() if r.ok else r.text)