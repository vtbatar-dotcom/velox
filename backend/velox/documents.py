"""DocumentStore — upload, chunk, embed, and search documents in memory."""
import io
import uuid
import time

import numpy as np

from . import config
from .inference import InferenceEngine


def extract_text(filename: str, data: bytes) -> str:
    name = filename.lower()
    if name.endswith(".pdf"):
        import fitz  # PyMuPDF
        text = []
        with fitz.open(stream=data, filetype="pdf") as doc:
            for page in doc:
                text.append(page.get_text())
        return "\n".join(text)
    # TXT / MD / CSV — treat as plain text
    return data.decode("utf-8", errors="replace")


def chunk_text(text: str, chunk_tokens: int = config.CHUNK_TOKENS,
               overlap: int = config.CHUNK_OVERLAP) -> list:
    """Word-based chunking (~0.75 words/token is close enough for RAG)."""
    words = text.split()
    chunk_words = int(chunk_tokens * 0.75)
    overlap_words = int(overlap * 0.75)
    if not words:
        return []
    chunks, i = [], 0
    while i < len(words):
        chunk = words[i:i + chunk_words]
        chunks.append(" ".join(chunk))
        if i + chunk_words >= len(words):
            break
        i += chunk_words - overlap_words
    return chunks


class DocumentStore:
    def __init__(self, engine: InferenceEngine):
        self.engine = engine
        self.docs = {}

    def upload(self, filename: str, data: bytes) -> dict:
        text = extract_text(filename, data)
        chunks = chunk_text(text)
        if not chunks:
            raise ValueError("No text could be extracted from the file.")
        t0 = time.time()
        vectors = np.array(self.engine.embed(chunks), dtype=np.float32)
        vectors /= np.linalg.norm(vectors, axis=1, keepdims=True) + 1e-9
        doc_id = uuid.uuid4().hex[:12]
        self.docs[doc_id] = {
            "id": doc_id,
            "filename": filename,
            "chunks": chunks,
            "vectors": vectors,
            "num_chunks": len(chunks),
            "words": len(text.split()),
            "embed_time_ms": round((time.time() - t0) * 1000, 1),
        }
        return self.list_docs(doc_id)[0]

    def search(self, query: str, doc_ids: list = None,
               top_k: int = 5) -> list:
        ids = [d for d in (doc_ids or self.docs.keys()) if d in self.docs]
        if not ids:
            return []
        q = np.array(self.engine.embed([query])[0], dtype=np.float32)
        q /= np.linalg.norm(q) + 1e-9
        scored: list[tuple[float, str]] = []
        for did in ids:
            doc = self.docs[did]
            sims = doc["vectors"] @ q  # cosine (vectors pre-normalized)
            for idx in np.argsort(sims)[::-1][:top_k]:
                scored.append((float(sims[idx]), doc["chunks"][idx]))
        scored.sort(key=lambda x: -x[0])
        return [c for _, c in scored[:top_k]]

    def list_docs(self, only_id: str = None) -> list:
        docs = [self.docs[only_id]] if only_id else self.docs.values()
        return [{k: d[k] for k in ("id", "filename", "num_chunks", "words", "embed_time_ms")}
                for d in docs]

    def delete_doc(self, doc_id: str) -> bool:
        return self.docs.pop(doc_id, None) is not None
