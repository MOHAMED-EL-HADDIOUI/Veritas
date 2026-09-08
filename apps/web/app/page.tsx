"use client";import {useState} from "react";import {useQuery} from "@tanstack/react-query";
export default function Research(){
const [q,setQ]=useState("What was the revenue of Company X in 2025?");
const [res,setRes]=useState<any>(null);
async function ask(){const r=await fetch("http://localhost:8000/v1/research",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({question:q,mode:"BALANCED"})});setRes(await r.json());}
return(<main className="p-6 max-w-5xl mx-auto">
<h1 className="text-2xl font-bold">Veritas Research Workspace</h1>
<nav className="flex gap-3 mt-2 text-sm flex-wrap">{["dashboard","claims","evidence","sources","graph","timeline","contradictions","review","evaluation","datasets","projects","connectors","models","usage","audit","health"].map(p=>(<a key={p} href={"/"+p} className="underline opacity-80">{p}</a>))}</nav>
<div className="flex gap-2 mt-4"><input value={q} onChange={e=>setQ(e.target.value)} className="flex-1 p-2 text-black rounded"/><button onClick={ask} className="bg-emerald-600 px-4 rounded">Ask</button></div>
{res&&(<section className="mt-6 space-y-4">
<div className="border p-4 rounded">ANSWER: {res.answer} <br/>Confidence {res.overall_confidence} | Coverage {res.evidence_coverage} | Decision {res.decision}</div>
<div className="border p-4 rounded">CLAIMS: {res.claims.map((c:any)=>(<div key={c.claim_id}>[{c.status} {c.confidence}] {c.text}</div>))}</div>
<div className="border p-4 rounded">EVIDENCE: {res.claims.flatMap((c:any)=>c.evidence).map((e:any,i:number)=>(<div key={i}>[{e.source_id}] {e.quote}</div>))}</div>
<div className="border p-4 rounded">CONTRADICTIONS: {JSON.stringify(res.contradictions)}</div>
</section>)}</main>);}
