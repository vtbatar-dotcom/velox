const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export async function* fetchChat(
  message: string, conversationId: string, docIds: string[]
): AsyncGenerator<string> {
  const res = await fetch(`${API}/api/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message, conversation_id: conversationId, document_ids: docIds }),
  });
  const reader = res.body!.getReader();
  const dec = new TextDecoder();
  let buf = "";
  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    buf += dec.decode(value, { stream: true });
    const lines = buf.split("\n");
    buf = lines.pop()!;
    for (const line of lines) {
      if (line.startsWith("data: ") && line !== "data: [DONE]") {
        try { yield JSON.parse(line.slice(6)).token; } catch {}
      }
    }
  }
}

export const uploadDocument = (file: File) => {
  const fd = new FormData(); fd.append("file", file);
  return fetch(`${API}/api/documents/upload`, { method: "POST", body: fd }).then(r => r.json());
};
export const listDocuments = () => fetch(`${API}/api/documents`).then(r => r.json());
export const deleteDocument = (id: string) => fetch(`${API}/api/documents/${id}`, { method: "DELETE" });
export const fetchSummarize = (text: string, mode: string) =>
  fetch(`${API}/api/summarize`, { method:"POST", headers:{"Content-Type":"application/json"}, body: JSON.stringify({text,mode})}).then(r=>r.json());
export const fetchClassify = (text: string, categories: string[]) =>
  fetch(`${API}/api/classify`, { method:"POST", headers:{"Content-Type":"application/json"}, body: JSON.stringify({text,categories})}).then(r=>r.json());
export const fetchClassifyBatch = (file: File, categories: string[]) => {
  const fd = new FormData(); fd.append("file", file); fd.append("categories", JSON.stringify(categories));
  return fetch(`${API}/api/classify/batch`, {method:"POST", body:fd});
};
export const fetchTransform = (text: string, operation: string, params: object) =>
  fetch(`${API}/api/transform`, {method:"POST", headers:{"Content-Type":"application/json"}, body: JSON.stringify({text,operation,params})}).then(r=>r.json());
export const connectMetricsWS = (onMessage: (data: unknown) => void) => {
  const ws = new WebSocket(`${API.replace("http","ws")}/ws/metrics`);
  ws.onmessage = e => onMessage(JSON.parse(e.data));
  return ws;
};
