"""Chat feature — conversation history + RAG over uploaded documents."""
from ..inference import InferenceEngine
from ..documents import DocumentStore

conversations: dict[str, list] = {}

MAX_HISTORY = 20
SYSTEM_BASE = (
    "You are Velox, a fast AI assistant running locally on Arm CPU. "
    "Be concise and helpful."
)


def chat_stream(message: str, conversation_id: str,
                document_ids: list,
                engine: InferenceEngine, doc_store: DocumentStore):
    """Yields token strings; persists history when generation completes."""
    system = SYSTEM_BASE
    if document_ids:
        chunks = doc_store.search(message, document_ids, top_k=5)
        if chunks:
            ctx = "\n---\n".join(chunks)
            system += ("\n\nAnswer using the following document context when "
                       f"relevant:\n{ctx}")

    history = conversations.setdefault(conversation_id, [])
    history.append({"role": "user", "content": message})

    parts: list = []
    for token in engine.generate(history[-MAX_HISTORY:], system,
                                 max_tokens=1024, stream=True):
        parts.append(token)
        yield token

    history.append({"role": "assistant", "content": "".join(parts)})
