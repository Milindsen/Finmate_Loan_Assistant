"use client";
import Link from "next/link";
import { useState } from "react";
import { ArrowRight, ArrowUpRight, Calculator, Check, FileCheck2, MessagesSquare, ChartNoAxesCombined } from "lucide-react";
import { currency } from "@/lib/api";

const routes = [
 {url:"/apply",title:"Loan application",text:"Compare terms, verify a fictional profile and review the lending decision.",icon:FileCheck2},
 {url:"/chat",title:"Loan assistant",text:"Ask how repayments work or get help with the next step in your application.",icon:MessagesSquare},
 {url:"/dashboard",title:"Operations analytics",text:"Explore application drop-offs, decision times and assistant performance.",icon:ChartNoAxesCombined}
];
export default function Home(){
 const [amount,setAmount]=useState(300000),[months,setMonths]=useState(36);
 const r=.1099/12, emi=amount*r/(1-Math.pow(1+r,-months));
 return <div className="shell"><div className="hero"><section className="intro">
 <div className="eyebrow"><span className="dot"/>Lending workspace</div>
 <h1>Your loan,<br/><em>in focus.</em></h1><p className="lead">Explore a personal loan from the first estimate to the final decision. Try every step with a fictional borrower profile.</p>
 <div className="actions"><Link href="/apply" className="btn primary">Start an application <ArrowRight size={17}/></Link><Link href="/chat" className="btn quiet">Ask the assistant <ArrowUpRight size={16}/></Link></div>
 <div className="demo-note"><Check size={14}/> Demo workspace · No personal details required</div>
 </section><section className="estimate"><div className="calc-title"><span><Calculator size={18}/> Repayment calculator</span><small>INR</small></div>
 <label className="field-line" htmlFor="loan-amount">Loan amount <strong>{currency(amount)}</strong></label><input id="loan-amount" type="range" min="10000" max="1000000" step="10000" value={amount} onChange={e=>setAmount(+e.target.value)}/><div className="range-limits"><span>₹10,000</span><span>₹10,00,000</span></div>
 <div className="field-line">Repayment term</div><div className="terms">{[12,24,36,48,60].map(n=><button key={n} className={n===months?"selected":""} aria-pressed={months===n} onClick={()=>setMonths(n)}>{n} mo</button>)}</div>
 <div className="estimate-result"><div><span>Estimated monthly EMI</span><strong>{currency(emi)}</strong></div><small>10.99% p.a.<br/>Demo rate</small></div></section></div>
 <section className="workspace"><div className="section-heading"><h2>Explore the workspace</h2><span>FinMate 2.0</span></div><div className="tool-grid">{routes.map(({url,title,text,icon:Icon})=><Link key={url} href={url} className="tool"><div className="tool-top"><Icon size={24}/><ArrowUpRight size={18}/></div><h3>{title}</h3><p>{text}</p></Link>)}</div></section></div>;
}
