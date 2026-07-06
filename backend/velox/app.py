"""Velox API — all routes + WebSockets."""
import asyncio
import json
import time

from fastapi import FastAPI, UploadFile, File, Form, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, PlainTextResponse
from pydantic import BaseModel

from . import config
from .inference import InferenceEngine
from .documents import DocumentStore
from .metrics import MetricsTracker
from .features import chat as chat_feature
from .features.summarize import summarize as do_summarize
from .features.classify import classify as do_classify, classify_batch
from .features.transform import transform as do_transform

app = FastAPI(title="Velox API", version="0.1.0")
app.add_middleware(
    CORSMiddleware, allow_origins=config.CORS_ORIGINS,
    allow_methods=["*"], allow_headers=["*"],
)

engine = InferenceEngine(lazy=True)  # models load on first use
doc_store = DocumentStore(engine)
metrics = MetricsTracker(engine)


# ---------- schemas ----------
class ChatRequest(BaseModel):
    message: str
    conversation_id: str = "default"
    document_ids: list = []

class SummarizeRequest(BaseModel):
    text: str
    mode: str = "brief"

class ClassifyRequest(BaseModel):
    text: str
    categories: list

class TransformRequest(BaseModel):
    text: str
    operation: str
    params: dict = {}


# ---------- health / stats ----------
@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/api/stats")
def stats():
    return metrics.snapshot()


# ---------- chat (SSE) ----------
@app.post("/api/chat")
async def chat(req: ChatRequest):
    def sse():
        t0 = time.time()
        try:
            for token in chat_feature.chat_stream(
                    req.message, req.conversation_id, req.document_ids,
                    engine, doc_store):
                yield f"data: {json.dumps({'token': token})}\n\n"
            yield "data: [DONE]\n\n"
        finally:
            metrics.record("chat", (time.time() - t0) * 1000)
    return StreamingResponse(sse(), media_type="text/event-stream")


# ---------- documents ----------
@app.post("/api/documents/upload")
async def upload_document(file: UploadFile = File(...)):
    data = await file.read()
    try:
        doc = await asyncio.to_thread(doc_store.upload, file.filename, data)
    except ValueError as e:
        raise HTTPException(400, str(e))
    metrics.record("upload", doc["embed_time_ms"])
    return doc

@app.get("/api/documents")
def list_documents():
    return doc_store.list_docs()

@app.delete("/api/documents/{doc_id}")
def delete_document(doc_id: str):
    if not doc_store.delete_doc(doc_id):
        raise HTTPException(404, "document not found")
    return {"deleted": doc_id}


# ---------- summarize / classify / transform ----------
@app.post("/api/summarize")
async def summarize(req: SummarizeRequest):
    try:
        result = await asyncio.to_thread(do_summarize, req.text, req.mode, engine)
    except ValueError as e:
        raise HTTPException(400, str(e))
    metrics.record("summarize", result["processing_time_ms"])
    return result

@app.post("/api/classify")
async def classify(req: ClassifyRequest):
    if not req.categories:
        raise HTTPException(400, "categories cannot be empty")
    result = await asyncio.to_thread(do_classify, req.text, req.categories, engine)
    metrics.record("classify", result["processing_time_ms"])
    return result

@app.post("/api/classify/batch")
async def classify_batch_endpoint(
        file: UploadFile = File(...), categories: str = Form(...)):
    cats = json.loads(categories)
    t0 = time.time()
    try:
        out_csv = await asyncio.to_thread(
            classify_batch, await file.read(), cats, engine)
    except ValueError as e:
        raise HTTPException(400, str(e))
    metrics.record("classify_batch", (time.time() - t0) * 1000)
    return PlainTextResponse(out_csv, media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=classified.csv"})

@app.post("/api/transform")
async def transform(req: TransformRequest):
    try:
        result = await asyncio.to_thread(
            do_transform, req.text, req.operation, req.params, engine)
    except ValueError as e:
        raise HTTPException(400, str(e))
    metrics.record("transform", result["processing_time_ms"])
    return result


# ---------- websockets ----------
@app.websocket("/ws/chat")
async def ws_chat(ws: WebSocket):
    await ws.accept()
    try:
        while True:
            req = json.loads(await ws.receive_text())
            gen = chat_feature.chat_stream(
                req["message"], req.get("conversation_id", "default"),
                req.get("document_ids", []), engine, doc_store)
            loop = asyncio.get_event_loop()
            it = iter(gen)
            while True:
                token = await loop.run_in_executor(None, lambda: next(it, None))
                if token is None:
                    break
                await ws.send_json({"token": token})
            await ws.send_json({"done": True})
    except WebSocketDisconnect:
        pass

@app.websocket("/ws/metrics")
async def ws_metrics(ws: WebSocket):
    await ws.accept()
    try:
        while True:
            await ws.send_json(metrics.snapshot())
            await asyncio.sleep(1)
    except WebSocketDisconnect:
        pass
