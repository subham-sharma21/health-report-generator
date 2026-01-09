from io import BytesIO
from typing import Dict, Any
from docx import Document
import re

KEY_VALUE_RE = re.compile(r"^\s*([a-z0-9_]+)\s*:\s*(.*)$", re.IGNORECASE)

def parse_docx_bytes(bytes_content: bytes) -> Dict[str, Any]:
    doc = Document(BytesIO(bytes_content))
    out = {}
    texts = [p.text.strip() for p in doc.paragraphs if p.text and p.text.strip() != ""]
    for t in texts:
        m = KEY_VALUE_RE.match(t)
        if m:
            key = m.group(1).strip()
            val = m.group(2).strip()
            out[key] = val
    for i, t in enumerate(texts):
        if t.endswith(":"):
            key = t[:-1].strip()
            if i + 1 < len(texts):
                if key not in out:
                    out[key] = texts[i+1].strip()
    return out
