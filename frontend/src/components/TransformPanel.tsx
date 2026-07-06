"use client";
import { useState } from "react";
import { fetchTransform } from "@/lib/api";
import { Loader2, Copy, Check } from "lucide-react";

const OPS = ["rewrite","extract","format"] as const;
const TONES = ["formal","casual","simple","technical"];
const FIELDS = ["name","date","amount","email","phone","address","company"];
const FORMATS = ["bullets","table","json","numbered list","markdown"];

export default function TransformPanel() {
  const [text, setText] = useState(""); const [op, setOp] = useState<typeof OPS[number]>("rewrite");
  const [tone, setTone] = useState("formal"); const [fields, setFields] = useState<string[]>(["name","date"]);
  const [fmt, setFmt] = useState("bullets");
  const [result, setResult] = useState<string|object>(""); const [loading, setLoading] = useState(false);
  const [copied, setCopied] = useState(false); const [err, setErr] = useState("");
  const [ms, setMs] = useState<number|null>(null);

  const params = op==="rewrite"?{tone}:op==="extract"?{fields}:{to:fmt};

  const run = async () => {
    if (!text.trim()) return; setLoading(true); setErr(""); setResult("");
    try {
      const r = await fetchTransform(text, op, params);
      setResult(r.result); setMs(r.processing_time_ms);
    } catch { setErr("Request failed."); } finally { setLoading(false); }
  };

  const resultStr = typeof result==="object"?JSON.stringify(result,null,2):result as string;
  const copy = () => { navigator.clipboard.writeText(resultStr); setCopied(true); setTimeout(()=>setCopied(false),1500); };

  return (
    <div className="max-w-5xl mx-auto space-y-4">
      <div className="flex gap-2">
        {OPS.map(o=>(
          <button key={o} onClick={()=>setOp(o)}
            className={`px-3 py-1 rounded-full text-sm font-medium transition-colors capitalize ${op===o?"bg-emerald-700 text-white":"bg-zinc-800 text-zinc-400 hover:text-zinc-200"}`}>{o}</button>
        ))}
      </div>
      <div className="flex gap-2 text-sm">
        {op==="rewrite"&&TONES.map(t=>(
          <button key={t} onClick={()=>setTone(t)} className={`px-2.5 py-1 rounded text-xs capitalize ${tone===t?"bg-zinc-600 text-white":"bg-zinc-800 text-zinc-500 hover:text-zinc-300"}`}>{t}</button>
        ))}
        {op==="extract"&&FIELDS.map(f=>(
          <button key={f} onClick={()=>setFields(fs=>fs.includes(f)?fs.filter(x=>x!==f):[...fs,f])}
            className={`px-2.5 py-1 rounded text-xs ${fields.includes(f)?"bg-zinc-600 text-white":"bg-zinc-800 text-zinc-500 hover:text-zinc-300"}`}>{f}</button>
        ))}
        {op==="format"&&FORMATS.map(f=>(
          <button key={f} onClick={()=>setFmt(f)} className={`px-2.5 py-1 rounded text-xs capitalize ${fmt===f?"bg-zinc-600 text-white":"bg-zinc-800 text-zinc-500 hover:text-zinc-300"}`}>{f}</button>
        ))}
      </div>
      <div className="grid grid-cols-2 gap-4">
        <div className="space-y-2">
          <div className="text-xs text-zinc-500">Input</div>
          <textarea value={text} onChange={e=>setText(e.target.value)} rows={12}
            placeholder="Text to transform..." className="w-full bg-zinc-900 border border-zinc-700 rounded-xl px-4 py-3 text-sm text-zinc-100 placeholder-zinc-600 outline-none focus:border-emerald-700 resize-none"/>
          <button onClick={run} disabled={loading||!text.trim()}
            className="px-5 py-2 bg-emerald-700 hover:bg-emerald-600 disabled:bg-zinc-800 disabled:text-zinc-600 text-white rounded-lg text-sm font-medium transition-colors flex items-center gap-2">
            {loading&&<Loader2 size={14} className="animate-spin"/>} Transform
          </button>
        </div>
        <div className="space-y-2">
          <div className="flex items-center justify-between">
            <div className="text-xs text-zinc-500">Output {ms&&<span className="ml-2 text-zinc-600">{ms.toFixed(0)}ms</span>}</div>
            {resultStr&&<button onClick={copy} className="text-zinc-500 hover:text-zinc-300">
              {copied?<Check size={14}/>:<Copy size={14}/>}
            </button>}
          </div>
          <div className="w-full h-[calc(100%-2rem)] min-h-56 bg-zinc-900 border border-zinc-700 rounded-xl px-4 py-3 text-sm text-zinc-100 whitespace-pre-wrap">
            {resultStr || <span className="text-zinc-600">Result appears here…</span>}
          </div>
        </div>
      </div>
      {err&&<div className="text-red-400 text-sm">{err}</div>}
    </div>
  );
}
