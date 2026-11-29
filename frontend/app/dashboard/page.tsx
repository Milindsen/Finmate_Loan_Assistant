"use client";

import { useEffect, useRef, useState } from "react";
import "./analytics.css";

type Stage = { stage: string; count: number; conversion: number | null; dropoff: number; dropoff_rate: number | null; median_minutes: number | null };
type Report = {
  applications: number; completed: number; abandoned: number; completion_rate: number | null;
  abandonment_rate: number | null; median_processing_minutes: number | null;
  chat_messages: number; avg_latency_ms: number | null; seeded_applications: number; interactive_applications: number;
  seeded_chats: number; interactive_gemini_messages: number; interactive_local_messages: number;
  funnel: Stage[]; daily: { date: string; count: number }[]; insights: string[];
};
const names: Record<string, string> = { started: "Application started", terms: "Terms selected", verification: "Profile verified", decision: "Decision issued" };
const fmt = (v: number | null, unit = "") => v === null ? "—" : v.toLocaleString("en-IN", { maximumFractionDigits: 1 }) + unit;
const api = (p: string) => "/api/" + p;
function Tile({ title, value, note }: { title: string; value: string; note: string }) {
  return <div className="fm-stat"><span>{title}</span><strong>{value}</strong><small>{note}</small></div>;
}

export default function Analytics() {
  const [days, setDays] = useState(30);
  const [attempt, setAttempt] = useState(0);
  const [report, setReport] = useState<Report | null>(null);
  const [error, setError] = useState("");
  const [brief, setBrief] = useState<{mode: string; insights: string[]} | null>(null);
  const [busy, setBusy] = useState(false);
  const [briefError, setBriefError] = useState("");
  const insightRequest = useRef<AbortController | null>(null);
  useEffect(() => {
    const controller = new AbortController();
    fetch(api("analytics?days=" + days), { signal: controller.signal, cache: "no-store" })
      .then(async r => { if (!r.ok) throw Error(); return r.json(); })
      .then(data => { if (!controller.signal.aborted) setReport(data); })
      .catch(() => { if (!controller.signal.aborted) setError("Analytics could not reach the backend."); });
    return () => { controller.abort(); insightRequest.current?.abort(); };
  }, [days, attempt]);
  function reset() {
    insightRequest.current?.abort();
    setReport(null); setError(""); setBrief(null); setBriefError(""); setBusy(false);
  }
  async function generate() {
    const controller = new AbortController();
    insightRequest.current = controller;
    setBusy(true); setBriefError("");
    try {
      const r = await fetch(api("insights"), { method: "POST", headers: {"Content-Type": "application/json"},
        body: JSON.stringify({days}), signal: controller.signal });
      if (!r.ok) throw Error();
      const result = await r.json();
      if (!controller.signal.aborted) setBrief(result);
    } catch { if (!controller.signal.aborted) setBriefError("The briefing could not be loaded. Try again."); }
    finally { if (!controller.signal.aborted) setBusy(false); }
  }
  return <div className="fm-ops">
    <header className="fm-head"><div><p className="fm-kicker">Operations / Analytics</p><h1>Application analytics</h1><p>Track the journey from first enquiry to a lending decision.</p></div>
      <div className="fm-window"><label htmlFor="window">Reporting window</label><select id="window" value={days} onChange={e => { reset(); setDays(Number(e.target.value)); }}>
        {[7,30,90].map(n => <option key={n} value={n}>Last {n} days</option>)}</select></div></header>
    {error ? <div role="alert" className="fm-panel">{error} <button onClick={() => { reset(); setAttempt(a => a + 1); }}>Retry</button></div> :
    !report ? <p role="status" className="fm-panel">Loading application metrics…</p> : <>
    <p className="fm-provenance"><i aria-hidden="true"/>Synthetic demo data · {fmt(report.seeded_applications)} seeded applications · {fmt(report.interactive_applications)} interactive applications</p>
    <section className="fm-tiles" aria-label="Portfolio metrics">
      <Tile title="Applications" value={fmt(report.applications)} note="Started in this window" />
      <Tile title="Completion rate" value={fmt(report.completion_rate,"%")} note={fmt(report.completed) + " decisions issued"} />
      <Tile title="Abandonment rate" value={fmt(report.abandonment_rate,"%")} note={fmt(report.abandoned) + " inactive for 24+ hours"} />
      <Tile title="Time to decision" value={fmt(report.median_processing_minutes," min")} note="Median for completed journeys" />
    </section>
    <div className="fm-grid"><section className="fm-panel"><h2>Application funnel</h2><p>Applications reaching each stage in order</p>
      <div className="fm-funnel">{report.funnel.map((s,i) => <div key={s.stage}><div className="fm-row"><span>{names[s.stage]}</span><b>{fmt(s.count)}</b></div>
        <div className="fm-track"><div style={{width: (report.applications ? 100*s.count/report.applications : 0) + "%", opacity: 1 - i*.14}}/></div>
        <small>{i ? fmt(s.conversion,"%") + " of prior stage · " + fmt(s.dropoff) + " lost" : "Entry cohort"}</small></div>)}</div></section>
      <section className="fm-panel"><h2>Stage processing time</h2><p>Median elapsed time between consecutive stages</p>
        <dl className="fm-times">{report.funnel.slice(1).map(s => <div key={s.stage}><dt>{names[s.stage]}</dt><dd>{fmt(s.median_minutes," min")}</dd></div>)}</dl>
        <h3>Assistant activity</h3><div className="fm-chatstats"><div><strong>{fmt(report.chat_messages)}</strong><small>Responses</small></div><div><strong>{fmt(report.avg_latency_ms," ms")}</strong><small>Mean server latency</small></div></div>
        <p className="fm-detail">{fmt(report.seeded_chats)} seeded · {fmt(report.interactive_gemini_messages)} live Gemini · {fmt(report.interactive_local_messages)} local guide</p></section></div>
    <section className="fm-panel"><h2>Applications over time</h2><p>Daily starts · UTC</p>
      <div className="fm-chart" role="img" aria-label={"Daily starts from "+report.daily[0]?.date+" to "+report.daily.at(-1)?.date}>
        {report.daily.map(d => <div key={d.date} title={d.date + ": " + d.count + " starts"} style={{height: Math.max(1,100*d.count/Math.max(1,...report.daily.map(t=>t.count)))+"%"}}/>)}</div>
      <div className="fm-row"><small>{report.daily[0]?.date}</small><small>{report.daily.at(-1)?.date}</small></div>
      <details><summary>View daily counts</summary><div className="fm-table"><table><thead><tr><th>Date (UTC)</th><th>Starts</th></tr></thead>
        <tbody>{report.daily.map(d => <tr key={d.date}><td>{d.date}</td><td>{d.count}</td></tr>)}</tbody></table></div></details></section>
    <section className="fm-panel fm-findings"><div className="fm-row"><div><h2>Operations briefing</h2><p>{brief ? (brief.mode==="gemini" ? "Gemini · grounded in this reporting window" : "Local guide · calculated observations") : "Calculated observations for the selected window"}</p></div>
      <button onClick={generate} disabled={busy}>{busy ? "Generating…" : "Generate insights"}</button></div>
      {briefError && <p role="alert">{briefError}</p>}<ul>{(brief?.insights ?? report.insights).map(t=><li key={t}>{t}</li>)}</ul></section>
    </>}</div>;
}

