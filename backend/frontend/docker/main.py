from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Any, List
from .extractor import extract_pdf_to_rows
import os
import json
import pandas as pd
from io import BytesIO


app = FastAPI(title="Oil Spill Lite API", version="0.1")


app.add_middleware(
CORSMiddleware,
allow_origins=["*"],
allow_credentials=True,
allow_methods=["*"],
allow_headers=["*"],
)


USE_S3 = os.getenv("USE_S3", "false").lower() == "true"
USE_BEDROCK = os.getenv("USE_BEDROCK", "false").lower() == "true"


if USE_S3:
import boto3
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
S3_OUTPUT_BUCKET = os.getenv("S3_OUTPUT_BUCKET", "oilspills-processed-data")
s3 = boto3.client("s3", region_name=AWS_REGION)


if USE_BEDROCK:
import boto3
bedrock = boto3.client("bedrock-runtime", region_name=os.getenv("AWS_REGION", "us-east-1"))
BEDROCK_MODEL_ID = os.getenv("BEDROCK_MODEL_ID", "anthropic.claude-3-5-sonnet-20240620-v1:0")


class ProcessResponse(BaseModel):
message: str
csv_preview: List[Dict[str, Any]]


@app.get("/health")
def health():
return {"status": "ok", "use_s3": USE_S3, "use_bedrock": USE_BEDROCK}


@app.post("/process_pdf", response_model=ProcessResponse)
async def process_pdf(file: UploadFile = File(...)):
try:
rows = extract_pdf_to_rows(await file.read())
if not rows:
raise HTTPException(status_code=400, detail="No rows parsed")


# CSV in-memory; save locally (and optionally to S3)
df = pd.DataFrame(rows)
csv_bytes = df.to_csv(index=False).encode("utf-8")
out_name = os.path.splitext(file.filename)[0] + "_parsed.csv"
with open(out_name, "wb") as f:
f.write(csv_bytes)


if USE_S3:
s3.put_object(Bucket=S3_OUTPUT_BUCKET, Key=f"input_csv/{out_name}", Body=csv_bytes)


return {"message": f"Parsed and saved {out_name}", "csv_preview": rows[:10]}
except Exception as e:
raise HTTPException(status_code=500, detail=str(e))


@app.post("/analyze", response_model=Dict[str, Any])
async def analyze(rows: List[Dict[str, Any]]):
"""Simple local analysis; if USE_BEDROCK true, calls Claude."""
try:
# local summary
total = 0.0
causes = {}
for r in rows:
v = float(str(r.get("volume_litres", 0)) or 0)
total += v
c = (r.get("cause") or "unknown").lower()
causes[c] = causes.get(c, 0) + 1


summary = {
raise HTTPException(status_code=500, detail=str(e))