"use client";
import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { ArrowRight, ArrowUp, MessageSquare, RotateCcw } from "lucide-react";
import { api, storedId, messageOf } from "@/lib/api";

type Turn={question:string;reply:string;mode:string;latency_ms:number};
const suggestions=["How does EMI work?", "What happens after verification?", "How do I start an application?"];
export default function Chat(){
 const [turns,setTurns]=useState<Turn[]>([]),[input,setInput]=useState(""),[busy,setBusy]=useState(false),[err,setErr]=useState(""),[pending,setPending]=useState("");
 const bottom=useRef<HTMLDivElement>(null),lock=useRef(false);
 useEffect(()=>{if(turns.length||busy)bottom.current?.scrollIntoView({block:"nearest"});},[turns,busy]);
 async function send(text:string){const question=text.trim();if(!question||lock.current)return; lock.current=true;setBusy(true);setErr("");setPending(question);setInput("");
 try{const r=await api<Omit<Turn,"question">>("chat",{message:question,application_id:storedId()||undefined});setTurns(v=>[...v,{question,...r}]);}
 catch(e){setErr(messageOf(e));setInput(question);}finally{setBusy(false);lock.current=false;setPending("");}}
 return <div className="shell inner"><div className="eyebrow"><span className="dot"/>Borrower support</div><h1 className="page-title">Loan assistant</h1><p className="subtitle">Explore demo terms, repayments and the application process.</p>
 <div className="split"><section className="panel chatpanel"><div className="panel-head"><h2><MessageSquare size={19}/> FinMate assistant</h2><button className="small-button" disabled={busy||!turns.length} onClick={()=>{setTurns([]);setErr("");setInput("");}}><RotateCcw size={13}/> Reset</button></div>
 <div className="thread" aria-live="polite"><div className="msg assistant"><b>FinMate</b><p>What would you like to know about your demo loan?</p></div>{turns.map((t,i)=><div key={i}><div className="msg user"><b>You</b><p>{t.question}</p></div><div className="msg assistant"><b>FinMate</b><p>{t.reply}</p><small>{t.mode.toLowerCase().includes("gemini")?"Gemini":"Local assistant"} · {t.latency_ms} ms</small></div></div>)}{busy&&<><div className="msg user"><b>You</b><p>{pending}</p></div><div className="msg assistant">Preparing a response…</div></>}<div ref={bottom}/></div>
 {err&&<p role="alert" className="error">{err}</p>}
 <form className="composer" onSubmit={e=>{e.preventDefault();send(input);}}><input aria-label="Message" placeholder="Ask about your demo loan…" maxLength={500} value={input} onChange={e=>setInput(e.target.value)}/><button aria-label="Send message" disabled={busy||!input.trim()}><ArrowUp size={20}/></button></form></section>
 <aside className="aside"><h2>Suggested questions</h2>{suggestions.map(t=><button key={t} className="suggest" disabled={busy} onClick={()=>send(t)}>{t}<ArrowRight size={16}/></button>)}<div className="aside-end"><h3>Ready to apply?</h3><p>Use a fictional profile to explore a complete demo application.</p><Link href="/apply" className="text-link">Open application <ArrowRight size={15}/></Link></div></aside></div></div>;
}
