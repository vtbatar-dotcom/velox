"use client";
import { useEffect, useState } from "react";
import { connectMetricsWS } from "@/lib/api";

interface Metrics { tok_per_sec:number; last_latency_ms:number; model_memory_mb:number; cpu_percent:number; requests:number; }

export default function MetricsSidebar() {
  const [m, setM] = useState<Metrics|null>(null);
  useEffect(() => {
    const ws = connectMetricsWS(d => setM(d as Metrics));
    return () => ws.close();
  }, []);
  const stat = (label: string, val: string) => (
    <div key={label} className="flex justify-between items-center py-1.5 border-b border-zinc-800 last:border-0">
      <span className="text-xs text-zinc-500">{label}</span>
      <span className="text-xs font-mono text-zinc-200">{val}</span>
    </div>
  );
  return (
    <aside className="w-60 border-l border-zinc-800 p-4 hidden lg:flex flex-col gap-3 shrink-0">
      <div className="text-xs font-semibold text-zinc-500 uppercase tracking-wider">Live Metrics</div>
      <div className="rounded-md bg-emerald-950/60 border border-emerald-800 px-3 py-2">
        <div className="text-xs font-medium text-emerald-300">⚡ Arm Neoverse</div>
        <div className="text-xs text-emerald-500 mt-0.5">No GPU · llama.cpp</div>
      </div>
      <div className="flex flex-col">
        {m ? (<>
          {stat("Tokens/sec", `${m.tok_per_sec.toFixed(1)} t/s`)}
          {stat("Latency", `${m.last_latency_ms.toFixed(0)} ms`)}
          {stat("Memory", `${m.model_memory_mb.toFixed(0)} MB`)}
          {stat("CPU", `${m.cpu_percent.toFixed(0)}%`)}
          {stat("Requests", `${m.requests}`)}
        </>) : <div className="text-xs text-zinc-600 mt-2">Connecting...</div>}
      </div>
    </aside>
  );
}
