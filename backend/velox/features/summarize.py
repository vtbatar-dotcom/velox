"""Summarization — brief / detailed / bullets, with map-reduce for long text."""
import time
from ..inference import InferenceEngine
from ..documents import chunk_text

PROMPTS = {
    "brief": "Summarize the following text in 1-2 sentences.",
    "detailed": "Write a detailed summary paragraph of the following text.",
    "bullets": "Summarize the following text as concise bullet points.",
}
LONG_TEXT_WORDS = 1500  # ~2000 tokens


def summarize(text: str, mode: str, engine: InferenceEngine) -> dict:
    if mode not in PROMPTS:
        raise ValueError(f"mode must be one of {list(PROMPTS)}")
    t0 = time.time()
    system = PROMPTS[mode]

    if len(text.split()) > LONG_TEXT_WORDS:
        # map-reduce: summarize chunks, then merge
        partials = [
            engine.generate(c, "Summarize this text in 2-3 sentences.", max_tokens=200)
            for c in chunk_text(text, chunk_tokens=1500, overlap=0)
        ]
        text = "\n".join(partials)

    result = engine.generate(text, system, max_tokens=512, temperature=0.3)
    return {
        "summary": result.strip(),
        "mode": mode,
        "original_words": len(text.split()),
        "summary_words": len(result.split()),
        "processing_time_ms": round((time.time() - t0) * 1000, 1),
    }
