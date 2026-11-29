"use client";
import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { ArrowRight, Check, CheckCircle2, Circle, Download, FileText, ShieldCheck } from "lucide-react";
import { api, Application, Profile, currency, storedId, rememberId, messageOf } from "@/lib/api";

const steps=["Profile","Loan terms","Verification","Review","Decision"];
export default function Apply(){
 const [profiles,setProfiles]=useState<Profile[]>([]),[rate,setRate]=useState(0),[selected,setSelected]=useState(""),[app,setApp]=useState<Application|null>(null),[amount,setAmount]=useState("150000"),[months,setMonths]=useState("36"),[checked,setChecked]=useState(false),[busy,setBusy]=useState(false),[error,setError]=useState(""),[loading,setLoading]=useState(true),[retry,setRetry]=useState(0);
 const key=useRef(""),lock=useRef(false);
 useEffect(()=>{let current=true; async function load(){setError("");setLoading(true);
 try{const r=await api<{profiles:Profile[];annual_rate:number}>("profiles");const id=storedId();let previous:Application|null=null;
 if(id){const res=await fetch("/api/applications/"+encodeURIComponent(id),{cache:"no-store"});if(res.ok)previous=await res.json();else if(res.status===404)rememberId(null);else throw Error("Your saved application could not be loaded. Retry to continue.");}
 if(current){setProfiles(r.profiles);setRate(r.annual_rate);setSelected(previous?.profile_id??r.profiles[0]?.id??"");setApp(previous);}}
 catch(e){if(current)setError(messageOf(e));}finally{if(current)setLoading(false);}}
 load();return()=>{current=false;};},[retry]);
 const index=app?({started:1,terms:2,verification:3,decision:4}[app.stage]):0, profile=profiles.find(p=>p.id===selected);
 async function advance(){if(lock.current||!profile)return;lock.current=true;setBusy(true);setError("");
 try{let result:Application;
 if(!app){if(!key.current)key.current=crypto.randomUUID();result=await api<Application>("applications",{profile_id:selected},{"Idempotency-Key":key.current});rememberId(result.id);}
 else {const payload=index===1?{stage:"terms",amount:Number(amount),tenure:Number(months)}:{stage:index===2?"verification":"decision"};result=await api<Application>("applications/"+app.id+"/advance",payload);}
 setApp(result);setChecked(false);}
 catch(e){setError(messageOf(e));}finally{lock.current=false;setBusy(false);}}
 function reset(){rememberId(null);setApp(null);key.current="";setError("");setChecked(false);setAmount("150000");setMonths("36");}
 const titles=["Choose a demo borrower","Set your loan terms","Verify demo documents","Review your application",app?.status==="approved"?"Demo application approved":"Demo application declined"];
 const details=profile?[["Applicant",profile.name],["Monthly income",currency(profile.monthly_income)],["Demo limit",currency(profile.limit)],["Credit score",profile.credit_score]]:[];
 const summary=app?.amount?[["Requested amount",currency(app.amount)],["Tenure",app.tenure+" months"],["Annual rate",rate+"%"],["Monthly EMI",currency(app.emi??0)]]:[];
 return <div className="shell inner"><div className="eyebrow"><span className="dot"/>Fictional borrower journey</div><h1 className="page-title">Loan application</h1><p className="subtitle">Explore a simulated lending decision using a prepared borrower profile.</p>
 <div className="steps" aria-label="Application progress">{steps.map((s,i)=><div key={s} className={i===index?"current":i<index?"done":""} aria-current={i===index?"step":undefined}><span>{i<index?<Check size={13}/>:i+1}</span>{s}</div>)}</div>
 {loading?<div className="panel state">Loading application…</div>:!profiles.length?<div className="panel state" role="alert">{error||"No demo profiles available."} <button onClick={()=>setRetry(v=>v+1)}>Retry</button></div>:<div className="split"><section className="panel applypanel">
 <div className="eyebrow">Step {index+1} of 5</div><h2>{titles[index]}</h2>
 <form onSubmit={e=>{e.preventDefault();advance();}}>
 {index===0&&<fieldset><legend>Choose a fictional profile to use throughout this application.</legend>{profiles.map(p=><label className={"profile "+(selected===p.id?"active":"")} key={p.id}><input type="radio" name="profile" value={p.id} checked={selected===p.id} onChange={()=>{setSelected(p.id);key.current="";}}/><span className="initial">{p.name.split(" ").map(w=>w[0]).join("")}</span><span><b>{p.name}</b><small>{p.occupation}</small></span><span className="radio-mark">{selected===p.id?<CheckCircle2 size={19}/>:<Circle size={19}/>}</span></label>)}</fieldset>}
 {index===1&&<div className="fields"><label>Loan amount (INR)<input required type="number" min="10000" max="2000000" step="1" value={amount} onChange={e=>setAmount(e.target.value)}/><small>₹10,000 to ₹20,00,000</small></label><label>Repayment term (months)<input required type="number" min="6" max="72" step="1" value={months} onChange={e=>setMonths(e.target.value)}/><small>6 to 72 months · {rate}% illustrative annual rate</small></label></div>}
 {index===2&&<><p className="subtext">Two fictional records are available for this demo check.</p><div className="document"><FileText size={21}/> Identity record <small>Demo fixture</small></div><div className="document"><FileText size={21}/> Income record <small>Demo fixture</small></div><label className="check"><input type="checkbox" required checked={checked} onChange={e=>setChecked(e.target.checked)}/> Use these fictional records for verification.</label></>}
 {index===3&&<><p className="subtext">Review the confirmed terms before requesting a simulated decision.</p><dl className="facts">{summary.map(([k,v])=><div key={k}><dt>{k}</dt><dd>{v}</dd></div>)}</dl><div className="demo-note"><ShieldCheck size={16}/> Fictional documents verified</div></>}
 {index===4&&<><p className="subtext">{app?.reason}</p><dl className="facts">{summary.map(([k,v])=><div key={k}><dt>{k}</dt><dd>{v}</dd></div>)}</dl>{app?.status==="approved"&&<a className="btn primary" href={"/api/applications/"+app.id+"/letter"} download><Download size={17}/>Download demo sanction letter</a>}<button className="btn quiet" type="button" onClick={reset}>Start another application <ArrowRight size={15}/></button></>}
 {error&&<p role="alert" className="error">{error}</p>}
 {index<4&&<button className="btn primary" disabled={busy||(index===2&&!checked)}>{busy?"Saving…":["Continue with profile","Confirm terms","Verify documents","Request decision"][index]} <ArrowRight size={16}/></button>}</form></section>
 <aside className="aside"><div className="eyebrow">Application summary</div><h2>{profile?.name}</h2><dl className="facts">{details.slice(1).map(([k,v])=><div key={k}><dt>{k}</dt><dd>{v}</dd></div>)}</dl><div className="aside-end"><h3>Need a hand?</h3><p>Ask the assistant about terms, repayments or this demo profile.</p><Link className="text-link" href="/chat">Open assistant <ArrowRight size={15}/></Link></div></aside></div>}</div>;
}
