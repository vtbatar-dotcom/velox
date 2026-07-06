"""Classification — single text and batch CSV."""
import csv
import io
import json
import time
from ..inference import InferenceEngine


def classify(text: str, categories: list, engine: InferenceEngine) -> dict:
    t0 = time.time()
    system = (
        "Classify the user's text into exactly one of these categories: "
        f"{json.dumps(categories)}. "
        'Respond with JSON only: {"label": "<category>", "confidence": <0.0-1.0>, '
        '"reasoning": "<one sentence>"}'
    )
    result = engine.generate_json(text, system, model="llm")
    label = result.get("label")
    if label not in categories:
        label = next((c for c in categories
                      if c.lower() in str(label).lower()), categories[0])
    return {
        "label": label,
        "confidence": float(result.get("confidence", 0.5)),
        "reasoning": result.get("reasoning", ""),
        "processing_time_ms": round((time.time() - t0) * 1000, 1),
    }


def classify_batch(csv_bytes: bytes, categories: list,
                   engine: InferenceEngine, text_column: str = None) -> str:
    """Returns CSV string with label + confidence columns appended."""
    text = csv_bytes.decode("utf-8", errors="replace")
    reader = csv.DictReader(io.StringIO(text))
    rows = list(reader)
    if not rows:
        raise ValueError("CSV is empty")
    fieldnames = list(reader.fieldnames or [])
    col = text_column or ("text" if "text" in fieldnames else fieldnames[0])
    out_fields = fieldnames + ["label", "confidence"]
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=out_fields, extrasaction="ignore")
    writer.writeheader()
    for row in rows:
        r = classify(row.get(col, ""), categories, engine)
        row["label"] = r["label"]
        row["confidence"] = r["confidence"]
        writer.writerow(row)
    return out.getvalue()
