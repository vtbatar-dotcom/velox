"use client";
import { useState } from "react";
import { fetchClassify, fetchClassifyBatch } from "@/lib/api";
import { Loader2, Plus, X } from "lucide-react";

const PRESETS: Record<string,string[]> = {
  Sentiment:["positive","negative","neutral"],
  Priority:["high","medium","low","critical"],
  Topic:["technology","finance","health","sports","politics","entertainment"],
  Custom:[],
};

export default function ClassifyPanel() {
  const [text, setText] = useState(""); const [preset, setPreset] = useState("Sentiment");
  const [custom, setCustom] = useState<string[]>([]); const [newCat, setNewCat] = useState("");
  const [result, setResult] = useState<{label:string;confidence:number;reasoning:string}|null>(null);
  const [loading, setLoading] = useState(false); const [batchLoading, setBatchLoading] = useState(false);
  const [batchUrl, setBatchUrl] = useState(""); const [err, setErr] = useState("");
  const cats = preset === "Custom" ? custom : PRESETS[preset];

  const run = async () => {
    if (!text.trim()||!cats.length) return; setLoading(true); setErr(""); setResult(null);
    try { setResult(await fetchClassify(text, cats)); }
    catch { setErr("Request failed."); } finally { setLoading(false); }
  };

  const runBatch = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]; if (!file||!cats.length) return;
    setBatchLoading(true); setBatchUrl("");
    try {
      const res = await fetchClassifyBatch(file, cats);
      const blob = await res.blob();
      setBatchUrl(URL.createObjectURL(blob));
    } catch { setErr("Batch failed."); } finally { setBatchLoading(false); }
  };

  return (
    <div className="max-w-3xl mx-auto space-y-4">
      <div className="flex gap-2 flex-wrap">
        {Object.keys(PRESETS).map(p=>(
          <button key={p} onClick={()=>setPreset(p)}
            className={`px-3 py-1 rounded-full text-sm font-medium transition-colors ${preset===p?"bg-emerald-700 text-white":"bg-zinc-800 text-zinc-400 hover:text-zinc-200"}`}>{p}</button>
        ))}
      </div>
      {preset==="Custom"&&(
        <div className="flex gap-2 flex-wrap items-center">
          {custom.map(c=>(
            <span key={c} className="flex items-center gap-1 bg-zinc-800 text-zinc-300 text-xs px-2 py-1 rounded-full">
              {c}<button onClick={()=>setCustom(cs=>cs.filter(x=>x!==c))}><X size={10}/></button>
            </span>
          ))}
          <input value={newCat} onChange={e=>setNewCat(e.target.value)}
            onKeyDown={e=>e.key==="Enter"&&newCat.trim()&&(setCustom(c=>[...c,newCat.trim()]),setNewCat(""))}
            placeholder="Add category..." className="bg-zinc-800 text-sm text-zinc-200 px-2 py-1 rounded-full outline-none placeholder-zinc-600 w-32"/>
          <button onClick={()=>newCat.trim()&&(setCustom(c=>[...c,newCat.trim()]),setNewCat(""))}
            className="text-emerald-500"><Plus size={14}/></button>
        </div>
      )}
      <textarea value={text} onChange={e=>setText(e.target.value)} rows={6}
        placeholder="Text to classify..." className="w-full bg-zinc-900 border border-zinc-700 rounded-xl px-4 py-3 text-sm text-zinc-100 placeholder-zinc-600 outline-none focus:border-emerald-700 resize-none"/>
      <button onClick={run} disabled={loading||!text.trim()||!cats.length}
        className="px-5 py-2 bg-emerald-700 hover:bg-emerald-600 disabled:bg-zinc-800 disabled:text-zinc-600 text-white rounded-lg text-sm font-medium transition-colors flex items-center gap-2">
        {loading&&<Loader2 size={14} className="animate-spin"/>} Classify
      </button>
      {result&&(
        <div className="bg-zinc-900 border border-zinc-700 rounded-xl p-4 space-y-2">
          <div className="flex items-center gap-3">
            <span className="text-lg font-bold text-emerald-400">{result.label}</span>
            <div className="flex-1 h-2 bg-zinc-700 rounded-full overflow-hidden">
              <div className="h-full bg-emerald-600 rounded-full" style={{width:`${result.confidence*100}%`}}/>
            </div>
            <span className="text-xs text-zinc-500">{(result.confidence*100).toFixed(0)}%</span>
          </div>
          <p className="text-xs text-zinc-400">{result.reasoning}</p>
        </div>
      )}
      <div className="border-t border-zinc-800 pt-4">
        <div className="text-xs text-zinc-500 mb-2">Batch classify a CSV file</div>
        <label className="cursor-pointer inline-flex items-center gap-2 px-3 py-2 bg-zinc-800 hover:bg-zinc-700 text-zinc-300 rounded-lg text-sm transition-colors">
          {batchLoading?<Loader2 size={14} className="animate-spin"/>:null} Upload CSV
          <input type="file" className="hidden" accept=".csv" onChange={runBatch}/>
        </label>
        {batchUrl&&<a href={batchUrl} download="classified.csv" className="ml-3 text-sm text-emerald-400 underline">Download results</a>}
      </div>
      {err&&<div className="text-red-400 text-sm">{err}</div>}
    </div>
  );
}
