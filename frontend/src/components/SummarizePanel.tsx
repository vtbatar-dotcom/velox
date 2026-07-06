"use client";
import { useState } from "react";
import { fetchSummarize, uploadDocument } from "@/lib/api";
import { Loader2, Paperclip } from "lucide-react";

const MODES = ["brief","detailed","bullets"] as const;

export default function SummarizePanel() {
  const [text, setText] = useState(""); const [mode, setMode] = useState<typeof MODES[number]>("brief");
  const [result, setResult] = useState<{summary:string;original_words:number;summary_words:number;processing_time_ms:number}|null>(null);
  const [loading, setLoading] = useState(false); const [err, setErr] = useState("");

  const onFile = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]; if (!file) return;
    const doc = await uploadDocument(file);
    setText(`[Uploaded: ${doc.filename} — ${doc.words} words. Type your text or use the doc via chat.]`);
  };

  const run = async () => {
    if (!text.trim()) return; setLoading(true); setErr(""); setResult(null);
    try { setResult(await fetchSummarize(text, mode)); }
    catch { setErr("Request failed. Is the backend running?"); }
    finally { setLoading(false); }
  };

  return (
    <div className="max-w-3xl mx-auto space-y-4">
      <div className="flex gap-2 items-center">
        {MODES.map(m => (
          <button key={m} onClick={()=>setMode(m)}
            className={`px-3 py-1 rounded-full text-sm font-medium transition-colors capitalize ${mode===m?"bg-emerald-700 text-white":"bg-zinc-800 text-zinc-400 hover:text-zinc-200"}`}>
            {m}
          </button>
        ))}
        <label className="ml-auto cursor-pointer flex items-center gap-1 text-xs text-zinc-500 hover:text-zinc-300">
          <Paperclip size={12}/> Upload file
          <input type="file" className="hidden" accept=".pdf,.txt,.md,.csv" onChange={onFile}/>
        </label>
      </div>
      <textarea value={text} onChange={e=>setText(e.target.value)}
        placeholder="Paste text to summarize..." rows={10}
        className="w-full bg-zinc-900 border border-zinc-700 rounded-xl px-4 py-3 text-sm text-zinc-100 placeholder-zinc-600 outline-none focus:border-emerald-700 resize-none"/>
      <button onClick={run} disabled={loading||!text.trim()}
        className="px-5 py-2 bg-emerald-700 hover:bg-emerald-600 disabled:bg-zinc-800 disabled:text-zinc-600 text-white rounded-lg text-sm font-medium transition-colors flex items-center gap-2">
        {loading && <Loader2 size={14} className="animate-spin"/>} Summarize
      </button>
      {err && <div className="text-red-400 text-sm">{err}</div>}
      {result && (
        <div className="bg-zinc-900 border border-zinc-700 rounded-xl p-4 space-y-3">
          <div className="flex gap-3 text-xs text-zinc-500">
            <span>{result.original_words} → {result.summary_words} words</span>
            <span>·</span><span>{result.processing_time_ms.toFixed(0)} ms</span>
          </div>
          <p className="text-sm text-zinc-100 leading-relaxed whitespace-pre-wrap">{result.summary}</p>
        </div>
      )}
    </div>
  );
}
