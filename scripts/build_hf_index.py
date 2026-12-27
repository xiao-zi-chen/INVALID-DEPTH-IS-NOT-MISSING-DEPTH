"""Build the single-file Hugging Face Space landing page from the Pages source."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
source = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
hf = source
hf = hf.replace("<title>ProxFill | Invalid Depth Is Not Missing Depth</title>",
                "<title>ProxFill | Invalid Depth Is Not Missing Depth | ICLR 2027</title>")
hf = hf.replace('href="https://xiao-zi-chen.github.io/INVALID-DEPTH-IS-NOT-MISSING-DEPTH/"',
                'href="https://x1a0ch3n-proxfill-rgbd-paper.hf.space/"', 1)
hf = hf.replace('href="assets/site.css?v=20261227b"', 'href="site.css?v=20261227b"')
hf = re.sub(r'(src|href)="assets/([^"#]+)"', r'\1="\2"', hf)
for page in ("method.html", "results.html", "learn.html", "demo.html", "citation.html", "faq.html", "results-viewer.html", "glossary.html"):
    hf = hf.replace(f'href="{page}', f'href="https://xiao-zi-chen.github.io/INVALID-DEPTH-IS-NOT-MISSING-DEPTH/{page}')

paper_dock = '''
<section class="paper-dock" aria-label="Paper package"><div class="wrap"><div class="paper-dock-inner"><div><div class="eyebrow">Paper package</div><h2>Read the work in one click.</h2><p>The Space keeps the English arXiv PDF and Chinese preprint beside the interactive case video, while the public arXiv record remains the canonical citation.</p></div><div class="paper-dock-links"><a class="button primary" href="ProxFill-arXiv.pdf">English PDF ↗</a><a class="button" href="ProxFill-ZH.pdf">中文预稿 ↗</a><a class="button" href="https://arxiv.org/abs/2612.37311">arXiv record ↗</a></div></div></div></section>
'''
hf = hf.replace('</section>\n\n<section class="section"><div class="wrap">\n<div class="section-header"><div><div class="eyebrow">Concrete case video',
                '</section>\n' + paper_dock + '\n<section class="section"><div class="wrap">\n<div class="section-header"><div><div class="eyebrow">Concrete case video', 1)
needle = '<a class="button primary" href="https://arxiv.org/abs/2612.37311">Read the paper ↗</a>'
hf = hf.replace(needle, needle + '<a class="button" href="ProxFill-arXiv.pdf">Download PDF ↗</a><a class="button" href="ProxFill-ZH.pdf">中文预稿 ↗</a>', 1)
hf = hf.replace('<meta property="og:url" content="https://xiao-zi-chen.github.io/INVALID-DEPTH-IS-NOT-MISSING-DEPTH/">',
                '<meta property="og:url" content="https://x1a0ch3n-proxfill-rgbd-paper.hf.space/">')
hf = hf.replace('<link rel="canonical" href="https://xiao-zi-chen.github.io/INVALID-DEPTH-IS-NOT-MISSING-DEPTH/">',
                '<link rel="canonical" href="https://x1a0ch3n-proxfill-rgbd-paper.hf.space/">')
(ROOT / "huggingface-space" / "index.html").write_text(hf, encoding="utf-8")

css = (ROOT / "site" / "assets" / "site.css").read_text(encoding="utf-8")
if ".paper-dock" not in css:
    css += '''\n\n.paper-dock{padding:0 0 26px}.paper-dock-inner{display:flex;align-items:center;justify-content:space-between;gap:24px;padding:24px 30px;border:1px solid var(--line);border-radius:22px;background:#eef6f3}.paper-dock-inner h2{margin:4px 0 6px;font-size:clamp(1.35rem,2.4vw,2rem)}.paper-dock-inner p{margin:0;color:var(--muted);max-width:670px}.paper-dock-links{display:flex;flex-wrap:wrap;gap:10px;justify-content:flex-end}@media(max-width:760px){.paper-dock-inner{display:block}.paper-dock-links{justify-content:flex-start;margin-top:16px}}\n'''
(ROOT / "huggingface-space" / "site.css").write_text(css, encoding="utf-8")
print("wrote HF index and stylesheet")
