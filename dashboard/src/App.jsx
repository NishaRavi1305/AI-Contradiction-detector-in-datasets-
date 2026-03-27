import { useState, useMemo } from "react";
import {
  ScatterChart, Scatter, XAxis, YAxis, Tooltip, ResponsiveContainer,
  BarChart, Bar, Cell, ReferenceLine,
} from "recharts";

const RAW_SCORES = [
  {node:58,label:0,cluster:1,contra:1.0,entropy:0.9544,anomaly:0.8594,composite:0.9582,ssc:58.34,hsc:89.02,deg:58.34,etest:71.26,mba:71.54,tier:"HIGH"},
  {node:192,label:1,cluster:1,contra:1.0,entropy:0.9544,anomaly:0.743,composite:0.9349,ssc:63.17,hsc:75.12,deg:68.42,etest:90.56,mba:62.77,tier:"HIGH"},
  {node:162,label:0,cluster:0,contra:1.0,entropy:0.9991,anomaly:0.6511,composite:0.9299,ssc:88.28,hsc:43.96,deg:82.39,etest:55.83,mba:64.87,tier:"HIGH"},
  {node:109,label:1,cluster:3,contra:1.0,entropy:0.9968,anomaly:0.6062,composite:0.9203,ssc:49.73,hsc:86.03,deg:58.92,etest:95.21,mba:62.24,tier:"HIGH"},
  {node:101,label:1,cluster:2,contra:1.0,entropy:0.9481,anomaly:0.6784,composite:0.9201,ssc:79.99,hsc:66.73,deg:57.53,etest:95.37,mba:62.92,tier:"HIGH"},
  {node:70,label:0,cluster:2,contra:1.0,entropy:0.9481,anomaly:0.5798,composite:0.9004,ssc:54.24,hsc:60.81,deg:78.27,etest:56.19,mba:62.04,tier:"HIGH"},
  {node:169,label:1,cluster:2,contra:1.0,entropy:0.9481,anomaly:0.5626,composite:0.8969,ssc:66.59,hsc:48.39,deg:50.03,etest:63.84,mba:69.32,tier:"HIGH"},
  {node:156,label:0,cluster:3,contra:1.0,entropy:0.9968,anomaly:0.473,composite:0.8936,ssc:68.3,hsc:80.62,deg:55.41,etest:57.91,mba:62.37,tier:"HIGH"},
  {node:127,label:0,cluster:3,contra:1.0,entropy:0.9968,anomaly:0.4579,composite:0.8906,ssc:55.11,hsc:66.79,deg:56.71,etest:75.32,mba:64.32,tier:"HIGH"},
  {node:51,label:0,cluster:2,contra:1.0,entropy:0.9481,anomaly:0.5165,composite:0.8877,ssc:73.31,hsc:67.71,deg:78.9,etest:41.84,mba:64.78,tier:"HIGH"},
  {node:61,label:1,cluster:2,contra:1.0,entropy:0.9481,anomaly:0.5068,composite:0.8858,ssc:63.65,hsc:57.61,deg:69.3,etest:60.16,mba:55.93,tier:"HIGH"},
  {node:41,label:1,cluster:3,contra:1.0,entropy:0.9968,anomaly:0.4199,composite:0.883,ssc:72.43,hsc:70.78,deg:62.34,etest:82.28,mba:62.72,tier:"HIGH"},
  {node:185,label:1,cluster:0,contra:1.0,entropy:0.9991,anomaly:0.413,composite:0.8823,ssc:82.36,hsc:64.02,deg:54.46,etest:77.15,mba:55.99,tier:"HIGH"},
  {node:96,label:1,cluster:1,contra:1.0,entropy:0.9544,anomaly:0.4602,composite:0.8784,ssc:53.77,hsc:70.83,deg:79.1,etest:87.44,mba:58.61,tier:"HIGH"},
  {node:2,label:0,cluster:1,contra:1.0,entropy:0.9544,anomaly:0.4545,composite:0.8772,ssc:74.5,hsc:80.71,deg:64.82,etest:49.5,mba:61.59,tier:"HIGH"},
  {node:35,label:1,cluster:0,contra:1.0,entropy:0.9991,anomaly:0.3608,composite:0.8719,ssc:78.29,hsc:61.95,deg:61.87,etest:82.62,mba:69.35,tier:"HIGH"},
  {node:13,label:1,cluster:0,contra:1.0,entropy:0.9991,anomaly:0.3106,composite:0.8619,ssc:78.27,hsc:56.61,deg:77.89,etest:87.76,mba:62.44,tier:"HIGH"},
  {node:200,label:1,cluster:0,contra:1.0,entropy:0.9991,anomaly:0.2811,composite:0.8559,ssc:70.38,hsc:68.18,deg:80.5,etest:76.75,mba:60.92,tier:"HIGH"},
  {node:0,label:1,cluster:0,contra:1.0,entropy:0.9991,anomaly:0.1952,composite:0.8388,ssc:70.05,hsc:77.03,deg:56.64,etest:70.15,mba:55.13,tier:"HIGH"},
  {node:213,label:0,cluster:4,contra:1.0,entropy:0.6194,anomaly:0.6857,composite:0.823,ssc:62.16,hsc:50.8,deg:67.55,etest:46.82,mba:50.85,tier:"HIGH"},
  {node:45,label:1,cluster:4,contra:1.0,entropy:0.6194,anomaly:0.4338,composite:0.7726,ssc:69.19,hsc:63.38,deg:62.95,etest:76.08,mba:76.42,tier:"HIGH"},
  {node:209,label:1,cluster:4,contra:1.0,entropy:0.6194,anomaly:0.0825,composite:0.7023,ssc:63.66,hsc:56.23,deg:70.72,etest:75.62,mba:61.46,tier:"HIGH"},
  {node:94,label:0,cluster:3,contra:0.0,entropy:0.9968,anomaly:1.0,composite:0.499,ssc:50.13,hsc:85.06,deg:78.63,etest:42.79,mba:57.02,tier:"MEDIUM"},
  {node:59,label:1,cluster:3,contra:0.0,entropy:0.9968,anomaly:0.9485,composite:0.4887,ssc:76.68,hsc:83.31,deg:71.99,etest:85.64,mba:48.83,tier:"MEDIUM"},
  {node:201,label:1,cluster:2,contra:0.0,entropy:0.9481,anomaly:0.9765,composite:0.4797,ssc:81.07,hsc:77.98,deg:88.94,etest:98.0,mba:72.18,tier:"MEDIUM"},
  {node:193,label:0,cluster:0,contra:0.0,entropy:0.9991,anomaly:0.8768,composite:0.4751,ssc:81.61,hsc:44.08,deg:60.42,etest:95.89,mba:79.12,tier:"MEDIUM"},
  {node:97,label:1,cluster:1,contra:0.0,entropy:0.9544,anomaly:0.6958,composite:0.4255,ssc:57.03,hsc:85.18,deg:67.18,etest:58.73,mba:77.7,tier:"MEDIUM"},
  {node:166,label:1,cluster:0,contra:0.0,entropy:0.9991,anomaly:0.6187,composite:0.4235,ssc:76.32,hsc:80.41,deg:61.31,etest:64.49,mba:46.74,tier:"MEDIUM"},
  {node:133,label:0,cluster:0,contra:0.0,entropy:0.9991,anomaly:0.496,composite:0.3989,ssc:64.78,hsc:48.6,deg:59.11,etest:72.79,mba:71.2,tier:"LOW"},
  {node:84,label:0,cluster:4,contra:0.0,entropy:0.6194,anomaly:0.446,composite:0.275,ssc:55.04,hsc:69.61,deg:73.12,etest:57.45,mba:64.03,tier:"LOW"},
  {node:60,label:0,cluster:4,contra:0.0,entropy:0.6194,anomaly:0.1658,composite:0.219,ssc:50.17,hsc:70.24,deg:75.77,etest:59.31,mba:59.77,tier:"LOW"},
];

const CONTRADICTIONS = [
  {i:73,j:203,sim:0.9761,li:1,lj:0,ssci:71.97,hsci:62.79,degi:52.48,etesti:67.44,mbai:73.53,sscj:73.44,hscj:65.24,degj:48.57,etestj:62.81,mbaj:69.93},
  {i:67,j:156,sim:0.9523,li:1,lj:0,ssci:62.38,hsci:76.2,degi:62.98,etesti:58.54,mbai:64.9,sscj:68.3,hscj:80.62,degj:55.41,etestj:57.91,mbaj:62.37},
  {i:10,j:181,sim:0.9373,li:1,lj:0,ssci:75.79,hsci:68.51,degi:64.3,etesti:76.15,mbai:63.95,sscj:69.19,hscj:74.36,degj:68.12,etestj:72.4,mbaj:68.82},
  {i:42,j:207,sim:0.924,li:1,lj:0,ssci:60.34,hsci:61.86,degi:63.44,etesti:91.48,mbai:60.97,sscj:54.81,hscj:59.46,degj:55.98,etestj:83.81,mbaj:65.19},
  {i:0,j:140,sim:0.9216,li:1,lj:0,ssci:70.05,hsci:77.03,degi:56.64,etesti:70.15,mbai:55.13,sscj:71.14,hscj:68.56,degj:52.97,etestj:75.23,mbaj:61.59},
  {i:6,j:50,sim:0.921,li:1,lj:0,ssci:68.28,hsci:68.67,degi:61.19,etesti:69.74,mbai:52.6,sscj:69.89,hscj:77.14,degj:68.01,etestj:61.83,mbaj:56.74},
  {i:56,j:116,sim:0.9167,li:0,lj:1,ssci:64.25,hsci:69.48,degi:58.98,etesti:68.81,mbai:72.05,sscj:69.33,hscj:73.01,degj:67.83,etestj:80.26,mbaj:69.73},
  {i:105,j:121,sim:0.9163,li:1,lj:0,ssci:64.95,hsci:74.61,degi:71.74,etesti:72.15,mbai:52.45,sscj:68.79,hscj:58.62,degj:71.01,etestj:73.09,mbaj:51.28},
  {i:18,j:147,sim:0.914,li:1,lj:0,ssci:75.78,hsci:79.26,degi:76.03,etesti:67.55,mbai:61.28,sscj:65.59,hscj:77.0,degj:77.23,etestj:78.65,mbaj:59.38},
  {i:122,j:177,sim:0.9122,li:1,lj:0,ssci:69.2,hsci:69.43,degi:68.67,etesti:64.77,mbai:63.61,sscj:68.6,hscj:60.81,degj:70.03,etestj:56.89,mbaj:58.1},
];

const CLUSTERS = [
  {id:0,n:58,placed:28,notPlaced:30,rate:0.4828,entropy:0.9991,mixed:true},
  {id:3,n:45,placed:21,notPlaced:24,rate:0.4667,entropy:0.9968,mixed:true},
  {id:1,n:56,placed:21,notPlaced:35,rate:0.375,entropy:0.9544,mixed:true},
  {id:2,n:30,placed:19,notPlaced:11,rate:0.6333,entropy:0.9481,mixed:true},
  {id:4,n:26,placed:4,notPlaced:22,rate:0.1538,entropy:0.6194,mixed:false},
];

const C = {
  bg:"#0c0608",surface:"#120a0c",card:"#170c0f",cardHov:"#1d1013",
  border:"#2e1419",borderHi:"#4d2028",
  red:"#c41c2a",redHi:"#e02535",redGl:"#c41c2a18",redDim:"#c41c2a50",
  gold:"#d4921a",goldDim:"#d4921a35",
  ember:"#e05c30",teal:"#3dbdb5",
  placed:"#22a855",notPlaced:"#c41c2a",
  muted:"#5e2f38",text:"#f2dde0",textDim:"#8a5560",textFaint:"#3d1c22",
  mono:"'Courier New',monospace",
};

const TABS = ["Overview","Risk Table","Contradictions","Clusters","Scatter"];

function Badge({tier}) {
  const map={HIGH:[C.redHi,"#25060a"],MEDIUM:[C.gold,"#1e1100"],LOW:[C.teal,"#001918"]};
  const [fg,bg]=map[tier]||[C.textDim,C.card];
  return <span style={{fontSize:10,fontWeight:700,fontFamily:C.mono,letterSpacing:"0.1em",padding:"2px 9px",borderRadius:3,background:bg,color:fg,border:`1px solid ${fg}50`}}>{tier}</span>;
}

function Pill({label}) {
  const p=label===1;
  return <span style={{fontSize:11,fontWeight:600,padding:"2px 11px",borderRadius:20,background:p?"#0d2418":"#200008",color:p?C.placed:C.redHi,border:`1px solid ${p?C.placed:C.redHi}40`}}>{p?"Placed":"Not Placed"}</span>;
}

function MiniBar({value,max=1,color,h=5}) {
  return <div style={{flex:1,height:h,background:C.border,borderRadius:3,overflow:"hidden"}}><div style={{width:`${Math.min((value/max)*100,100)}%`,height:"100%",background:color,borderRadius:3}}/></div>;
}

function SHead({icon,children}) {
  return <div style={{display:"flex",alignItems:"center",gap:8,marginBottom:14}}>
    <div style={{width:2,height:16,background:C.red,borderRadius:2}}/>
    <span style={{fontSize:10,fontFamily:C.mono,letterSpacing:"0.1em",color:C.textDim}}>{icon} {children}</span>
  </div>;
}

function KPI({label,value,sub,color,glow}) {
  return <div style={{background:C.card,border:`1px solid ${C.border}`,borderRadius:10,padding:"18px 20px",position:"relative",overflow:"hidden"}}>
    {glow&&<div style={{position:"absolute",top:0,left:0,right:0,height:2,background:`linear-gradient(90deg,transparent,${color||C.red},transparent)`}}/>}
    <div style={{fontSize:10,fontFamily:C.mono,letterSpacing:"0.1em",color:C.textDim,marginBottom:6}}>{label}</div>
    <div style={{fontSize:28,fontWeight:700,color:color||C.text,lineHeight:1,fontFamily:C.mono}}>{value}</div>
    {sub&&<div style={{fontSize:11,color:C.textDim,marginTop:5}}>{sub}</div>}
  </div>;
}

export default function App() {
  const [tab,setTab]=useState("Overview");
  const [filter,setFilter]=useState("ALL");
  const [sort,setSort]=useState("composite");
  const [search,setSearch]=useState("");
  const [sel,setSel]=useState(null);

  const tc=useMemo(()=>({
    HIGH:RAW_SCORES.filter(d=>d.tier==="HIGH").length,
    MEDIUM:RAW_SCORES.filter(d=>d.tier==="MEDIUM").length,
    LOW:RAW_SCORES.filter(d=>d.tier==="LOW").length,
  }),[]);

  const rows=useMemo(()=>{
    let d=[...RAW_SCORES];
    if(filter!=="ALL")d=d.filter(r=>r.tier===filter);
    if(search)d=d.filter(r=>String(r.node).includes(search));
    return d.sort((a,b)=>b[sort]-a[sort]);
  },[filter,sort,search]);

  const selNode=useMemo(()=>RAW_SCORES.find(d=>d.node===sel),[sel]);
  const clBars=CLUSTERS.map(c=>({name:`C${c.id}`,entropy:+(c.entropy*100).toFixed(1),placed:c.placed,notPlaced:c.notPlaced,mixed:c.mixed}));
  const scatter=RAW_SCORES.map(d=>({x:+d.anomaly.toFixed(3),y:+d.contra.toFixed(3),node:d.node,label:d.label,tier:d.tier,composite:d.composite}));

  const TTip=({payload})=>{
    if(!payload?.length)return null;
    const d=payload[0].payload;
    return <div style={{background:C.surface,border:`1px solid ${C.borderHi}`,borderRadius:8,padding:"10px 14px",fontSize:12}}>
      <div style={{color:C.redHi,fontFamily:C.mono,marginBottom:6}}>Node #{d.node}</div>
      <div style={{color:C.textDim}}>Anomaly: <span style={{color:C.text}}>{d.x.toFixed(3)}</span></div>
      <div style={{color:C.textDim}}>Contradiction: <span style={{color:C.text}}>{d.y.toFixed(3)}</span></div>
      <div style={{color:C.textDim}}>Composite: <span style={{color:C.redHi,fontWeight:700}}>{d.composite.toFixed(3)}</span></div>
      <div style={{marginTop:6}}><Pill label={d.label}/></div>
    </div>;
  };

  const TT={background:C.surface,border:`1px solid ${C.border}`,borderRadius:8,fontSize:12,color:C.text};

  return (
    <div style={{fontFamily:"'Outfit',sans-serif",background:C.bg,minHeight:"100vh",color:C.text}}>
      <style>{`
        @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap');
        *{box-sizing:border-box;margin:0;padding:0;}
        ::-webkit-scrollbar{width:4px;height:4px;}
        ::-webkit-scrollbar-track{background:${C.surface};}
        ::-webkit-scrollbar-thumb{background:${C.borderHi};border-radius:2px;}
        @keyframes fadeUp{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:translateY(0)}}
        @keyframes pulse{0%,100%{opacity:.6}50%{opacity:1}}
        .tab{background:none;border:none;border-bottom:2px solid transparent;cursor:pointer;font-family:'Outfit',sans-serif;font-size:13px;padding:11px 20px;color:${C.textDim};transition:all .15s;}
        .tab:hover{color:${C.text};}
        .tab.on{color:${C.redHi};border-bottom-color:${C.red};}
        .filt{background:none;border:1px solid ${C.border};cursor:pointer;border-radius:20px;padding:5px 13px;font-size:11px;font-family:'Outfit',sans-serif;color:${C.textDim};transition:all .15s;}
        .filt:hover{border-color:${C.borderHi};color:${C.text};}
        .filt.on{background:${C.redGl};border-color:${C.red};color:${C.redHi};}
        .tr{transition:background .1s;cursor:pointer;}
        .tr:hover{background:${C.cardHov}!important;}
      `}</style>

      {/* HEADER */}
      <div style={{background:C.surface,borderBottom:`1px solid ${C.border}`,position:"relative",overflow:"hidden"}}>
        <div style={{position:"absolute",inset:0,backgroundImage:`repeating-linear-gradient(0deg,transparent,transparent 3px,${C.border}25 3px,${C.border}25 4px)`,pointerEvents:"none"}}/>
        <div style={{padding:"20px 30px",display:"flex",alignItems:"center",justifyContent:"space-between",position:"relative"}}>
          <div>
            <div style={{display:"flex",alignItems:"center",gap:10,marginBottom:4}}>
              <div style={{width:7,height:7,borderRadius:"50%",background:C.red,boxShadow:`0 0 10px ${C.red}`,animation:"pulse 2s infinite"}}/>
              <span style={{fontSize:10,fontFamily:C.mono,letterSpacing:"0.15em",color:C.red}}>DATA MINING · CONTRADICTION ANALYSIS</span>
            </div>
            <h1 style={{fontSize:21,fontWeight:700,letterSpacing:"-0.02em",color:C.text}}>
              Contradiction <span style={{color:C.redHi}}>Detector</span>
            </h1>
            <div style={{fontSize:12,color:C.textDim,marginTop:2}}>Campus Placement Decisions · Similarity Graphs + Anomaly Analysis</div>
          </div>
          <div style={{textAlign:"right",fontSize:11,color:C.textDim,fontFamily:C.mono,lineHeight:2}}>
            <span style={{color:C.text}}>215</span> students &nbsp;·&nbsp; τ=<span style={{color:C.gold}}>0.80</span><br/>
            metric: <span style={{color:C.text}}>combined</span> &nbsp;·&nbsp; k=<span style={{color:C.text}}>5</span> clusters
          </div>
        </div>
        <div style={{display:"flex",paddingLeft:24,gap:0}}>
          {TABS.map(t=><button key={t} className={`tab${tab===t?" on":""}`} onClick={()=>setTab(t)}>{t}</button>)}
        </div>
      </div>

      <div style={{padding:"24px 30px",animation:"fadeUp .2s ease"}} key={tab}>

        {/* ═══ OVERVIEW ═══ */}
        {tab==="Overview"&&<>
          <div style={{display:"grid",gridTemplateColumns:"repeat(4,1fr)",gap:12,marginBottom:20}}>
            <KPI label="STUDENTS ANALYSED" value="215" sub="93 placed · 122 not placed" color={C.text} glow/>
            <KPI label="CONTRADICTION EDGES" value="94" sub="of 216 total graph edges" color={C.redHi} glow/>
            <KPI label="CONTRADICTION RATE" value="43.5%" sub="label mismatch at sim ≥ 0.80" color={C.gold} glow/>
            <KPI label="HIGH RISK NODES" value={tc.HIGH} sub="composite score ≥ 0.65" color={C.red} glow/>
          </div>

          <div style={{display:"grid",gridTemplateColumns:"280px 1fr",gap:16,marginBottom:20}}>
            {/* Donut */}
            <div style={{background:C.card,border:`1px solid ${C.border}`,borderRadius:10,padding:20}}>
              <SHead icon="◉">RISK TIERS</SHead>
              <div style={{display:"flex",flexDirection:"column",alignItems:"center",gap:14}}>
                <svg viewBox="0 0 130 130" width="130" height="130">
                  {(()=>{
                    const total=215,r=48,cx=65,cy=65,circ=2*Math.PI*r;
                    const segs=[{v:tc.HIGH,c:C.redHi},{v:tc.MEDIUM,c:C.gold},{v:tc.LOW,c:C.teal}];
                    let off=0;
                    return segs.map((s,i)=>{
                      const d=(s.v/total)*circ;
                      const el=<circle key={i} cx={cx} cy={cy} r={r} fill="none" stroke={s.c} strokeWidth="17"
                        strokeDasharray={`${d} ${circ-d}`} strokeDashoffset={-off} transform="rotate(-90 65 65)"
                        style={{filter:`drop-shadow(0 0 6px ${s.c}80)`}}/>;
                      off+=d; return el;
                    });
                  })()}
                  <circle cx="65" cy="65" r="33" fill={C.card}/>
                  <text x="65" y="62" textAnchor="middle" fill={C.text} fontSize="16" fontWeight="700" fontFamily={C.mono}>215</text>
                  <text x="65" y="74" textAnchor="middle" fill={C.muted} fontSize="8" fontFamily={C.mono}>students</text>
                </svg>
                <div style={{width:"100%"}}>
                  {[["HIGH",tc.HIGH,C.redHi],["MEDIUM",tc.MEDIUM,C.gold],["LOW",tc.LOW,C.teal]].map(([t,v,c])=>(
                    <div key={t} style={{marginBottom:10}}>
                      <div style={{display:"flex",justifyContent:"space-between",marginBottom:4}}>
                        <span style={{fontSize:11,fontFamily:C.mono,color:c}}>{t}</span>
                        <span style={{fontSize:12,fontWeight:700,fontFamily:C.mono,color:C.text}}>{v}</span>
                      </div>
                      <MiniBar value={v} max={215} color={c} h={6}/>
                    </div>
                  ))}
                </div>
              </div>
            </div>

            {/* Cluster chart */}
            <div style={{background:C.card,border:`1px solid ${C.border}`,borderRadius:10,padding:20}}>
              <SHead icon="◈">CLUSTER INCONSISTENCY — LABEL ENTROPY</SHead>
              <ResponsiveContainer width="100%" height={195}>
                <BarChart data={clBars} barSize={28} margin={{top:4,right:10,left:-20,bottom:4}}>
                  <XAxis dataKey="name" tick={{fill:C.textDim,fontSize:11,fontFamily:C.mono}} axisLine={false} tickLine={false}/>
                  <YAxis domain={[0,100]} tick={{fill:C.muted,fontSize:10}} axisLine={false} tickLine={false}/>
                  <Tooltip contentStyle={TT} formatter={v=>[`${v}%`,"Entropy"]}/>
                  <ReferenceLine y={75} stroke={C.gold} strokeDasharray="4 3" strokeWidth={1}/>
                  <Bar dataKey="entropy" radius={[4,4,0,0]}>
                    {clBars.map((e,i)=><Cell key={i} fill={e.mixed?C.red:C.teal} fillOpacity={0.85}/>)}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
              <div style={{display:"flex",gap:16,marginTop:8}}>
                {[[C.red,"Mixed"],[C.teal,"Consistent"],[C.gold,"Threshold 0.75"]].map(([c,l])=>(
                  <div key={l} style={{display:"flex",alignItems:"center",gap:5,fontSize:11,color:C.textDim}}>
                    <div style={{width:9,height:9,borderRadius:2,background:c}}/>{l}
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Top pairs table */}
          <div style={{background:C.card,border:`1px solid ${C.border}`,borderRadius:10,overflow:"hidden"}}>
            <div style={{padding:"13px 20px",background:C.surface,borderBottom:`1px solid ${C.border}`}}>
              <SHead icon="⚡">TOP CONTRADICTION PAIRS — HIGH SIMILARITY · OPPOSITE OUTCOMES</SHead>
            </div>
            <table style={{width:"100%",borderCollapse:"collapse",fontSize:12}}>
              <thead>
                <tr style={{background:C.surface}}>
                  {["Pair","Similarity","Outcome i","Outcome j","ΔSSC","ΔHSC","ΔeTest"].map(h=>(
                    <th key={h} style={{padding:"9px 14px",textAlign:"left",color:C.textDim,fontWeight:500,fontFamily:C.mono,fontSize:10,letterSpacing:"0.06em",borderBottom:`1px solid ${C.border}`}}>{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {CONTRADICTIONS.map((r,i)=>(
                  <tr key={i} className="tr" style={{borderBottom:`1px solid ${C.border}20`}}>
                    <td style={{padding:"10px 14px",fontFamily:C.mono}}>
                      <span style={{color:C.redHi}}>#{r.i}</span>
                      <span style={{color:C.muted,margin:"0 6px"}}>↔</span>
                      <span style={{color:C.redHi}}>#{r.j}</span>
                    </td>
                    <td style={{padding:"10px 14px"}}>
                      <div style={{display:"flex",alignItems:"center",gap:8}}>
                        <MiniBar value={r.sim} color={r.sim>.95?C.redHi:C.gold}/>
                        <span style={{fontFamily:C.mono,minWidth:46,color:r.sim>.95?C.redHi:C.gold,fontWeight:700}}>{r.sim.toFixed(4)}</span>
                      </div>
                    </td>
                    <td style={{padding:"10px 14px"}}><Pill label={r.li}/></td>
                    <td style={{padding:"10px 14px"}}><Pill label={r.lj}/></td>
                    {[[r.ssci,r.sscj],[r.hsci,r.hscj],[r.etesti,r.etestj]].map(([a,b],ci)=>(
                      <td key={ci} style={{padding:"10px 14px",fontFamily:C.mono,fontSize:11,color:C.textDim}}>{Math.abs(a-b).toFixed(1)}</td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>}

        {/* ═══ RISK TABLE ═══ */}
        {tab==="Risk Table"&&<>
          <div style={{display:"flex",alignItems:"center",gap:10,marginBottom:18,flexWrap:"wrap"}}>
            <input placeholder="Node ID…" value={search} onChange={e=>setSearch(e.target.value)}
              style={{background:C.card,border:`1px solid ${C.border}`,borderRadius:7,padding:"7px 12px",fontSize:13,color:C.text,outline:"none",width:120,fontFamily:"'Outfit',sans-serif"}}/>
            <div style={{display:"flex",gap:5}}>
              {["ALL","HIGH","MEDIUM","LOW"].map(f=><button key={f} className={`filt${filter===f?" on":""}`} onClick={()=>setFilter(f)}>{f}</button>)}
            </div>
            <div style={{marginLeft:"auto",display:"flex",alignItems:"center",gap:6,fontSize:11,color:C.textDim}}>
              Sort by:
              {["composite","contra","anomaly"].map(s=><button key={s} className={`filt${sort===s?" on":""}`} onClick={()=>setSort(s)}>{s}</button>)}
            </div>
          </div>

          <div style={{display:"grid",gridTemplateColumns:sel?"1fr 290px":"1fr",gap:14}}>
            <div style={{background:C.card,border:`1px solid ${C.border}`,borderRadius:10,overflow:"hidden"}}>
              <table style={{width:"100%",borderCollapse:"collapse",fontSize:12}}>
                <thead>
                  <tr style={{background:C.surface,borderBottom:`1px solid ${C.border}`}}>
                    {["Node","Outcome","Contra","Entropy","Anomaly","Composite","Risk"].map(h=>(
                      <th key={h} style={{padding:"10px 14px",textAlign:"left",color:C.textDim,fontWeight:500,fontFamily:C.mono,fontSize:10,letterSpacing:"0.06em"}}>{h}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {rows.slice(0,28).map(d=>(
                    <tr key={d.node} className="tr" onClick={()=>setSel(sel===d.node?null:d.node)}
                      style={{borderBottom:`1px solid ${C.border}15`,background:sel===d.node?`${C.red}12`:"transparent"}}>
                      <td style={{padding:"10px 14px",fontFamily:C.mono,color:C.redHi}}>#{d.node}</td>
                      <td style={{padding:"10px 14px"}}><Pill label={d.label}/></td>
                      {[[d.contra,d.contra===1?C.redHi:C.gold],[d.entropy,C.gold],[d.anomaly,C.ember]].map(([v,c],i)=>(
                        <td key={i} style={{padding:"10px 14px"}}>
                          <div style={{display:"flex",alignItems:"center",gap:6}}>
                            <MiniBar value={v} color={c} h={4}/>
                            <span style={{fontFamily:C.mono,minWidth:32,fontSize:11,color:C.text}}>{v.toFixed(2)}</span>
                          </div>
                        </td>
                      ))}
                      <td style={{padding:"10px 14px",fontFamily:C.mono,fontWeight:700,color:d.tier==="HIGH"?C.redHi:d.tier==="MEDIUM"?C.gold:C.teal}}>{d.composite.toFixed(4)}</td>
                      <td style={{padding:"10px 14px"}}><Badge tier={d.tier}/></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {selNode&&(
              <div style={{background:C.card,border:`1px solid ${C.borderHi}`,borderRadius:10,padding:20,height:"fit-content",animation:"fadeUp .15s ease"}}>
                <div style={{display:"flex",justifyContent:"space-between",alignItems:"flex-start",marginBottom:14}}>
                  <div>
                    <div style={{fontSize:10,fontFamily:C.mono,letterSpacing:"0.1em",color:C.textDim,marginBottom:4}}>STUDENT PROFILE</div>
                    <div style={{fontSize:24,fontWeight:700,fontFamily:C.mono,color:C.redHi}}>#{selNode.node}</div>
                  </div>
                  <button onClick={()=>setSel(null)} style={{background:"none",border:"none",cursor:"pointer",color:C.muted,fontSize:20,lineHeight:1}}>×</button>
                </div>
                <div style={{display:"flex",gap:8,marginBottom:16}}><Pill label={selNode.label}/><Badge tier={selNode.tier}/></div>
                <div style={{height:1,background:C.border,marginBottom:14}}/>
                <div style={{fontSize:10,fontFamily:C.mono,letterSpacing:"0.1em",color:C.textDim,marginBottom:10}}>ACADEMIC SCORES</div>
                {[["SSC",selNode.ssc],["HSC",selNode.hsc],["Degree",selNode.deg],["eTest",selNode.etest],["MBA",selNode.mba]].map(([l,v])=>(
                  <div key={l} style={{marginBottom:9}}>
                    <div style={{display:"flex",justifyContent:"space-between",marginBottom:4}}>
                      <span style={{fontSize:11,color:C.textDim}}>{l}</span>
                      <span style={{fontSize:11,fontFamily:C.mono,color:C.text}}>{v.toFixed(1)}</span>
                    </div>
                    <MiniBar value={v} max={100} color={C.red} h={5}/>
                  </div>
                ))}
                <div style={{height:1,background:C.border,margin:"14px 0"}}/>
                <div style={{fontSize:10,fontFamily:C.mono,letterSpacing:"0.1em",color:C.textDim,marginBottom:10}}>RISK SCORES</div>
                {[["Contradiction",selNode.contra,C.redHi],["Cluster entropy",selNode.entropy,C.gold],["Anomaly",selNode.anomaly,C.ember],["Composite",selNode.composite,C.text]].map(([l,v,c])=>(
                  <div key={l} style={{display:"flex",alignItems:"center",gap:8,marginBottom:8}}>
                    <span style={{fontSize:10,color:C.textDim,width:86,flexShrink:0,fontFamily:C.mono}}>{l}</span>
                    <MiniBar value={v} color={c} h={5}/>
                    <span style={{fontSize:11,fontFamily:C.mono,color:c,minWidth:36}}>{v.toFixed(3)}</span>
                  </div>
                ))}
                <div style={{height:1,background:C.border,marginTop:14,marginBottom:10}}/>
                <div style={{fontSize:11,color:C.textDim,fontFamily:C.mono}}>cluster <span style={{color:C.text}}>C{selNode.cluster}</span></div>
              </div>
            )}
          </div>
        </>}

        {/* ═══ CONTRADICTIONS ═══ */}
        {tab==="Contradictions"&&<>
          <div style={{display:"grid",gridTemplateColumns:"repeat(3,1fr)",gap:12,marginBottom:20}}>
            <KPI label="PAIRS FLAGGED" value="94" sub="similarity ≥ 0.80, opposite labels" color={C.redHi} glow/>
            <KPI label="HIGHEST SIMILARITY" value="0.9761" sub="Nodes #73 ↔ #203" color={C.gold} glow/>
            <KPI label="AVG SIMILARITY" value="0.852" sub="across all contradiction edges" color={C.ember}/>
          </div>
          <div style={{background:C.card,border:`1px solid ${C.border}`,borderRadius:10,overflow:"hidden"}}>
            <div style={{padding:"13px 20px",background:C.surface,borderBottom:`1px solid ${C.border}`}}>
              <SHead icon="⚡">CONTRADICTION PAIRS — SORTED BY SIMILARITY</SHead>
            </div>
            <div style={{overflowX:"auto"}}>
              <table style={{width:"100%",borderCollapse:"collapse",fontSize:12}}>
                <thead>
                  <tr style={{background:C.surface}}>
                    {["#","Node i","Node j","Similarity","i outcome","j outcome","SSC i→j","HSC i→j","Degree i→j","eTest i→j","MBA i→j"].map(h=>(
                      <th key={h} style={{padding:"9px 14px",textAlign:"left",color:C.textDim,fontWeight:500,fontFamily:C.mono,fontSize:10,whiteSpace:"nowrap",borderBottom:`1px solid ${C.border}`}}>{h}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {CONTRADICTIONS.map((r,idx)=>(
                    <tr key={idx} className="tr" style={{borderBottom:`1px solid ${C.border}15`}}>
                      <td style={{padding:"10px 14px",color:C.muted,fontFamily:C.mono}}>{idx+1}</td>
                      <td style={{padding:"10px 14px",color:C.redHi,fontFamily:C.mono}}>#{r.i}</td>
                      <td style={{padding:"10px 14px",color:C.redHi,fontFamily:C.mono}}>#{r.j}</td>
                      <td style={{padding:"10px 14px"}}><span style={{fontFamily:C.mono,fontWeight:700,fontSize:13,color:r.sim>.95?C.redHi:C.gold}}>{r.sim.toFixed(4)}</span></td>
                      <td style={{padding:"10px 14px"}}><Pill label={r.li}/></td>
                      <td style={{padding:"10px 14px"}}><Pill label={r.lj}/></td>
                      {[[r.ssci,r.sscj],[r.hsci,r.hscj],[r.degi,r.degj],[r.etesti,r.etestj],[r.mbai,r.mbaj]].map(([a,b],ci)=>(
                        <td key={ci} style={{padding:"10px 14px",fontFamily:C.mono,fontSize:11}}>
                          <span style={{color:C.textDim}}>{a.toFixed(1)}</span>
                          <span style={{color:C.muted,margin:"0 4px"}}>→</span>
                          <span style={{color:C.text}}>{b.toFixed(1)}</span>
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </>}

        {/* ═══ CLUSTERS ═══ */}
        {tab==="Clusters"&&<>
          <div style={{display:"grid",gridTemplateColumns:"repeat(5,1fr)",gap:12,marginBottom:20}}>
            {CLUSTERS.map(c=>(
              <div key={c.id} style={{background:C.card,border:`1px solid ${c.mixed?C.redDim:C.border}`,borderRadius:10,padding:18,position:"relative",overflow:"hidden"}}>
                {c.mixed&&<div style={{position:"absolute",top:0,left:0,right:0,height:2,background:`linear-gradient(90deg,${C.red},${C.gold})`}}/>}
                <div style={{fontSize:10,fontFamily:C.mono,letterSpacing:"0.1em",color:C.textDim,marginBottom:4}}>CLUSTER {c.id}</div>
                <div style={{fontSize:26,fontWeight:700,fontFamily:C.mono,color:C.text}}>{c.n}</div>
                <div style={{fontSize:10,color:C.textDim,marginBottom:12}}>students</div>
                <div style={{display:"flex",height:6,borderRadius:3,overflow:"hidden",marginBottom:7}}>
                  <div style={{flex:c.placed,background:C.placed}}/>
                  <div style={{flex:c.notPlaced,background:C.red}}/>
                </div>
                <div style={{display:"flex",justifyContent:"space-between",fontSize:10,marginBottom:12}}>
                  <span style={{color:C.placed}}>{c.placed} placed</span>
                  <span style={{color:C.redHi}}>{c.notPlaced} not</span>
                </div>
                <div style={{height:1,background:C.border,marginBottom:10}}/>
                <div style={{fontSize:10,fontFamily:C.mono,color:C.textDim,marginBottom:3}}>ENTROPY</div>
                <div style={{fontSize:20,fontWeight:700,fontFamily:C.mono,color:c.mixed?C.redHi:C.teal}}>{c.entropy.toFixed(4)}</div>
                <div style={{marginTop:8}}>
                  {c.mixed
                    ?<span style={{fontSize:10,color:C.redHi,background:`${C.red}15`,padding:"2px 9px",borderRadius:3,fontFamily:C.mono}}>⚠ MIXED</span>
                    :<span style={{fontSize:10,color:C.teal,background:`${C.teal}15`,padding:"2px 9px",borderRadius:3,fontFamily:C.mono}}>✓ CLEAN</span>}
                </div>
              </div>
            ))}
          </div>
          <div style={{background:C.card,border:`1px solid ${C.border}`,borderRadius:10,padding:22}}>
            <SHead icon="◈">CLUSTER COMPOSITION</SHead>
            <ResponsiveContainer width="100%" height={190}>
              <BarChart data={CLUSTERS.map(c=>({name:`C${c.id}`,placed:c.placed,notPlaced:c.notPlaced}))} barSize={32}>
                <XAxis dataKey="name" tick={{fill:C.textDim,fontSize:12,fontFamily:C.mono}} axisLine={false} tickLine={false}/>
                <YAxis tick={{fill:C.muted,fontSize:11}} axisLine={false} tickLine={false}/>
                <Tooltip contentStyle={TT}/>
                <Bar dataKey="placed" name="Placed" fill={C.placed} fillOpacity={0.85} radius={[2,2,0,0]} stackId="a"/>
                <Bar dataKey="notPlaced" name="Not Placed" fill={C.red} fillOpacity={0.85} radius={[2,2,0,0]} stackId="a"/>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </>}

        {/* ═══ SCATTER ═══ */}
        {tab==="Scatter"&&<>
          <div style={{background:C.card,border:`1px solid ${C.border}`,borderRadius:10,padding:22,marginBottom:16}}>
            <SHead icon="◎">ANOMALY vs CONTRADICTION SCORE</SHead>
            <div style={{fontSize:12,color:C.textDim,marginBottom:16}}>Top-right: simultaneously anomalous AND contradictory — highest-priority review cases.</div>
            <ResponsiveContainer width="100%" height={360}>
              <ScatterChart margin={{top:10,right:20,left:0,bottom:24}}>
                <XAxis dataKey="x" name="Anomaly" type="number" domain={[0,1]}
                  tick={{fill:C.textDim,fontSize:11,fontFamily:C.mono}} axisLine={{stroke:C.border}} tickLine={false}
                  label={{value:"Anomaly Score (Isolation Forest)",position:"insideBottom",offset:-12,fill:C.muted,fontSize:11}}/>
                <YAxis dataKey="y" name="Contradiction" type="number" domain={[0,1]}
                  tick={{fill:C.textDim,fontSize:11,fontFamily:C.mono}} axisLine={{stroke:C.border}} tickLine={false}
                  label={{value:"Contradiction Score",angle:-90,position:"insideLeft",fill:C.muted,fontSize:11}}/>
                <Tooltip content={<TTip/>}/>
                <Scatter data={scatter.filter(d=>d.label===1)} fill={C.placed} fillOpacity={0.75} name="Placed"/>
                <Scatter data={scatter.filter(d=>d.label===0)} fill={C.red} fillOpacity={0.75} name="Not Placed"/>
              </ScatterChart>
            </ResponsiveContainer>
            <div style={{display:"flex",gap:20,justifyContent:"center",marginTop:6}}>
              {[[C.placed,"Placed"],[C.red,"Not Placed"]].map(([c,l])=>(
                <div key={l} style={{display:"flex",alignItems:"center",gap:6,fontSize:12,color:C.textDim}}>
                  <div style={{width:10,height:10,borderRadius:"50%",background:c}}/>{l}
                </div>
              ))}
            </div>
          </div>
          <div style={{background:C.card,border:`1px solid ${C.border}`,borderRadius:10,padding:20}}>
            <SHead icon="◉">QUADRANT ANALYSIS</SHead>
            <div style={{display:"grid",gridTemplateColumns:"1fr 1fr",gap:12}}>
              {[
                {q:"High anomaly + High contradiction",d:"Simultaneously unusual and inconsistently treated. Top priority for manual review.",c:C.redHi,count:scatter.filter(d=>d.x>.5&&d.y>.5).length},
                {q:"Low anomaly + High contradiction",d:"Typical profiles with inconsistent outcomes — structural decision noise.",c:C.gold,count:scatter.filter(d=>d.x<=.5&&d.y>.5).length},
                {q:"High anomaly + Low contradiction",d:"Unusual students but treated consistently — edge cases handled correctly.",c:C.placed,count:scatter.filter(d=>d.x>.5&&d.y<=.5).length},
                {q:"Low anomaly + Low contradiction",d:"Typical students, consistent decisions. Reliable part of the dataset.",c:C.teal,count:scatter.filter(d=>d.x<=.5&&d.y<=.5).length},
              ].map(({q,d,c,count})=>(
                <div key={q} style={{background:C.surface,border:`1px solid ${c}30`,borderRadius:9,padding:16}}>
                  <div style={{display:"flex",justifyContent:"space-between",alignItems:"flex-start",marginBottom:6}}>
                    <div style={{fontSize:12,fontWeight:600,color:c,lineHeight:1.4,flex:1}}>{q}</div>
                    <div style={{fontSize:24,fontWeight:700,fontFamily:C.mono,color:c,marginLeft:12}}>{count}</div>
                  </div>
                  <div style={{fontSize:11,color:C.textDim,lineHeight:1.55}}>{d}</div>
                </div>
              ))}
            </div>
          </div>
        </>}
      </div>
    </div>
  );
}
