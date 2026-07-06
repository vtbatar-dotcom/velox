"""Transform — rewrite / extract / format."""
import time
from ..inference import InferenceEngine


def transform(text: str, operation: str, params: dict,
              engine: InferenceEngine) -> dict:
    t0 = time.time()
    if operation == "rewrite":
        tone = params.get("tone", "formal")
        result = engine.generate(
            text, f"Rewrite the following text in a {tone} tone. "
                  "Output only the rewritten text.", temperature=0.5)
    elif operation == "extract":
        fields = params.get("fields", [])
        result = engine.generate_json(
            text, f"Extract these fields from the text: {', '.join(fields)}. "
                  "Return a JSON object with those keys. Use null for missing fields.",
            model="coder")
    elif operation == "format":
        target = params.get("to", "bullets")
        result = engine.generate(
            text, f"Convert the following text to {target} format. "
                  "Output only the converted content.", temperature=0.2)
    else:
        raise ValueError("operation must be rewrite | extract | format")
    return {
        "result": result if isinstance(result, dict) else result.strip(),
        "operation": operation,
        "processing_time_ms": round((time.time() - t0) * 1000, 1),
    }
