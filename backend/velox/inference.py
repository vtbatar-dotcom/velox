"""InferenceEngine — wraps llama-cpp-python for generation, JSON mode, embeddings."""
import time
import json
import threading
from typing import Iterator, Optional

from llama_cpp import Llama

from . import config


class InferenceEngine:
    def __init__(self, lazy: bool = False):
        self._llm: Optional[Llama] = None
        self._coder: Optional[Llama] = None
        self._embedder: Optional[Llama] = None
        self._lock = threading.Lock()  # llama.cpp contexts aren't thread-safe
        self._last_latency_ms = 0.0
        self._last_tok_per_sec = 0.0
        self._total_tokens = 0
        if not lazy:
            self.load_all()

    # ---------- loading ----------
    def load_all(self):
        _ = self.llm, self.coder, self.embedder

    @property
    def llm(self) -> Llama:
        if self._llm is None:
            self._llm = Llama(
                model_path=config.LLM_PATH,
                n_ctx=config.LLM_CTX,
                n_threads=config.N_THREADS,
                verbose=False,
            )
        return self._llm

    @property
    def coder(self) -> Llama:
        if self._coder is None:
            self._coder = Llama(
                model_path=config.CODER_PATH,
                n_ctx=config.CODER_CTX,
                n_threads=config.CODER_THREADS,
                verbose=False,
            )
        return self._coder

    @property
    def embedder(self) -> Llama:
        if self._embedder is None:
            self._embedder = Llama(
                model_path=config.EMBED_PATH,
                n_ctx=config.EMBED_CTX,
                n_threads=config.CODER_THREADS,
                embedding=True,
                verbose=False,
            )
        return self._embedder

    # ---------- generation ----------
    def _messages(self, prompt_or_history, system_prompt: str):
        msgs = [{"role": "system", "content": system_prompt}]
        if isinstance(prompt_or_history, str):
            msgs.append({"role": "user", "content": prompt_or_history})
        else:
            msgs.extend(prompt_or_history)
        return msgs

    def generate(self, prompt, system_prompt: str = "You are a helpful assistant.",
                 max_tokens: int = 1024, temperature: float = 0.7,
                 stream: bool = False, model: str = "llm"):
        """Return full string, or an iterator of token strings if stream=True."""
        llm = self.llm if model == "llm" else self.coder
        msgs = self._messages(prompt, system_prompt)

        if not stream:
            with self._lock:
                t0 = time.time()
                out = llm.create_chat_completion(
                    messages=msgs, max_tokens=max_tokens, temperature=temperature)
                self._record(out["usage"]["completion_tokens"], time.time() - t0)
            return out["choices"][0]["message"]["content"]

        def token_iter() -> Iterator[str]:
            with self._lock:
                t0 = time.time()
                n = 0
                for chunk in llm.create_chat_completion(
                        messages=msgs, max_tokens=max_tokens,
                        temperature=temperature, stream=True):
                    delta = chunk["choices"][0]["delta"]
                    tok = delta.get("content")
                    if tok:
                        n += 1
                        yield tok
                self._record(n, time.time() - t0)
        return token_iter()

    def generate_json(self, prompt: str, system_prompt: str,
                      max_tokens: int = 1024, model: str = "coder") -> dict:
        """JSON-mode generation, guaranteed-parseable output (retries once)."""
        llm = self.coder if model == "coder" else self.llm
        msgs = self._messages(prompt, system_prompt)
        for attempt in range(2):
            with self._lock:
                t0 = time.time()
                out = llm.create_chat_completion(
                    messages=msgs, max_tokens=max_tokens, temperature=0.1,
                    response_format={"type": "json_object"})
                self._record(out["usage"]["completion_tokens"], time.time() - t0)
            text = out["choices"][0]["message"]["content"]
            try:
                return json.loads(text)
            except json.JSONDecodeError:
                if attempt == 1:
                    raise
        return {}

    # ---------- embeddings ----------
    def embed(self, texts: list) -> list[list[float]]:
        with self._lock:
            res = self.embedder.create_embedding(texts)
        return [d["embedding"] for d in res["data"]]

    # ---------- metrics ----------
    def _record(self, tokens: int, elapsed: float):
        self._last_latency_ms = elapsed * 1000
        self._last_tok_per_sec = tokens / elapsed if elapsed > 0 else 0.0
        self._total_tokens += tokens

    def get_metrics(self) -> dict:
        import psutil
        proc = psutil.Process()
        return {
            "tok_per_sec": round(self._last_tok_per_sec, 1),
            "last_latency_ms": round(self._last_latency_ms, 1),
            "model_memory_mb": round(proc.memory_info().rss / 1024 / 1024, 1),
            "total_tokens": self._total_tokens,
        }
