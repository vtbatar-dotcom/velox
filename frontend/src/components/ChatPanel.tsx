"use client";
import { useState, useRef, useEffect } from "react";
import { fetchChat, uploadDocument } from "@/lib/api";
import { Send, Paperclip, X, Loader2 } from "lucide-react";

interface Msg { role: "user"|"assistant"; content: string; }

export default function ChatPanel() {
  const [msgs, setMsgs] = useState<Msg[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [docs, setDocs] = useState<{id:string;filename:string}[]>([]);
  const [convId] = useState(() => Math.random().toString(36).slice(2));
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => { bottomRef.current?.scrollIntoView({behavior:"smooth"}); }, [msgs]);

  const onFile = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]; if (!file) return;
    const doc = await uploadDocument(file);
    setDocs(d => [...d, {id: doc.id, filename: doc.filename}]);
  };

  const send = async () => {
    if (!input.trim() || loading) return;
    const msg = input.trim(); setInput(""); setLoading(true);
    setMsgs(m => [...m, {role:"user", content:msg}]);
    setMsgs(m => [...m, {role:"assistant", content:""}]);
    try {
      for await (const tok of fetchChat(msg, convId, docs.map(d=>d.id))) {
        setMsgs(m => { const c=[...m]; c[c.length-1]={role:"assistant",content:c[c.length-1].content+tok}; return c; });
      }
    } finally { setLoading(false); }
  };

  return (
    <div className="flex flex-col h-full max-h-[calc(100vh-120px)]">
      {docs.length > 0 && (
        <div className="flex gap-2 flex-wrap mb-3">
          {docs.map(d => (
            <span key={d.id} className="flex items-center gap-1 bg-zinc-800 text-zinc-300 text-xs px-2 py-1 rounded-full">
              <Paperclip size={10}/> {d.filename}
              <button onClick={() => setDocs(ds=>ds.filter(x=>x.id!==d.id))}><X size={10}/></button>
            </span>
          ))}
        </div>
      )}
      <div className="flex-1 overflow-y-auto space-y-3 pr-1 mb-4">
        {msgs.length === 0 && (
          <div className="text-center text-zinc-600 mt-20 text-sm">
            <div className="text-2xl mb-2">💬</div>
            Start a conversation — or upload a document to chat with it
          </div>
        )}
        {msgs.map((m, i) => (
          <div key={i} className={`flex ${m.role==="user"?"justify-end":"justify-start"}`}>
            <div className={`max-w-[80%] rounded-xl px-4 py-2 text-sm leading-relaxed whitespace-pre-wrap ${
              m.role==="user" ? "bg-emerald-700 text-white" : "bg-zinc-800 text-zinc-100"
            }`}>
              {m.content || (loading && i===msgs.length-1 ? <Loader2 size={14} className="animate-spin"/> : "")}
            </div>
          </div>
        ))}
        <div ref={bottomRef}/>
      </div>
      <div className="flex gap-2 items-center border border-zinc-700 rounded-xl px-3 py-2 bg-zinc-900">
        <label className="cursor-pointer text-zinc-500 hover:text-zinc-300 transition-colors">
          <Paperclip size={16}/>
          <input type="file" className="hidden" accept=".pdf,.txt,.md,.csv" onChange={onFile}/>
        </label>
        <input value={input} onChange={e=>setInput(e.target.value)}
          onKeyDown={e=>e.key==="Enter"&&!e.shiftKey&&(e.preventDefault(),send())}
          placeholder="Message Velox..." className="flex-1 bg-transparent text-sm outline-none text-zinc-100 placeholder-zinc-600"/>
        <button onClick={send} disabled={loading||!input.trim()}
          className="text-emerald-500 hover:text-emerald-400 disabled:text-zinc-700 transition-colors">
          <Send size={16}/>
        </button>
      </div>
    </div>
  );
}
