"""Self-contained interactive HTML viewer (the successor of the HyperGodot interface).

:func:`to_html` writes a single HTML file (no external resources) in which the
hypergraph can be explored in any modern browser: vertices can be dragged and
the padded convex hulls of the hyperedges follow them (recomputed with
Andrew's monotone chain, as in HyperGodot); the view can be zoomed and
panned; clicking a vertex keeps only its hyperedges (click again to restore);
group tags (e.g. time slices, human/machine work) get their own line styles
and can be switched on and off; the layouts precomputed in Python (HAT-VIS
similarity, HyperGodot force-directed, membership-aware, circular, ...) can be
switched; vertex sizes and hull widths can be bound to the degree, weight or
size; the current view can be saved as SVG.
"""

from __future__ import annotations

import html
import json
import pathlib

import numpy as np

from .core import Hypergraph
from .plotting._style import BRAND, LINESTYLES, color_cycle

__all__ = ["to_html"]

_DASH = {"-": "", "--": "7,4", ":": "2,3", "-.": "7,3,2,3"}

_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>__TITLE__</title>
<meta name="generator" content="hatvis">
<style>
body{margin:0;font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color:#1F2A36;background:#fff}
header{display:flex;gap:14px;align-items:center;flex-wrap:wrap;padding:8px 14px;border-bottom:3px solid __BRAND__}
header h1{font-size:17px;margin:0 12px 0 0;color:__BRAND__}
label{font-size:12px} select,input{font-size:12px}
#wrap{display:flex} #svg{flex:1;height:calc(100vh - 56px);cursor:grab;background:#fff}
#side{width:250px;border-left:1px solid #E3E7EC;padding:8px 10px;font-size:12px;overflow:auto;height:calc(100vh - 72px)}
.node{cursor:pointer} .node text{font-size:11px;pointer-events:none;fill:#1F2A36}
.lg{cursor:pointer;margin:2px 0} .lg.off{opacity:.35} .sw{display:inline-block;width:22px;height:0;border-top:3px solid #6B7785;vertical-align:middle;margin-right:6px}
#info{margin-top:10px;color:#6B7785;white-space:pre-wrap}
button{font-size:12px}
</style></head><body>
<header><h1>__TITLE__</h1>
<label>layout <select id="layout"></select></label>
<label>vertex size <select id="nsize"><option value="degree">degree</option><option value="const">constant</option></select></label>
<label>line width <select id="ewidth"><option value="weight">weight</option><option value="size">size</option><option value="const">constant</option></select></label>
<label>padding <input id="pad" type="range" min="4" max="40" value="14"></label>
<label>smoothness <input id="pts" type="range" min="6" max="48" value="16"></label>
<label><input id="fill" type="checkbox" checked> fill</label>
<input id="search" placeholder="find vertex" size="10">
<button id="reset">reset view</button><button id="save">save SVG</button>
</header>
<div id="wrap"><svg id="svg" xmlns="http://www.w3.org/2000/svg"><g id="vp"><g id="hulls"></g><g id="nodes"></g></g></svg>
<div id="side"><b>Hyperedges</b><div id="legend"></div><div id="groups"></div><div id="info">Drag vertices, scroll to zoom, drag the background to pan. Click a vertex to keep only its hyperedges.</div></div></div>
<script>
const DATA=__DATA__;
const svg=document.getElementById('svg'),vp=document.getElementById('vp'),G=document.getElementById('hulls'),N=document.getElementById('nodes');
const NS='http://www.w3.org/2000/svg';let W=800,Hh=600,tx=0,ty=0,sc=1,focus=null;
const hidden=new Set(),hiddenGroups=new Set();
const pos={};let current=Object.keys(DATA.layouts)[0];
function setLayout(name){current=name;const L=DATA.layouts[name];const r=svg.getBoundingClientRect();W=r.width;Hh=r.height;
 const m=60,s=Math.min(W,Hh)-2*m;for(const n of DATA.nodes){const p=L[n.id];pos[n.id]=[m+p[0]*s+(W-s-2*m)/2,m+(1-p[1])*s];}draw();}
function cross(o,a,b){return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0]);}
function hull(P){P=P.slice().sort((a,b)=>a[0]-b[0]||a[1]-b[1]);if(P.length<3)return P;const lo=[],up=[];
 for(const p of P){while(lo.length>=2&&cross(lo[lo.length-2],lo[lo.length-1],p)<=0)lo.pop();lo.push(p);}
 for(let i=P.length-1;i>=0;i--){const p=P[i];while(up.length>=2&&cross(up[up.length-2],up[up.length-1],p)<=0)up.pop();up.push(p);}
 up.pop();lo.pop();return lo.concat(up);}
function el(t,a){const e=document.createElementNS(NS,t);for(const k in a)e.setAttribute(k,a[k]);return e;}
function scaleOf(v,lo,hi,mn,mx){return mx>mn?lo+(hi-lo)*(v-mn)/(mx-mn):(lo+hi)/2;}
function draw(){G.innerHTML='';N.innerHTML='';const pad=+document.getElementById('pad').value,k=+document.getElementById('pts').value,fill=document.getElementById('fill').checked;
 const wmode=document.getElementById('ewidth').value,nmode=document.getElementById('nsize').value;
 const ws=DATA.edges.map(e=>wmode==='weight'?e.weight:e.members.length),wmn=Math.min(...ws),wmx=Math.max(...ws);
 const layer={};const order=DATA.edges.map((e,i)=>i).sort((a,b)=>DATA.edges[a].members.length-DATA.edges[b].members.length);
 const vis=i=>{const e=DATA.edges[i];return !hidden.has(e.id)&&!hiddenGroups.has(e.group)&&(focus===null||e.members.includes(focus));};
 const shapes=[];
 for(const i of order){const e=DATA.edges[i];if(!vis(i))continue;const pts=[];
  for(const v of e.members){const l=layer[v]||0;layer[v]=l+1;const r=pad*(1+0.45*l);const p=pos[v];
   for(let j=0;j<k;j++){const a=2*Math.PI*j/k;pts.push([p[0]+r*Math.cos(a),p[1]+r*Math.sin(a)]);}}
  const h=hull(pts);const d='M'+h.map(p=>p[0].toFixed(1)+','+p[1].toFixed(1)).join('L')+'Z';
  const w=wmode==='const'?1.8:scaleOf(ws[i],1.2,4.5,wmn,wmx);
  shapes.push([e,d,w]);}
 for(let s=shapes.length-1;s>=0;s--){const [e,d,w]=shapes[s];
  const p=el('path',{d:d,fill:fill?e.color:'none','fill-opacity':fill?0.12:0,stroke:e.color,'stroke-width':w,'stroke-dasharray':e.dash});
  const t=el('title',{});t.textContent=e.label+' ('+e.members.length+' vertices, weight '+e.weight+(e.group!==null?', '+e.group:'')+')';p.appendChild(t);G.appendChild(p);}
 const ds=DATA.nodes.map(n=>n.degree),dmx=Math.max(...ds,1);
 for(const n of DATA.nodes){const p=pos[n.id];const r=nmode==='const'?6:4+9*n.degree/dmx;const g=el('g',{class:'node',transform:'translate('+p[0]+','+p[1]+')'});
  const c=el('circle',{r:r,fill:n.color,stroke:'#fff','stroke-width':1.2});if(focus!==null&&n.id!==focus&&!DATA.edges.some(e=>e.members.includes(focus)&&e.members.includes(n.id)))c.setAttribute('opacity',0.25);
  if(n.id===focus)c.setAttribute('stroke','#D55E00');g.appendChild(c);const t=el('text',{x:r+3,y:-r});t.textContent=n.label;g.appendChild(t);
  const tt=el('title',{});tt.textContent=n.label+' (degree '+n.degree+')';g.appendChild(tt);g.dataset.id=n.id;N.appendChild(g);}
 vp.setAttribute('transform','translate('+tx+','+ty+') scale('+sc+')');}
// interaction
let drag=null,pan=null,moved=false;
N.addEventListener('mousedown',ev=>{const g=ev.target.closest('.node');if(!g)return;drag=g.dataset.id;moved=false;ev.stopPropagation();});
svg.addEventListener('mousedown',ev=>{pan=[ev.clientX-tx,ev.clientY-ty];svg.style.cursor='grabbing';});
window.addEventListener('mousemove',ev=>{if(drag!==null){const r=svg.getBoundingClientRect();pos[drag]=[(ev.clientX-r.left-tx)/sc,(ev.clientY-r.top-ty)/sc];moved=true;draw();}
 else if(pan){tx=ev.clientX-pan[0];ty=ev.clientY-pan[1];vp.setAttribute('transform','translate('+tx+','+ty+') scale('+sc+')');}});
window.addEventListener('mouseup',ev=>{if(drag!==null&&!moved){focus=(focus===drag)?null:drag;info();draw();}drag=null;pan=null;svg.style.cursor='grab';});
svg.addEventListener('wheel',ev=>{ev.preventDefault();const r=svg.getBoundingClientRect(),x=ev.clientX-r.left,y=ev.clientY-r.top,f=ev.deltaY<0?1.1:1/1.1;
 tx=x-(x-tx)*f;ty=y-(y-ty)*f;sc*=f;vp.setAttribute('transform','translate('+tx+','+ty+') scale('+sc+')');},{passive:false});
function info(){const box=document.getElementById('info');if(focus===null){box.textContent='Drag vertices, scroll to zoom, drag the background to pan. Click a vertex to keep only its hyperedges.';return;}
 const es=DATA.edges.filter(e=>e.members.includes(focus));box.textContent=DATA.nodes.find(n=>n.id===focus).label+' belongs to '+es.length+' hyperedge(s):\n'+es.map(e=>'- '+e.label).join('\n');}
// controls
const sel=document.getElementById('layout');for(const k of Object.keys(DATA.layouts)){const o=document.createElement('option');o.value=k;o.textContent=k;sel.appendChild(o);}
sel.onchange=()=>setLayout(sel.value);
for(const id of ['pad','pts','fill','nsize','ewidth'])document.getElementById(id).oninput=draw;
document.getElementById('reset').onclick=()=>{tx=0;ty=0;sc=1;focus=null;hidden.clear();hiddenGroups.clear();buildLegend();setLayout(current);info();};
document.getElementById('search').oninput=ev=>{const q=ev.target.value.toLowerCase();const n=DATA.nodes.find(n=>n.label.toLowerCase()===q);focus=n?n.id:null;info();draw();};
document.getElementById('save').onclick=()=>{const clone=svg.cloneNode(true);clone.setAttribute('width',svg.clientWidth);clone.setAttribute('height',svg.clientHeight);
 const blob=new Blob([new XMLSerializer().serializeToString(clone)],{type:'image/svg+xml'});const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='hypergraph.svg';a.click();};
function buildLegend(){const L=document.getElementById('legend');L.innerHTML='';for(const e of DATA.edges){const d=document.createElement('div');d.className='lg'+(hidden.has(e.id)?' off':'');
 d.innerHTML='<span class="sw" style="border-top:3px '+(e.dash?'dashed':'solid')+' '+e.color+'"></span>'+e.label;d.onclick=()=>{hidden.has(e.id)?hidden.delete(e.id):hidden.add(e.id);buildLegend();draw();};L.appendChild(d);}
 const Gd=document.getElementById('groups');Gd.innerHTML='';if(DATA.groups.length){Gd.innerHTML='<br><b>Groups</b>';for(const g of DATA.groups){const d=document.createElement('div');d.className='lg'+(hiddenGroups.has(g.name)?' off':'');
 d.innerHTML='<span class="sw" style="border-top:3px '+(g.dash?'dashed':'solid')+' #6B7785"></span>'+g.name;d.onclick=()=>{hiddenGroups.has(g.name)?hiddenGroups.delete(g.name):hiddenGroups.add(g.name);buildLegend();draw();};Gd.appendChild(d);}}}
buildLegend();window.addEventListener('resize',()=>setLayout(current));setLayout(current);
</script></body></html>
"""


def to_html(H: Hypergraph, path=None, layouts=("similarity", "force", "membership", "circular"), pos: dict | None = None,
            group: str | None = None, node_color=None, edge_color=None, title: str | None = None,
            random_state=0) -> str:
    """Write a self-contained interactive HTML view of a hypergraph and return the HTML text.

    Parameters
    ----------
    H : Hypergraph
    path : str or Path, optional
        Output file; if omitted only the HTML string is returned.
    layouts : sequence of str
        Layouts precomputed for the layout switch (names of
        :func:`hatvis.plotting.resolve_layout`).
    pos : dict, optional
        An additional user layout, listed first as ``"custom"``.
    group : str, optional
        ``edge_data`` column used as group tag (line styles, toggles).
    node_color, edge_color : mapping label -> color, optional
    """
    from .plotting.nodelink import resolve_layout
    lay = {}
    if pos is not None:
        lay["custom"] = pos
    for name in layouts:
        try:
            lay[name] = resolve_layout(H, None, name, random_state)
        except Exception:  # pragma: no cover - a layout may not apply (e.g. too small)
            continue
    layouts_json = {name: {str(k): [float(x) for x in np.asarray(v)[:2]] for k, v in p.items()}
                    for name, p in lay.items()}
    ecols = dict(zip(H.edges, color_cycle(H.n_edges), strict=True))
    if edge_color:
        ecols.update(edge_color)
    groups = []
    gstyle = {}
    if group is not None and group in H.edge_data:
        for k, g in enumerate(dict.fromkeys(H.edge_data[group].tolist())):
            gstyle[g] = _DASH[LINESTYLES[k % len(LINESTYLES)]]
            groups.append({"name": None if g is None else str(g), "dash": gstyle[g]})
    deg = H.degrees()
    nodes = [{"id": str(v), "label": str(v), "degree": int(deg[v]),
              "color": (node_color or {}).get(v, BRAND)} for v in H.nodes]
    edges = []
    for (e, mem), w in zip(H, H.weights, strict=True):
        g = H.edge_data.loc[e, group] if group is not None and group in H.edge_data else None
        edges.append({"id": str(e), "label": str(e), "members": [str(v) for v in mem], "weight": float(w),
                      "group": None if g is None else str(g), "color": ecols[e], "dash": gstyle.get(g, "")})
    data = {"nodes": nodes, "edges": edges, "layouts": layouts_json, "groups": groups}
    title = html.escape(title or H.name or "hypergraph")
    text = (_TEMPLATE.replace("__DATA__", json.dumps(data).replace("</", "<\\/")).replace("__TITLE__", title)
            .replace("__BRAND__", BRAND))
    if path is not None:
        pathlib.Path(path).write_text(text, encoding="utf-8")
    return text
