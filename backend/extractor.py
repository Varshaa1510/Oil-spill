import pdfplumber
from io import BytesIO
from typing import List, Dict


def extract_pdf_to_rows(file_bytes: bytes) -> List[Dict]:
rows = []
with pdfplumber.open(BytesIO(file_bytes)) as pdf:
text = "\n".join([p.extract_text() or "" for p in pdf.pages])


# naive parse: look for key markers
def grab(label: str):
for line in text.splitlines():
if label.lower() in (line or "").lower():
return line.split(":", 1)[-1].strip()
return None


date = grab("date") or "unknown"
location = grab("location") or "unknown"
cause = grab("cause") or "unknown"
volume = grab("volume") or "0"


rows.append({
"date": date,
"location": location,
"cause": cause,
"volume_litres": ''.join([c for c in volume if c.isdigit() or c=='.']) or "0",
})
return rows