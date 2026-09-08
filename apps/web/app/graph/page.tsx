"use client";import {useEffect,useMemo,useState} from "react";
type N={id:string;kind?:string;[k:string]:any};type E={from:string;to:string;rel?:string};
const KIND_COLOR:Record<string,string>={"Source":"#38bdf8","Document":"#a78bfa","Claim":"#facc15","Evidence":"#34d399"};
const BAD=new Set(["CONTRADICTS","REFUTES"]);
export default function Graph(){
const [nodes,setNodes]=useState<N[]>([]);const [edges,setEdges]=useState<E[]>([]);
const [q,setQ]=useState("");const [rel,setRel]=useState("ALL");const [vb,setVb]=useState({x:0,y:0,w:1200,h:700});
const [sel,setSel]=useState<N|null>(null);const [drag,setDrag]=useState<{x:number;y:number}|null>(null);
useEffect(()=>{fetch("http://localhost:8000/v1/graph").then(r=>r.json()).then(d=>{setNodes(d.nodes||[]);setEdges(d.edges||[]);}).catch(()=>{});},[]);
const kinds=useMemo(()=>Array.from(new Set(nodes.map(n=>n.kind||"?"))),[nodes]);
const pos=useMemo(()=>{const m=new Map<string,{x:number;y:number}>();const byKind=new Map<string,N[]>();
nodes.forEach(n=>{const k=n.kind||"?";if(!byKind.has(k))byKind.set(k,[]);byKind.get(k)!.push(n);});
Array.from(byKind.entries()).forEach(([k,list],ki)=>{list.forEach((n,i)=>m.set(n.id,{x:60+ki*260,y:60+i*64}));});return m;},[nodes]);
const shown=useMemo(()=>edges.filter(e=>{
if(rel!=="ALL"&&e.rel!==rel)return false;
if(q&&!(e.from.includes(q)||e.to.includes(q)||(e.rel||"").includes(q)))return false;
return pos.has(e.from)&&pos.has(e.to);}),[edges,rel,q,pos]);
const shownNodes=useMemo(()=>{const s=new Set<string>();shown.forEach(e=>{s.add(e.from);s.add(e.to);});
return nodes.filter(n=>s.has(n.id)&&(!q||n.id.includes(q)));},[nodes,shown,q]);
function zoom(f:number){setVb(v=>({x:v.x+v.w*(1-f)/2,y:v.y+v.h*(1-f)/2,w:v.w*f,h:v.h*f}));}
return(<main className="p-6"><h1 className="text-xl font-bold">Evidence Graph</h1>
<div className="flex gap-2 my-3 flex-wrap">
<input value={q} onChange={e=>setQ(e.target.value)} placeholder="search id" className="p-1 text-black rounded"/>
<select value={rel} onChange={e=>setRel(e.target.value)} className="text-black p-1 rounded">
<option value="ALL">all relations</option>{Array.from(new Set(edges.map(e=>e.rel||"?"))).map(r=>(<option key={r} value={r}>{r}</option>))}
</select>
<button onClick={()=>zoom(0.8)} className="bg-slate-700 px-2 rounded">+</button>
<button onClick={()=>zoom(1.25)} className="bg-slate-700 px-2 rounded">-</button>
<button onClick={()=>setVb({x:0,y:0,w:1200,h:700})} className="bg-slate-700 px-2 rounded">reset</button>
<span className="text-sm opacity-70">{shownNodes.length} nodes / {shown.length} edges</span></div>
<div className="flex gap-4"><svg viewBox={`${vb.x} ${vb.y} ${vb.w} ${vb.h}`} className="border rounded bg-slate-900" width="100%" height="520"
onMouseDown={e=>setDrag({x:e.clientX,y:e.clientY})} onMouseUp={()=>setDrag(null)} onMouseLeave={()=>setDrag(null)}
onMouseMove={e=>{if(!drag)return;const dx=(e.clientX-drag.x)*vb.w/800;const dy=(e.clientY-drag.y)*vb.h/520;setVb(v=>({x:v.x-dx,y:v.y-dy,w:v.w,h:v.h}));setDrag({x:e.clientX,y:e.clientY});}}>
{shown.map((e,i)=>{const a=pos.get(e.from)!;const b=pos.get(e.to)!;const bad=BAD.has(e.rel||"");
return(<g key={i}><line x1={a.x} y1={a.y} x2={b.x} y2={b.y} stroke={bad?"#f87171":"#64748b"} strokeWidth={bad?2.5:1.2}/><text x={(a.x+b.x)/2} y={(a.y+b.y)/2-4} fill={bad?"#f87171":"#94a3b8"} fontSize="10">{e.rel}</text></g>);})}
{shownNodes.map(n=>{const p=pos.get(n.id)!;const conf=n.confidence;
const fill=typeof conf==="number"?(conf>=0.75?"#34d399":conf>=0.5?"#facc15":"#f87171"):(KIND_COLOR[n.kind||""]||"#94a3b8");
return(<g key={n.id} onClick={()=>setSel(n)} style={{cursor:"pointer"}}><circle cx={p.x} cy={p.y} r="16" fill={fill} opacity="0.9"/><text x={p.x} y={p.y+32} fill="#e2e8f0" fontSize="10" textAnchor="middle">{(n.kind||"?")+" "+n.id.slice(-6)}</text></g>);})}
</svg>
{sel&&(<aside className="border rounded p-3 w-72 text-sm"><h2 className="font-bold">Node</h2><pre className="whitespace-pre-wrap">{JSON.stringify(sel,null,1)}</pre><button onClick={()=>setSel(null)} className="mt-2 bg-slate-700 px-2 rounded">close</button></aside>)}
</div>
<p className="text-sm opacity-70 mt-2">Kinds: {kinds.join(", ")}. Green/yellow/red = confidence. Red edges = contradictions. Drag to pan.</p></main>);}
