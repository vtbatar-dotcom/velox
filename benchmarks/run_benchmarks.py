#!/usr/bin/env python3
"""Velox benchmark suite — hits all endpoints and reports tok/s, latency, throughput."""
import time, json, requests, statistics, sys, csv, io, os

BASE = os.getenv("VELOX_URL", "http://localhost:8000")
RESULTS = {}

def section(title): print(f"\n{'='*50}\n  {title}\n{'='*50}")
def ok(label, val): print(f"  {'✓'} {label:<30} {val}")

# ---------- 1. Chat (TTFT + tok/s) ----------
section("Chat — TTFT & Token Rate")
prompts = ["What is Arm's KleidiAI?", "Explain llama.cpp in two sentences.",
           "What is the capital of France?", "Describe the difference between CPU and GPU inference."]
ttfts, tok_rates = [], []
for p in prompts:
    t0 = time.time(); first = None; tokens = 0
    with requests.post(f"{BASE}/api/chat", json={"message":p,"conversation_id":"bench"}, stream=True) as r:
        for line in r.iter_lines():
            if line and line.startswith(b"data: ") and line!=b"data: [DONE]":
                if first is None: first = time.time() - t0
                tokens += 1
    elapsed = time.time() - t0
    ttfts.append(first or elapsed); tok_rates.append(tokens/elapsed if elapsed>0 else 0)
ok("Avg TTFT", f"{statistics.mean(ttfts)*1000:.0f} ms")
ok("Avg tok/s", f"{statistics.mean(tok_rates):.1f}")
RESULTS["chat"] = {"avg_ttft_ms": statistics.mean(ttfts)*1000, "avg_tok_per_sec": statistics.mean(tok_rates)}

# ---------- 2. Summarize ----------
section("Summarize — latency by length")
texts = {
    "short": "The quick brown fox jumps over the lazy dog. " * 5,
    "medium": "Artificial intelligence is transforming computing. " * 50,
    "long": "Machine learning models require significant compute. " * 200,
}
for length, text in texts.items():
    t0 = time.time()
    r = requests.post(f"{BASE}/api/summarize", json={"text":text,"mode":"brief"}).json()
    ok(f"  {length}", f"{(time.time()-t0)*1000:.0f} ms — {r.get('summary_words',0)} words")
RESULTS["summarize"] = {k: len(t) for k,t in texts.items()}

# ---------- 3. Classify ----------
section("Classify — throughput (20 items)")
cats = ["positive","negative","neutral"]
items = ["I love this product!","This is terrible.","It works okay.","Amazing quality!","Very disappointing."] * 4
t0 = time.time()
for item in items:
    requests.post(f"{BASE}/api/classify", json={"text":item,"categories":cats})
elapsed = time.time()-t0
ok("Total items", f"{len(items)}")
ok("Total time", f"{elapsed:.1f}s")
ok("Throughput", f"{len(items)/elapsed:.2f} items/sec")
RESULTS["classify"] = {"items": len(items), "throughput": len(items)/elapsed}

# ---------- 4. Transform ----------
section("Transform — rewrite & extract")
sample = "The quarterly earnings report shows revenue of $4.2B, up 12% YoY. CEO Jane Smith announced plans to expand into European markets."
for op, params in [("rewrite",{"tone":"formal"}),("extract",{"fields":["revenue","ceo","percentage"]}),("format",{"to":"bullets"})]:
    t0 = time.time()
    requests.post(f"{BASE}/api/transform", json={"text":sample,"operation":op,"params":params})
    ok(f"  {op}", f"{(time.time()-t0)*1000:.0f} ms")
RESULTS["transform"] = {"sample_len": len(sample)}

# ---------- Stats ----------
section("Final Stats")
s = requests.get(f"{BASE}/api/stats").json()
ok("tok/s (last)", f"{s.get('tok_per_sec',0):.1f}")
ok("Memory", f"{s.get('model_memory_mb',0):.0f} MB")
ok("Total requests", f"{s.get('requests',0)}")
RESULTS["system"] = s

out = "benchmarks/results.json"
os.makedirs("benchmarks", exist_ok=True)
with open(out,"w") as f: json.dump(RESULTS, f, indent=2)
print(f"\n  Results saved to {out}\n")
