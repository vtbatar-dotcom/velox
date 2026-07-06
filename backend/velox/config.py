import os
from pathlib import Path

MODEL_DIR = Path(os.getenv("MODEL_DIR", "/home/claude/velox/models")).resolve()

LLM_MODEL   = os.getenv("LLM_MODEL",   "Llama-3.2-3B-Instruct-Q4_0.gguf")
CODER_MODEL = os.getenv("CODER_MODEL", "Qwen2.5-Coder-1.5B-Instruct-Q4_0.gguf")
EMBED_MODEL = os.getenv("EMBED_MODEL", "nomic-embed-text-v1.5.Q8_0.gguf")

LLM_PATH   = str(MODEL_DIR / LLM_MODEL)
CODER_PATH = str(MODEL_DIR / CODER_MODEL)
EMBED_PATH = str(MODEL_DIR / EMBED_MODEL)

LLM_CTX    = int(os.getenv("LLM_CTX",   "4096"))
CODER_CTX  = int(os.getenv("CODER_CTX", "2048"))
EMBED_CTX  = int(os.getenv("EMBED_CTX", "512"))

N_THREADS      = int(os.getenv("N_THREADS",      str(os.cpu_count() or 8)))
CODER_THREADS  = int(os.getenv("CODER_THREADS",  str(max(2, (os.cpu_count() or 8) // 2))))

CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")

CHUNK_TOKENS = 500
CHUNK_OVERLAP = 50
