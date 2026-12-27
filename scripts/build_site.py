from pathlib import Path
import re
import json

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
SITE.mkdir(exist_ok=True)

ARXIV = "https://arxiv.org/abs/2612.37311"
PDF = "https://arxiv.org/pdf/2612.37311"
REPO = "https://github.com/xiao-zi-chen/INVALID-DEPTH-IS-NOT-MISSING-DEPTH"
OPENREVIEW = "https://openreview.net/forum?id=VBuqRJIIHa"
BASE = "https://xiao-zi-chen.github.io/INVALID-DEPTH-IS-NOT-MISSING-DEPTH/"
AUTHORS = "Yucheng Xiao, Tinghe Zhang, Haojia Xiang, Shilei Chen, Jiaxing Li, and Jiaheng Chen"
ABSTRACT = ("Common RGB-D pipelines can encode an invalid depth return as XYZ=(0,0,0), "
            "turning an absence into a camera-origin point. ProxFill is a training-free "
            "post-acquisition intervention that copies one nearby valid XYZ triplet into "
            "an invalid pixel within a distance gate while preserving measured support. "
            "The paper studies structured missing-depth corruption and robustness within "
            "the evaluated frozen RGB-D segmentation pipelines.")
KEYWORDS = [
    "ProxFill", "Invalid Depth Is Not Missing Depth", "RGB-D perception", "RGBD perception",
    "depth sensing", "invalid depth encoding", "missing depth", "missing-depth robustness",
    "invalid depth handling", "zero-depth sentinel", "camera-origin sentinel", "XYZ=(0,0,0)",
    "zero XYZ", "organized XYZ", "organized point cloud", "point-cloud input representation",
    "depth map to XYZ", "local XYZ support", "nearest valid pixel", "distance-gated filling",
    "training-free post-acquisition processing", "frozen RGB-D model", "frozen checkpoint",
    "unseen object instance segmentation", "unseen object segmentation", "RGB-D instance segmentation",
    "3D vision", "3D perception", "depth hole filling", "depth completion", "depth inpainting",
    "sensor corruption", "structured missingness", "corruption protocol", "robustness evaluation",
    "reproducible benchmarking", "image-geometry correspondence", "active stereo", "structured light",
    "time-of-flight", "ToF", "LiDAR", "range image", "3D reconstruction input", "camera calibration",
    "resolution-aware gate", "OSD", "OCID", "HouseCat6D", "UCN", "MSMFormer", "ClearGrasp",
    "ICLR 2027", "arXiv:2612.37311"
]
KEYWORD_META = ", ".join(KEYWORDS)

def head(title, description, path="", schema=None):
    url = BASE + path
    schema_tag = f'<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False, separators=(",", ":"))}</script>' if schema else ""
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<meta name="robots" content="index,follow,max-image-preview:large,max-video-preview:-1">
<meta name="keywords" content="{KEYWORD_META}">
<meta name="subject" content="RGB-D depth representation, organized XYZ point clouds, unseen-object instance segmentation, and robustness evaluation">
<meta name="classification" content="Computer vision; RGB-D perception; 3D point-cloud input representation; depth sensing">
<meta name="citation_keywords" content="{KEYWORD_META}">
<meta name="DC.title" content="Invalid Depth Is Not Missing Depth">
<meta name="DC.creator" content="{AUTHORS}">
<meta name="DC.subject" content="{KEYWORD_META}">
<meta name="DC.language" content="en">
<meta name="author" content="{AUTHORS}">
<meta name="citation_title" content="Invalid Depth Is Not Missing Depth">
<meta name="citation_author" content="Yucheng Xiao">
<meta name="citation_author" content="Tinghe Zhang">
<meta name="citation_author" content="Haojia Xiang">
<meta name="citation_author" content="Shilei Chen">
<meta name="citation_author" content="Jiaxing Li">
<meta name="citation_author" content="Jiaheng Chen">
<meta name="citation_publication_date" content="2026/12/22">
<meta name="citation_conference" content="ICLR 2027">
<meta name="citation_pdf_url" content="{PDF}">
<meta name="citation_arxiv_id" content="2612.37311">
<meta name="citation_abstract_html_url" content="{ARXIV}">
<link rel="canonical" href="{url}">
<link rel="alternate" type="application/pdf" href="{PDF}">
<link rel="alternate" type="text/plain" href="{BASE}llms.txt" title="Machine-readable project summary">
<link rel="alternate" type="text/plain" href="{BASE}llms-full.txt" title="Machine-readable project details">
<meta property="og:type" content="website">
<meta property="og:site_name" content="ProxFill">
<meta property="og:locale" content="en_US">
<meta property="og:locale:alternate" content="zh_CN">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}assets/example.png">
<meta property="og:image:alt" content="RGB-D frames comparing published invalid-depth handling with ProxFill">
<meta property="og:video" content="{BASE}assets/proxfill-demo.mp4">
<meta property="og:video:type" content="video/mp4">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{description}">
<meta name="twitter:image" content="{BASE}assets/example.png">
<link rel="stylesheet" href="assets/site.css?v=20261227b">
{schema_tag}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="topbar"><div class="wrap topbar-inner">
<a class="brand" href="index.html">Prox<span>Fill</span></a>
<nav aria-label="Primary navigation">
<a href="index.html">Overview</a>
<a href="method.html">Method</a>
<a href="results.html">Results</a>
<a href="learn.html">Learn</a>
<a href="demo.html">Live demo</a>
<a href="citation.html">Citation</a>
<a href="glossary.html">Glossary</a>
<a href="{REPO}">Code ↗</a>
</nav>
</div></header>
<main id="main">
"""

def foot():
    return f"""</main>
<footer class="footer"><div class="wrap footer-row">
<span>ProxFill · Invalid Depth Is Not Missing Depth · ICLR 2027</span>
<span><a href="{ARXIV}">arXiv:2612.37311</a> · <a href="{REPO}">GitHub</a> · <a href="{OPENREVIEW}">OpenReview</a></span>
</div></footer>
</body></html>
"""

article_schema = {
    "@context":"https://schema.org",
    "@graph":[
        {"@type":"ScholarlyArticle","@id":ARXIV,"name":"Invalid Depth Is Not Missing Depth",
         "headline":"Invalid Depth Is Not Missing Depth","url":ARXIV,"sameAs":[ARXIV,PDF,OPENREVIEW,REPO],
         "datePublished":"2026-12-22","publicationStatus":"Accepted at ICLR 2027","award":"Accepted at ICLR 2027","isPartOf":{"@type":"PublicationIssue","name":"ICLR 2027"},"publisher":{"@type":"Organization","name":"International Conference on Learning Representations","url":"https://iclr.cc/"},
         "mainEntityOfPage":BASE,"image":BASE+"assets/example.png",
         "author":[{"@type":"Person","name":x} for x in ["Yucheng Xiao","Tinghe Zhang","Haojia Xiang","Shilei Chen","Jiaxing Li","Jiaheng Chen"]],
         "keywords":KEYWORDS,
         "abstract":ABSTRACT,
         "inLanguage":"en", "isAccessibleForFree":True,
         "genre":"computer vision research article",
         "about":[{"@type":"Thing","name":term} for term in ["RGB-D perception", "invalid depth encoding", "organized XYZ point clouds", "unseen object instance segmentation", "missing-depth robustness"]],
         "identifier":["arXiv:2612.37311", ARXIV],
         "codeRepository":REPO},
        {"@type":"SoftwareSourceCode","name":"ProxFill","codeRepository":REPO,"url":REPO,
         "programmingLanguage":"Python","runtimePlatform":"Python 3.10+","softwareVersion":"1.0.0",
         "description":"Training-free local XYZ copying for invalid RGB-D depth inputs in frozen unseen-object segmentation pipelines.",
         "keywords":KEYWORDS, "isAccessibleForFree":True, "citation":ARXIV},
        {"@type":"VideoObject","name":"ProxFill case video: Invalid Depth Is Not Missing Depth",
         "description":"A real OSD case video showing zero XYZ encoding, local donor selection, a labelled geometric schematic, and frozen-pipeline evidence.",
         "keywords":["RGB-D", "invalid depth", "zero XYZ", "organized point cloud", "local XYZ donor", "unseen object segmentation"],
         "thumbnailUrl":BASE+"assets/proxfill-demo-poster.png","contentUrl":BASE+"assets/proxfill-demo.mp4",
         "uploadDate":"2026-12-27","duration":"PT28S","isPartOf":{"@type":"ScholarlyArticle","@id":ARXIV}}
    ]
}

index = head("ProxFill | Invalid Depth Is Not Missing Depth",
             "ProxFill is a training-free local XYZ intervention for RGB-D unseen object instance segmentation. It studies invalid-depth encoding, structured missingness, and frozen-model robustness.",
             "", article_schema) + f"""
<section class="wrap hero">
<div>
<div class="eyebrow">ICLR 2027 ACCEPTED / arXiv:2612.37311</div>
<h1><span>Invalid depth is</span><span>not missing depth.</span></h1>
<p class="lede">ProxFill makes missing RGB-D observations explicit for a frozen segmentation pipeline. It copies a nearby valid XYZ triplet only when a local donor lies within the distance gate, leaving measured points untouched.</p>
<p class="byline"><strong>{AUTHORS}</strong><br>Northeastern University · Institute of Automation, Chinese Academy of Sciences · Harbin Institute of Technology, Shenzhen</p>
<div class="actions"><a class="button primary" href="{ARXIV}">Read the paper ↗</a><a class="button" href="demo.html">Run the interactive demo</a><a class="button" href="{REPO}">Inspect the code</a></div>
<p class="hero-context">Diagnostic input intervention · organized XYZ · frozen RGB-D model</p>
<div class="note"><strong>Accepted at ICLR 2027.</strong> The public arXiv record lists the paper as accepted and links the final public version.</div>
</div>
<div class="hero-art" aria-label="Visual summary of the paper">
<figure class="hero-figure hero-figure-main"><img src="assets/example.png" alt="Real OSD RGB-D examples comparing no depth return, published handling, and ProxFill"><figcaption>Real OSD examples · published vs ProxFill</figcaption></figure>
<figure class="hero-figure"><img src="assets/method.png" alt="ProxFill method diagram with a frozen UCN and local XYZ donor"><figcaption>Method · frozen UCN</figcaption></figure>
<figure class="hero-figure"><img src="assets/geometry-schematic-compact.png" alt="Labelled geometric schematic for the ProxFill distance gate"><figcaption>Geometry · τ = 8 px</figcaption></figure>
</div>
</section>

<section class="section"><div class="wrap">
<div class="section-header"><div><div class="eyebrow">Concrete case video</div><h2>Follow one OSD donor decision</h2></div><p>The video uses the actual OSD learn21 41×19 window, compares zero encoding with τ=8 ProxFill, and then shows the frozen-UCN qualitative case. Captions are included.</p></div>
<video controls preload="metadata" poster="assets/proxfill-demo-poster.png">
<source src="assets/proxfill-demo.mp4" type="video/mp4">
<track kind="captions" srclang="en" src="assets/proxfill-demo.vtt" label="English" default>
Your browser does not support the video element. <a href="assets/proxfill-demo.mp4">Download the MP4 demo.</a>
</video>
<p class="video-caption">The video shows the representation change and selected qualitative frames. Quantitative claims are reported with their exact evaluation conditions below.</p>
</div></section>

<section class="section"><div class="wrap">
<div class="section-header"><div><div class="eyebrow">At a glance</div><h2>What the paper establishes</h2></div><p>All accuracy comparisons below keep the downstream checkpoint frozen. The scope is within the evaluated pipelines and missingness regimes.</p></div>
<div class="grid">
<article class="card"><div class="metric">+17.61</div><div class="metric-label">Object-F points</div><div class="metric-note">OSD · 20.13% achieved removal · frozen UCN</div></article>
<article class="card"><div class="metric orange">+25.39</div><div class="metric-label">Boundary-F points</div><div class="metric-note">OSD · 20.13% achieved removal · frozen UCN</div></article>
<article class="card"><div class="metric">88.69</div><div class="metric-label">Object-F under cumulative corruption</div><div class="metric-note">OSD · missingness plus bounded donor noise</div></article>
</div>
</div></section>

<section class="section"><div class="wrap split">
<div><div class="eyebrow">Method</div><h2>Preserve local geometry without retraining.</h2>
<p>Invalid pixels are often encoded as the camera-origin sentinel. A frozen model can then receive a geometric point that was never measured. ProxFill operates after acquisition and before segmentation.</p>
<ul class="list">
<li><strong>Measured support stays fixed.</strong><span>Only originally valid pixels can act as donors.</span></li>
<li><strong>One complete XYZ triplet is copied.</strong><span>No RGB guidance, learned parameters, or new checkpoint is required.</span></li>
<li><strong>A distance gate limits locality.</strong><span>At the reported OSD operating point, the gate is τ=8 pixels.</span></li>
</ul>
<a class="button" href="method.html">Read the method page</a></div>
<div class="figure"><img src="assets/method.png" alt="Paper method figure showing zero encoding, ProxFill, nearest measured point, and depth along a row"><p class="caption">The paper's method figure. It shows the shared RGB input, frozen UCN, local donor selection, and out-of-gate behavior.</p></div>
</div></section>

<section class="section geometry-section"><div class="wrap">
<div class="section-header"><div><div class="eyebrow">Geometric reading</div><h2>Zero XYZ becomes a point at the camera origin.</h2></div><p>The post-acquisition representation is easier to read when the measured surface, local donor and camera-origin sentinel share one wide panel.</p></div>
<div class="geometry-board"><div class="geometry-copy"><p>The nearby measured donor stays on the observed surface when the pixel distance is within the gate. The distant target keeps the original invalid value. This panel is an explanatory model and is labelled as such.</p><div class="note"><strong>Reported values.</strong> The OSD analysis uses <code>τ=8</code> pixels, with <code>d(p,q)=5.79</code> pixels and <code>d(r,q)=8.59</code> pixels in the illustrated window.</div><div class="geometry-rules"><div><strong>p</strong><span>5.79 px ≤ 8 px · copy X(q)</span></div><div><strong>r</strong><span>8.59 px &gt; 8 px · retain zero</span></div></div><div class="geometry-scope"><div class="kicker">Scope</div><p>Post-acquisition representation handling for a frozen RGB-D pipeline. Sensor calibration and material-specific confidence checks remain upstream.</p></div></div><div class="figure geometry-figure"><div class="figure-kicker">EXPLANATORY MODEL · OSD VALUES</div><img src="assets/geometry-schematic-compact.png" alt="Geometric schematic showing a camera-origin zero XYZ sentinel, a local measured donor, and the ProxFill distance gate"><p class="caption">The rendering explains the representation operation. It is not a recovered sensor scan.</p></div></div>
</div></section>

<section class="section"><div class="wrap">
<div class="section-header"><div><div class="eyebrow">Explore</div><h2>Evidence you can inspect</h2></div><p>Each page is a stable, crawlable entry point with a clear scope and a direct source link.</p></div>
<div class="site-map">
<a href="method.html"><strong>Method and assumptions</strong><span>Invalid-depth encoding, local donor support, corruption protocol, and limitations.</span></a>
<a href="results.html"><strong>Results and controls</strong><span>Frozen-pipeline comparisons, independent corruption sources, and the shuffle control.</span></a>
<a href="learn.html"><strong>Teaching demo</strong><span>Click a real OSD window, change tau, and inspect the donor XYZ decision step by step.</span></a>
<a href="demo.html"><strong>Interactive Figure 3 replay</strong><span>Explore the 41×19 window and change the distance radius in a browser.</span></a>
<a href="citation.html"><strong>Citation and resources</strong><span>BibTeX, CITATION.cff, reproducibility commands, and canonical links.</span></a>
</div>
</div></section>

<section class="section"><div class="wrap">
<div class="eyebrow">Scope</div><h2>Use the result with the right conditions.</h2>
<p class="quote">ProxFill is a post-acquisition input intervention. It does not reconstruct raw sensor measurements, guarantee correctness across depth discontinuities, or establish robustness for models with explicit invalid-depth handling. See the <a href="method.html#limitations">limitations</a> before transferring the pixel gate to a new resolution or sensor.</p>
</div></section>
"""
(SITE/"index.html").write_text(index+foot(),encoding="utf-8")

method = head("Method | ProxFill", "How ProxFill handles invalid RGB-D depth as organized XYZ, with local donor selection, a distance gate, and explicit scope.", "method.html", article_schema) + f"""
<section class="wrap page-head"><div class="breadcrumbs"><a href="index.html">ProxFill</a> / Method</div><div class="eyebrow">Input representation</div><h1>Local support for invalid XYZ.</h1><p>ProxFill tests whether a segmentation pipeline's response changes when missing observations are represented as nearby measured geometry instead of a camera-origin sentinel.</p></section>
<section class="section"><div class="wrap"><div class="figure"><img src="assets/method.png" alt="ProxFill method architecture and local nearest-point analysis"><p class="caption">A shared RGB image and one frozen model receive either zero XYZ or ProxFill's gated local XYZ assignment.</p></div></div></section>
<section class="section"><div class="wrap split">
<div><div class="eyebrow">01 · Confound</div><h2>Zero is a coordinate, not an absence.</h2><p>Many organized RGB-D loaders encode invalid pixels as <code>XYZ=(0,0,0)</code>. A point-cloud model may therefore process an artificial cluster at the camera origin. The paper separates that encoding effect from downstream architecture by comparing inputs to the same frozen checkpoint.</p><p class="note">The broader context includes RGB-D 3D perception and the input representation used before tasks such as reconstruction. ProxFill itself evaluates unseen-object segmentation and does not claim to reconstruct a missing surface.</p></div>
<div class="card"><div class="kicker">Representation contract</div><p><strong>Valid return</strong> · finite XYZ with positive Z</p><p><strong>Invalid return</strong> · excluded from donor support</p><p><strong>Output</strong> · measured values preserved, gated copies inserted only at invalid targets</p></div>
</div></section>
<section class="section"><div class="wrap split">
<div><div class="eyebrow">02 · Intervention</div><h2>Copy a local measured triplet.</h2><p>For an invalid target pixel <code>p</code>, choose a nearest valid donor <code>q</code> in the original support mask. If <code>d(p,q) ≤ τ</code>, assign the donor's complete XYZ vector. If the gate is exceeded, retain the original invalid encoding.</p><pre><code>support = (xyz[2] &gt; 0) &amp; finite(xyz).all(axis=0)
donor = nearest_original_valid_pixel(target, support)
filled[target] = xyz[:, donor]       if distance &lt;= tau
filled[target] = xyz[:, target]      otherwise</code></pre></div>
<div class="card"><div class="kicker">Why complete XYZ?</div><p>It is a minimal post-hoc operation that preserves the recorded donor measurement. A target-ray reprojection control gives similar segmentation scores in the paper, supporting locality as the central factor rather than a unique reconstruction rule.</p></div>
</div></section>
<section class="section"><div class="wrap">
<div class="eyebrow">03 · Evaluation</div><h2>Corruptions that preserve observed structure.</h2>
<p>The protocol samples connected hole shapes and placement statistics from observed missing-depth frames. A separate transfer experiment builds both components only from 120 ARID10 development frames before applying the generator to OSD and held-out OCID. The paper also reports real ToF and outdoor LiDAR controls.</p>
<div class="grid"><article class="card"><div class="kicker">Structured holes</div><p>Connected components and spatial placement are sampled instead of independent i.i.d. pixels.</p></article><article class="card"><div class="kicker">Source transfer</div><p>The independent-source experiment excludes target collections from both the shape bank and placement prior.</p></article><article class="card"><div class="kicker">Mechanistic control</div><p>A fixed fill mask and fixed XYZ multiset are shuffled to test whether local image–geometry correspondence matters.</p></article></div>
</div></section>
<section id="limitations" class="section"><div class="wrap"><div class="eyebrow">Limitations</div><h2>What the method does not claim.</h2><ul class="list">
<li><strong>Not raw sensor reconstruction.</strong><span>Sensor-native confidence checks, calibration, or material-specific failure models can precede ProxFill.</span></li>
<li><strong>Not scale invariant.</strong><span>The pixel gate depends on image resolution, intrinsics, and object distance. HouseCat6D scale controls recover only part of the VGA boundary gap.</span></li>
<li><strong>Not a universal segmentation guarantee.</strong><span>Donors can cross object boundaries, and pipelines with explicit validity handling need their own evaluation.</span></li>
<li><strong>Not a material model.</strong><span>Transparent and specular failures can be material-dependent. The paper reports this limitation explicitly.</span></li>
</ul></div></section>
"""
(SITE/"method.html").write_text(method+foot(),encoding="utf-8")

results = head("Results | ProxFill", "Results and controls for ProxFill on frozen RGB-D unseen object instance segmentation pipelines.", "results.html", article_schema) + f"""
<section class="wrap page-head"><div class="breadcrumbs"><a href="index.html">ProxFill</a> / Results</div><div class="eyebrow">Frozen-pipeline evidence</div><h1>Accuracy changes when the input changes.</h1><p>These paired comparisons use the same checkpoint and differ in invalid-depth handling. Scores are percentages and deltas are percentage points.</p></section>
<section class="section"><div class="wrap"><div class="section-header"><div><h2>Native OSD · original filter on</h2><p>111 frames, native resolution, published zero encoding versus ProxFill.</p></div><a class="button" href="results-viewer.html">Open paired results viewer</a></div>
<div class="table-wrap"><table class="table"><thead><tr><th>Pipeline</th><th>Object-F baseline → ProxFill</th><th>Δ</th><th>Boundary-F baseline → ProxFill</th><th>Δ</th></tr></thead><tbody>
<tr><td><strong>UCN</strong></td><td>86.26 → 89.03</td><td>+2.77</td><td>67.38 → 74.44</td><td>+7.06</td></tr>
<tr><td><strong>UCN+</strong></td><td>87.28 → 90.05</td><td>+2.77</td><td>70.50 → 77.43</td><td>+6.93</td></tr>
<tr><td><strong>MSMFormer</strong></td><td>82.81 → 88.85</td><td>+6.04</td><td>60.61 → 75.72</td><td>+15.11</td></tr>
<tr><td><strong>MSMFormer+</strong></td><td>86.50 → 89.01</td><td>+2.51</td><td>68.30 → 76.21</td><td>+7.91</td></tr>
</tbody></table></div></div></section>
<section class="section"><div class="wrap"><div class="section-header"><div><h2>Independent corruption sources</h2><p>The generator uses only 120 ARID10 development frames for the shape bank and placement prior. Placement continues until 20.02% of valid pixels is removed.</p></div></div>
<div class="table-wrap"><table class="table"><thead><tr><th>Target</th><th>Valid pixels removed</th><th>Object-F baseline → ProxFill</th><th>Boundary-F baseline → ProxFill</th></tr></thead><tbody><tr><td><strong>OSD · 111 frames</strong></td><td>20.02%</td><td>82.29 → 88.76</td><td>60.23 → 73.44</td></tr><tr><td><strong>OCID · 200 held-out frames</strong></td><td>20.02%</td><td>88.16 → 90.55</td><td>73.10 → 80.15</td></tr></tbody></table></div></div></section>
<section class="section"><div class="wrap split"><div><div class="eyebrow">Spatial correspondence</div><h2>Local assignment is part of the effect.</h2><p>With the filled pixel set and complete XYZ multiset fixed, local assignment gives <strong>88.51 Object-F</strong> versus <strong>54.60</strong> after shuffling under the OSD 20% condition with filtering disabled. This is a mechanistic control for local image–geometry correspondence.</p></div><div class="card"><div class="metric">7,346</div><div class="metric-label">paired rows in the viewer</div><div class="metric-note">Stored records for inspecting gains and failure cases</div><p><a href="results-viewer.html">Open the offline viewer →</a></p></div></div></section>
<section class="section"><div class="wrap"><div class="eyebrow">Interpretation</div><h2>Useful evidence with a bounded claim.</h2><p class="quote">The results support an input-handling confound within the evaluated frozen pipelines. They do not rank architectures by encoding alone, and they do not establish robustness for sensors, materials, resolutions, or downstream consumers outside the tested conditions.</p><div class="actions"><a class="button primary" href="{ARXIV}">Read all tables in the paper ↗</a><a class="button" href="method.html#limitations">Review limitations</a></div></div></section>
"""
(SITE/"results.html").write_text(results+foot(),encoding="utf-8")

citation = head("Citation and resources | ProxFill", "Canonical citation, source code, paper, interactive demo, and reproducibility resources for ProxFill.", "citation.html", article_schema) + f"""
<section class="wrap page-head"><div class="breadcrumbs"><a href="index.html">ProxFill</a> / Citation</div><div class="eyebrow">Reproducibility</div><h1>Use the canonical record.</h1><p>For the paper, cite the public arXiv record below. The repository also contains CITATION.cff, evidence records, tests, and an offline paired viewer.</p></section>
<section class="section"><div class="wrap split"><div><div class="eyebrow">Paper</div><h2>Invalid Depth Is Not Missing Depth</h2><p><strong>{AUTHORS}</strong></p><p><strong>Accepted at ICLR 2027.</strong> The arXiv record explicitly lists the acceptance status. The canonical public identifier is arXiv:2612.37311.</p><div class="actions"><a class="button primary" href="{ARXIV}">arXiv abstract</a><a class="button" href="{PDF}">PDF</a><a class="button" href="{OPENREVIEW}">OpenReview</a></div></div><div class="card"><div class="kicker">Repository</div><p><a href="{REPO}">{REPO}</a></p><p>Training-free local XYZ copying for RGB-D instance segmentation, with a CPU reference implementation and stored evidence.</p><p><a href="{REPO}/blob/main/CITATION.cff">CITATION.cff ↗</a> · <a href="{REPO}/blob/main/NOTICE.md">provenance and terms ↗</a></p></div></div></section>
<section class="section"><div class="wrap"><div class="eyebrow">BibTeX</div><pre><code>@inproceedings{{xiao2027invalid,
  title         = {{Invalid Depth Is Not Missing Depth}},
  author        = {{Xiao, Yucheng and Zhang, Tinghe and Xiang, Haojia and
                   Chen, Shilei and Li, Jiaxing and Chen, Jiaheng}},
  booktitle     = {{The Fifteenth International Conference on Learning Representations}},
  year          = {{2027}},
  eprint        = {{2612.37311}},
  archivePrefix = {{arXiv}},
  primaryClass  = {{cs.CV}},
  url           = {{{ARXIV}}}
}}</code></pre></div></section>
<section class="section"><div class="wrap"><div class="eyebrow">Reproduction entry points</div><div class="site-map"><a href="{REPO}/blob/main/README.md#quick-start"><strong>Quick start</strong><span>Install the package and run the CPU example.</span></a><a href="{REPO}/blob/main/reproduce.py"><strong>Offline audit</strong><span>Rebuild stored numerical records and verify hashes.</span></a><a href="{REPO}/blob/main/docs/README.zh-CN.md"><strong>中文说明</strong><span>Chinese reproduction guide and links.</span></a><a href="demo.html"><strong>Browser demo</strong><span>Replay the selected Figure 3 window without a model download.</span></a></div></div></section>
"""
(SITE/"citation.html").write_text(citation+foot(),encoding="utf-8")

faq = head("FAQ | ProxFill", "Frequently asked questions about ProxFill, RGB-D invalid-depth handling, the corruption protocol, and transfer conditions.", "faq.html", article_schema) + f"""
<section class="wrap page-head"><div class="breadcrumbs"><a href="index.html">ProxFill</a> / FAQ</div><div class="eyebrow">Reader guide</div><h1>Questions the paper answers.</h1><p>Short answers with links to the full paper and repository evidence.</p></section>
<section class="section faq"><div class="wrap">
<details open><summary>What is ProxFill?</summary><p>ProxFill is a training-free post-acquisition operation that copies a nearby valid XYZ triplet into an invalid pixel when the donor lies within a distance gate. It does not modify model weights.</p></details>
<details><summary>Does ProxFill reconstruct the missing physical measurement?</summary><p>No. It changes the representation supplied to the downstream model. Sensor-native calibration or confidence screening can precede it. The paper states this distinction explicitly.</p></details>
<details><summary>What does the corruption protocol model?</summary><p>It models observed connected hole shapes and spatial placement statistics. It does not claim to capture every material-dependent failure, including transparent or specular surfaces.</p></details>
<details><summary>Why does image resolution matter?</summary><p>The gate is measured in pixels, so its physical footprint changes with resolution, focal length, and range. The HouseCat6D controls show partial recovery after scaling the gate.</p></details>
<details><summary>Can I use ProxFill with any RGB-D model?</summary><p>The strongest claim is within pipelines whose input representation is affected by invalid XYZ. Models with explicit validity handling or different geometric representations need separate evaluation.</p></details>
<details><summary>Where are the data and model weights?</summary><p>The repository does not redistribute benchmark archives or third-party weights. It contains the CPU reference implementation, stored records, audit scripts, and links to upstream sources.</p></details>\n<details><summary>Is ProxFill a 3D reconstruction or depth-completion model?</summary><p>No. It is a post-acquisition representation intervention for a frozen segmentation pipeline. The site uses 3D perception and reconstruction as related context, while the measured task is unseen-object instance segmentation.</p></details>
</div></section>
"""
(SITE/"faq.html").write_text(faq+foot(),encoding="utf-8")

glossary_schema = {
    "@context": "https://schema.org",
    "@type": "DefinedTermSet",
    "@id": BASE + "glossary.html",
    "name": "ProxFill terminology and scope",
    "description": "A controlled vocabulary for invalid RGB-D depth, organized XYZ point clouds, missing-depth robustness, and unseen-object instance segmentation.",
    "url": BASE + "glossary.html",
    "inLanguage": ["en", "zh-CN"],
    "isPartOf": {"@id": ARXIV},
    "hasDefinedTerm": [{"@type": "DefinedTerm", "name": term, "inDefinedTermSet": BASE + "glossary.html"} for term in KEYWORDS]
}
glossary = head("Glossary | ProxFill RGB-D depth terminology", "Terminology and scope for invalid RGB-D depth, organized XYZ point clouds, missing-depth robustness, and unseen-object instance segmentation.", "glossary.html", glossary_schema) + f"""
<section class="wrap page-head"><div class="breadcrumbs"><a href="index.html">ProxFill</a> / Glossary</div><div class="eyebrow">Terminology and scope</div><h1>Search the paper by the concepts it evaluates.</h1><p>This page maps common descriptions of the same technical problem to the terminology used in <em>Invalid Depth Is Not Missing Depth</em>. It is a reader guide for RGB-D perception, organized point-cloud input handling, and frozen-pipeline robustness.</p></section>
<section class="section"><div class="wrap split"><div><div class="eyebrow">Core problem</div><h2>Invalid depth is an input representation.</h2><p>RGB-D loaders may represent a missing depth return as a zero XYZ triplet, a camera-origin sentinel, a zero-depth point, or an invalid organized point-cloud entry. These phrases refer to the encoding issue studied by the paper. The measured task is unseen-object instance segmentation with RGB-D inputs.</p></div><div class="card"><div class="kicker">Canonical identifiers</div><p><strong>Paper</strong> · <a href="{ARXIV}">arXiv:2612.37311</a></p><p><strong>Method</strong> · ProxFill, a training-free post-acquisition local XYZ intervention</p><p><strong>Venue</strong> · ICLR 2027</p></div></div></section>
<section class="section"><div class="wrap"><div class="eyebrow">Related expressions</div><h2>Use the precise phrase for the intended question.</h2><div class="grid"><article class="card"><div class="kicker">Input representation</div><p>invalid depth encoding · missing depth · depth holes · zero XYZ · XYZ=(0,0,0) · camera-origin sentinel · organized XYZ · organized point cloud · depth map to XYZ · point-cloud input representation</p></article><article class="card"><div class="kicker">Operation</div><p>local XYZ support · nearest valid pixel · distance-gated filling · post-acquisition processing · training-free depth handling · measured-support preservation · frozen checkpoint intervention</p></article><article class="card"><div class="kicker">Evaluation</div><p>missing-depth robustness · structured missingness · sensor-corruption protocol · robustness benchmarking · image-geometry correspondence · resolution-aware gate · Object-F · Boundary-F</p></article><article class="card"><div class="kicker">Sensors and context</div><p>RGB-D perception · active stereo · structured light · time-of-flight (ToF) · LiDAR range image · depth sensing · 3D vision · 3D reconstruction input</p></article><article class="card"><div class="kicker">Tasks and systems</div><p>unseen object segmentation · RGB-D instance segmentation · frozen RGB-D model · UCN · MSMFormer · OSD · OCID · HouseCat6D · ClearGrasp</p></article><article class="card"><div class="kicker">中文检索词</div><p>无效深度编码 · 缺失深度 · 零 XYZ · 相机原点哨兵值 · 有序点云 · 深度空洞 · 最近有效像素 · 距离门控填充 · RGB-D 感知 · 深度鲁棒性 · 传感器缺失区域 · 三维重建输入</p></article></div></div></section>
<section class="section"><div class="wrap"><div class="eyebrow">Boundaries</div><h2>What these terms do not imply.</h2><p class="quote">ProxFill is not a learned depth-completion model, raw ToF reconstruction system, LiDAR completion network, or universal 3D surface-reconstruction method. The paper studies how a frozen downstream model receives invalid organized XYZ and scopes its robustness claims to the evaluated pipelines, resolutions, materials, and missingness regimes.</p><div class="actions"><a class="button primary" href="method.html">Read method and limitations</a><a class="button" href="results.html">Inspect frozen-pipeline controls</a><a class="button" href="citation.html">Get the canonical citation</a></div></div></section>
"""
(SITE / "glossary.html").write_text(glossary + foot(), encoding="utf-8")

# Keep the existing interactive Figure 3 page as a self-contained second entry point.
demo_src = ROOT / "docs" / "index.html"
demo = SITE / "demo.html"
demo_text = demo_src.read_text(encoding="utf-8")
demo_text = demo_text.replace(
    '<title>ProxFill | Explore one real RGB-D frame</title>',
    '<title>Interactive RGB-D demo | ProxFill</title>\n'
    '<meta name="description" content="Interactive replay of ProxFill Figure 3: choose a pixel, vary the distance gate, and inspect the nearest measured XYZ donor.">\n'
    f'<link rel="canonical" href="{BASE}demo.html">\n'
    f'<meta property="og:image" content="{BASE}assets/method.png">'
)
demo.write_text(demo_text, encoding="utf-8")
viewer_src = ROOT / "docs" / "results.html"
viewer_text = viewer_src.read_text(encoding="utf-8")
viewer_text = re.sub(
    r'<title>[^<]+</title>',
    '<title>Paired frame results | ProxFill</title>\n'
    '<meta name="description" content="Offline paired frame viewer for ProxFill frozen-pipeline comparisons and RGB-D missing-depth robustness records.">\n'
    f'<meta name="author" content="{AUTHORS}">\n'
    '<meta name="keywords" content="RGB-D, invalid depth, missing-depth robustness, frozen pipeline, ProxFill, ICLR 2027">\n'
    f'<link rel="canonical" href="{BASE}results-viewer.html">',
    viewer_text,
    count=1,
)
viewer_text = viewer_text.replace(
    '<div class="tag">PROXFILL &nbsp; / &nbsp; PAIRED SCORES</div>',
    '<div class="tag">PROXFILL &nbsp; / &nbsp; PAIRED SCORES &nbsp; / &nbsp; ICLR 2027 ACCEPTED</div>',
    1,
)
(SITE / "results-viewer.html").write_text(viewer_text, encoding="utf-8")
sitemap_urls = ["index.html", "method.html", "results.html", "learn.html", "demo.html", "results-viewer.html", "citation.html", "faq.html", "glossary.html"]
sitemap = ["<?xml version=\"1.0\" encoding=\"UTF-8\"?>", '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for page in sitemap_urls:
    priority = "1.0" if page == "index.html" else ("0.9" if page in {"method.html", "results.html", "glossary.html"} else "0.8")
    suffix = "" if page == "index.html" else page
    sitemap.append(f"  <url><loc>{BASE}{suffix}</loc><lastmod>2026-12-27</lastmod><priority>{priority}</priority></url>")
sitemap.append("</urlset>")
(SITE / "sitemap.xml").write_text("\n".join(sitemap) + "\n", encoding="utf-8")
print("Wrote", len(list(SITE.glob("*.html"))), "HTML pages")

