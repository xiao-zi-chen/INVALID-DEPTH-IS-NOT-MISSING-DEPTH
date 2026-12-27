from pathlib import Path
import json, re

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
ARXIV = "https://arxiv.org/abs/2612.37311"
PDF = "https://arxiv.org/pdf/2612.37311"
REPO = "https://github.com/xiao-zi-chen/INVALID-DEPTH-IS-NOT-MISSING-DEPTH"
OPENREVIEW = "https://openreview.net/forum?id=VBuqRJIIHa"
BASE = "https://xiao-zi-chen.github.io/INVALID-DEPTH-IS-NOT-MISSING-DEPTH/"
AUTHORS = "Yucheng Xiao, Tinghe Zhang, Haojia Xiang, Shilei Chen, Jiaxing Li, and Jiaheng Chen"

schema = {
    "@context":"https://schema.org",
    "@type":"LearningResource",
    "name":"Learn ProxFill: interactive RGB-D donor decision",
    "description":"Interactive teaching demo for invalid-depth encoding and local XYZ support using the OSD learn21 window.",
    "url":BASE+"learn.html",
    "learningResourceType":"Interactive visualization",
    "isPartOf":{"@id":ARXIV},
    "keywords":["RGB-D","organized XYZ","invalid depth","missing-depth corruption","3D perception","unseen object instance segmentation","depth sensing"]
}

def head():
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Learn ProxFill | Interactive RGB-D teaching demo</title>
<meta name="description" content="Interactive teaching demo for ProxFill using the real OSD learn21 window. Change the distance gate, select a target pixel, and inspect the nearest measured XYZ donor.">
<meta name="keywords" content="RGB-D tutorial, organized XYZ point cloud, invalid-depth encoding, missing depth, local XYZ filling, ProxFill, 3D perception, depth sensing, frozen checkpoint, unseen object instance segmentation, depth robustness">
<meta name="author" content="{AUTHORS}">
<meta name="citation_title" content="Invalid Depth Is Not Missing Depth">
<meta name="citation_conference" content="ICLR 2027">
<meta name="citation_arxiv_id" content="2612.37311">
<link rel="canonical" href="{BASE}learn.html">
<meta property="og:type" content="article">
<meta property="og:title" content="Learn ProxFill | Interactive RGB-D teaching demo">
<meta property="og:description" content="Click a real OSD window, change the gate, and inspect the nearest measured XYZ donor.">
<meta property="og:url" content="{BASE}learn.html">
<meta property="og:image" content="{BASE}assets/proxfill-demo-poster.png">
<link rel="stylesheet" href="assets/site.css">
<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False, separators=(",",":"))}</script>
<style>
.learn-grid{{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(280px,.65fr);gap:18px;align-items:start}}
#case-grid{{display:block;width:100%;height:auto;border:1px solid var(--line);border-radius:12px;background:#071922;cursor:crosshair;touch-action:none}}
.control-row{{display:flex;align-items:center;gap:12px;flex-wrap:wrap;margin:16px 0 0}}
.control-row label{{display:flex;align-items:center;gap:8px;min-width:170px}}
.control-row input[type=range]{{flex:1;min-width:180px;accent-color:var(--teal)}}
.control-row button{{border:1px solid var(--line);border-radius:999px;padding:8px 14px;background:var(--panel);color:var(--ink);cursor:pointer}}
.control-row button:hover,.control-row button:focus-visible{{border-color:var(--teal);color:var(--teal)}}
.legend{{display:flex;gap:14px;flex-wrap:wrap;margin-top:18px;color:var(--muted);font-size:.86rem}}
.legend-item::before{{content:"";display:inline-block;width:11px;height:11px;border-radius:3px;margin-right:6px;background:var(--legend)}}
.legend-item.measured{{--legend:#4c6671}}.legend-item.copied{{--legend:#3ad2b1}}.legend-item.zero{{--legend:#f28e46}}.legend-item.outside{{--legend:#a96091}}
.decision{{position:sticky;top:92px}}.decision h2{{color:var(--teal);font-size:1.7rem}}.decision pre{{margin-top:14px}}
@media(max-width:900px){{.learn-grid{{grid-template-columns:1fr}}.decision{{position:static}}}}
</style>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="topbar"><div class="wrap topbar-inner">
<a class="brand" href="index.html">Prox<span>Fill</span></a>
<nav aria-label="Primary navigation">
<a href="index.html">Overview</a><a href="method.html">Method</a><a href="results.html">Results</a><a href="learn.html" aria-current="page">Learn</a><a href="demo.html">Live demo</a><a href="citation.html">Citation</a><a href="{REPO}">Code</a>
</nav></div></header><main id="main">
"""

def foot():
    return f"""</main><footer class="footer"><div class="wrap footer-row"><span>ProxFill · Invalid Depth Is Not Missing Depth · ICLR 2027</span><span><a href="{ARXIV}">arXiv:2612.37311</a> · <a href="{REPO}">GitHub</a> · <a href="{OPENREVIEW}">OpenReview</a></span></div></footer></body></html>"""

sample_text = re.search(
    r'<script id="sample" type="application/json">(.*?)</script>',
    (ROOT/"docs/index.html").read_text(encoding="utf8"), re.S
).group(1)

page = head() + f"""
<section class="wrap page-head"><div class="breadcrumbs"><a href="index.html">ProxFill</a> / Learn</div>
<div class="eyebrow">ICLR 2027 accepted · teaching demo</div>
<h1>See one missing-depth decision.</h1>
<p>This interactive lesson replays the same 41 × 19 OSD learn21 window used in the paper's Figure 3 analysis. Click a target, change the distance gate, and inspect the donor coordinates.</p>
<div class="note"><strong>Why this matters.</strong> A missing observation is represented as a zero XYZ sentinel in the baseline. ProxFill changes the representation supplied to the frozen model by copying only from the original measured support.</div></section>
<section class="section"><div class="wrap"><div class="learn-grid">
<div class="card"><canvas id="case-grid" width="820" height="380" tabindex="0" aria-label="Interactive 41 by 19 OSD depth window"></canvas>
<div class="control-row"><label for="gate"><strong>Distance gate</strong><output id="gate-value">8 px</output></label><input id="gate" type="range" min="0" max="12" step="1" value="8" aria-label="Distance gate in pixels"></div>
<div class="control-row"><button type="button" id="select-p">Select p</button><button type="button" id="select-r">Select r</button><button type="button" id="reset">Reset</button></div>
<div class="legend"><span class="legend-item measured">Measured</span><span class="legend-item copied">Copied XYZ</span><span class="legend-item zero">Zero input</span><span class="legend-item outside">Outside gate</span></div>
<p class="video-caption">Keyboard users can focus the grid and use the arrow keys. Click any cell to inspect its nearest recorded donor.</p></div>
<div class="card decision" aria-live="polite"><div class="kicker">Selected target</div><h2 id="target-label">(215, 176)</h2><p id="decision-status">Copy the full XYZ triplet</p><p id="decision-distance" class="mono">d approximately 5.79 <= 8 px</p><pre id="decision-xyz"><code>XYZ = (-0.218, -0.120, 1.045) m</code></pre><p id="decision-note">The same donor triplet is copied without reprojecting it.</p><hr><div class="kicker">Window counters</div><div class="grid"><div><div id="donor-count" class="metric">302</div><div class="metric-label">candidate targets</div></div><div><div id="filled-count" class="metric">297</div><div class="metric-label">inside gate</div></div><div><div id="remaining-count" class="metric orange">5</div><div class="metric-label">outside gate</div></div></div></div>
</div></div></section>
<section class="section"><div class="wrap"><div class="section-header"><div><div class="eyebrow">Lesson plan</div><h2>Three ideas to carry into a new pipeline.</h2></div><p>This page is a compact teaching aid for RGB-D, organized point clouds, depth sensing, and robustness evaluation.</p></div>
<div class="grid"><article class="card"><div class="metric">01</div><h3>Invalid is a state</h3><p>Zero XYZ is a coordinate that a point-cloud consumer can process. It is not an explicit absence marker.</p></article><article class="card"><div class="metric orange">02</div><h3>Locality is a condition</h3><p>The donor distance is measured in the sampling domain. A gate that transfers across image scales needs calibration.</p></article><article class="card"><div class="metric">03</div><h3>Controls isolate the claim</h3><p>Fixed checkpoints, fixed support masks, and shuffled donor controls test which part of the input operation matters.</p></article></div></section>
<section class="section"><div class="wrap split"><div><div class="eyebrow">From this lesson to the paper</div><h2>Read the full evidence.</h2><p>The paper covers frozen UCN and MSMFormer comparisons, observed missing-region corruption, source-transfer controls, resolution scaling, ToF data, and outdoor LiDAR locality.</p><div class="actions"><a class="button primary" href="{ARXIV}">Read arXiv</a><a class="button" href="results.html">Browse results</a><a class="button" href="demo.html">Open Figure 3 replay</a></div></div><div class="card"><div class="kicker">Teaching terminology</div><span class="tag">RGB-D perception</span><span class="tag">organized XYZ</span><span class="tag">invalid-depth encoding</span><span class="tag">missing-depth corruption</span><span class="tag">3D point cloud</span><span class="tag">frozen checkpoint</span><span class="tag">unseen object segmentation</span><span class="tag">depth robustness</span><span class="tag">local geometric support</span><span class="tag">ToF</span><span class="tag">LiDAR</span></div></div></section>
<script>
const sample = {sample_text};
const canvas = document.getElementById("case-grid");
const ctx = canvas.getContext("2d");
const gateInput = document.getElementById("gate");
let target = [17, 9];
const colors = {{measured:"#4c6671", copied:"#3ad2b1", zero:"#f28e46", outside:"#a96091", line:"#ffde8b"}};
const cellSize = 20;
const allTargets = sample.rows.flat().filter(Boolean);
function donorFor(cell) {{ return cell ? cell[1].split(",").map(Number) : null; }}
function select(x,y) {{ target=[Math.max(0,Math.min(sample.w-1,x)),Math.max(0,Math.min(sample.h-1,y))]; update(); }}
function update() {{
  const tau = Number(gateInput.value);
  const cell = sample.rows[target[1]][target[0]];
  const donor = donorFor(cell);
  ctx.clearRect(0,0,820,380);
  for (let y=0;y<sample.h;y++) for (let x=0;x<sample.w;x++) {{
    const value = sample.rows[y][x];
    ctx.fillStyle = !value ? colors.measured : tau===0 ? colors.zero : value[0] <= tau ? colors.copied : colors.outside;
    ctx.fillRect(x*cellSize+1,y*cellSize+1,18,18);
  }}
  if (cell && donor) {{
    const tx=(target[0]+.5)*cellSize, ty=(target[1]+.5)*cellSize;
    const dx=(donor[0]-sample.x+.5)*cellSize, dy=(donor[1]-sample.y+.5)*cellSize;
    ctx.strokeStyle=colors.line; ctx.lineWidth=3; ctx.setLineDash(cell[0] <= tau ? [] : [6,4]);
    ctx.beginPath(); ctx.moveTo(tx,ty); ctx.lineTo(dx,dy); ctx.stroke(); ctx.setLineDash([]);
    if (donor[0]>=sample.x && donor[0]<sample.x+sample.w && donor[1]>=sample.y && donor[1]<sample.y+sample.h) {{ ctx.strokeStyle=colors.line; ctx.lineWidth=3; ctx.strokeRect(dx-7,dy-7,14,14); }}
  }}
  const tx=(target[0]+.5)*cellSize, ty=(target[1]+.5)*cellSize;
  ctx.strokeStyle="#ffffff"; ctx.lineWidth=3.5; ctx.beginPath(); ctx.arc(tx,ty,7.5,0,Math.PI*2); ctx.stroke();
  const inside = !!cell && cell[0] <= tau;
  document.getElementById("gate-value").textContent = tau + " px";
  document.getElementById("target-label").textContent = "("+(target[0]+sample.x)+", "+(target[1]+sample.y)+")";
  document.getElementById("decision-status").textContent = !cell ? "Keep the measured XYZ" : inside ? "Copy the full XYZ triplet" : "Keep the input zero";
  document.getElementById("decision-distance").textContent = !cell ? "Z > 0" : "d approximately "+cell[0].toFixed(2)+(inside ? " <= " : " > ")+tau+" px";
  document.querySelector("#decision-xyz code").textContent = !cell ? "XYZ out = XYZ in" : inside ? "XYZ = ("+sample.donors[cell[1]].map(v=>v.toFixed(3)).join(", ")+") m" : "XYZ = (0, 0, 0) m";
  document.getElementById("decision-note").textContent = !cell ? "This pixel already has a measured return. The gate does not modify it." : inside ? "The donor triplet is copied directly and does not become a new donor." : "The nearest measured donor is outside the current gate.";
  const eligible = allTargets.filter(v=>v[0] <= tau).length;
  document.getElementById("donor-count").textContent = allTargets.length;
  document.getElementById("filled-count").textContent = eligible;
  document.getElementById("remaining-count").textContent = allTargets.length-eligible;
}}
canvas.addEventListener("click", event => {{ const rect=canvas.getBoundingClientRect(); select(Math.floor((event.clientX-rect.left)*canvas.width/rect.width/cellSize),Math.floor((event.clientY-rect.top)*canvas.height/rect.height/cellSize)); }});
canvas.addEventListener("keydown", event => {{ const moves={{ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1]}}; if (!moves[event.key]) return; event.preventDefault(); select(target[0]+moves[event.key][0],target[1]+moves[event.key][1]); }});
gateInput.addEventListener("input",update);
document.getElementById("select-p").onclick=()=>select(17,9);
document.getElementById("select-r").onclick=()=>select(20,9);
document.getElementById("reset").onclick=()=>{{ gateInput.value=8; select(17,9); }};
update();
</script>
"""
(SITE/"learn.html").write_text(page+foot(),encoding="utf8")
print("Wrote", SITE/"learn.html")

