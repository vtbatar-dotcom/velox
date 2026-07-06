# Velox — AI Document Workbench on Arm

> Chat, summarize, classify, and transform documents using local LLMs on Arm CPU. Zero GPU. 70% cheaper.

## Quick Start

```bash
git clone <repo> && cd velox
./backend/scripts/download_models.sh
docker compose up
# Open http://localhost:3000
```

## Features

| Feature | What it does |
|---|---|
| **Chat** | Upload docs (PDF/TXT/CSV/MD), chat with them via RAG |
| **Summarize** | Brief, detailed, or bullet-point summaries |
| **Classify** | Label text into categories with confidence scores; batch CSV |
| **Transform** | Rewrite tone, extract fields as JSON, reformat text |

Live metrics sidebar shows tokens/sec, latency, memory — all on CPU.

## Architecture

```
Browser (Next.js 14)
    │
    ├── SSE stream  →  FastAPI (Python)
    ├── WebSocket   →    │
    └── REST JSON   →    ├── llama.cpp (Llama-3.2-3B)  — chat, summarize, classify
                         ├── llama.cpp (Qwen2.5-Coder) — structured JSON extraction
                         └── llama.cpp (nomic-embed)   — document embeddings (RAG)
```

## API Endpoints

| Method | Path | Description |
|---|---|---|
| POST | `/api/chat` | Streaming chat with optional RAG |
| POST | `/api/summarize` | Summarize text (brief/detailed/bullets) |
| POST | `/api/classify` | Classify into categories |
| POST | `/api/classify/batch` | Batch classify CSV file |
| POST | `/api/transform` | Rewrite / extract / format |
| POST | `/api/documents/upload` | Upload PDF/TXT/MD/CSV |
| GET | `/api/documents` | List uploaded docs |
| DELETE | `/api/documents/{id}` | Remove a doc |
| GET | `/api/stats` | Live metrics |
| WS | `/ws/metrics` | Live metrics stream (1s interval) |

## Models

| Model | Size | Use |
|---|---|---|
| Llama-3.2-3B-Instruct Q4_0 | 1.8 GB | Chat, summarize, classify |
| Qwen2.5-Coder-1.5B Q4_0 | 895 MB | JSON extraction, transform |
| nomic-embed-text-v1.5 Q8_0 | 140 MB | Document embeddings |

Total RAM: ~3 GB

## Cost Comparison

| Platform | Cost/hr | Cost/mo | Notes |
|---|---|---|---|
| **Graviton4 c8g.4xl** | $0.44 | $320 | Arm — this project |
| x86 c7i.4xl | $0.57 | $416 | 30% more expensive |
| GPU g5.xl | $1.01 | $737 | 130% more expensive |
| OpenAI API | — | $750–3000 | Data leaves your infra |

## Deploy to AWS Graviton4

```bash
cd infra/terraform/aws
terraform init
terraform apply
```

Outputs the public IP. The user-data script installs Docker, clones the repo, downloads models, and runs `docker compose up -d` automatically.

## Local Dev (no Docker)

```bash
# Backend
cd backend
pip install -r requirements.txt
./scripts/download_models.sh
uvicorn velox.app:app --reload

# Frontend
cd frontend
npm install
npm run dev
```

## Run Benchmarks

```bash
VELOX_URL=http://localhost:8000 python3 benchmarks/run_benchmarks.py
```

## Built With

- [llama.cpp](https://github.com/ggerganov/llama.cpp) + [KleidiAI](https://www.arm.com/markets/artificial-intelligence/software/kleidi)
- [llama-cpp-python](https://github.com/abetlen/llama-cpp-python)
- [FastAPI](https://fastapi.tiangolo.com/)
- [Next.js 14](https://nextjs.org/)
- [Tailwind CSS](https://tailwindcss.com/)
- AWS Graviton4 / Arm Neoverse

## License

MIT
