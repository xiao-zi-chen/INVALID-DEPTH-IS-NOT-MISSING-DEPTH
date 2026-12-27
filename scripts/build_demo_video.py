from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import subprocess, shutil, json, re

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "site" / "assets"
FRAMES = ASSETS / "_frames"
FRAMES.mkdir(parents=True, exist_ok=True)
for old in FRAMES.glob("*.png"):
    old.unlink()

W, H, FPS = 1280, 720, 30
BG = (8, 22, 30)
PANEL = (16, 46, 58)
INK = (240, 248, 247)
MUTED = (167, 190, 195)
TEAL = (58, 210, 177)
ORANGE = (242, 142, 70)
PURPLE = (169, 96, 145)
GREY = (76, 102, 113)
FONT = r"C:\Windows\Fonts\segoeui.ttf"
BOLD = r"C:\Windows\Fonts\segoeuib.ttf"

def font(path, size):
    return ImageFont.truetype(path, size)

def center(draw, text, y, f, fill=INK):
    box = draw.textbbox((0, 0), text, font=f)
    draw.text(((W - box[2] + box[0]) / 2, y), text, font=f, fill=fill)

def wrap(draw, text, f, width):
    lines, line = [], ""
    for word in text.split():
        trial = (line + " " + word).strip()
        if draw.textbbox((0, 0), trial, font=f)[2] <= width:
            line = trial
        else:
            if line:
                lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines

sample_text = re.search(
    r'<script id="sample" type="application/json">(.*?)</script>',
    (ROOT / "docs" / "index.html").read_text(encoding="utf-8"),
    re.S,
).group(1)
sample = json.loads(sample_text)
PX, PY = sample["x"], sample["y"]
P = (17, 9)
R = (20, 9)

def sample_cell(x, y):
    return sample["rows"][y][x]

def donor_xy(cell):
    if not cell:
        return None
    u, v = map(int, cell[1].split(","))
    return u - PX, v - PY

def draw_grid(draw, x0, y0, cell_size, gate):
    for yy, row in enumerate(sample["rows"]):
        for xx, value in enumerate(row):
            if not value:
                color = GREY
            elif gate == 0:
                color = ORANGE
            elif value[0] <= gate:
                color = TEAL
            else:
                color = PURPLE
            draw.rounded_rectangle(
                (x0 + xx * cell_size + 1, y0 + yy * cell_size + 1,
                 x0 + (xx + 1) * cell_size - 2, y0 + (yy + 1) * cell_size - 2),
                radius=2, fill=color,
            )

def line_to_donor(draw, x0, y0, cell_size, target, gate, color=INK):
    cell = sample_cell(*target)
    if not cell:
        return
    donor = donor_xy(cell)
    if donor is None:
        return
    tx = x0 + (target[0] + .5) * cell_size
    ty = y0 + (target[1] + .5) * cell_size
    dx = x0 + (donor[0] + .5) * cell_size
    dy = y0 + (donor[1] + .5) * cell_size
    inside = cell[0] <= gate
    draw.line((tx, ty, dx, dy), fill=(255, 222, 139), width=3)
    if not inside:
        draw.line((tx, ty, dx, dy), fill=(255, 222, 139), width=3)
    draw.ellipse((tx - 8, ty - 8, tx + 8, ty + 8), outline=INK, width=3)
    if 0 <= donor[0] < sample["w"] and 0 <= donor[1] < sample["h"]:
        draw.rectangle((dx - 7, dy - 7, dx + 7, dy + 7), outline=(255, 222, 139), width=3)

def case_frame(gate, title, subtitle):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((48, 38, 1232, 682), radius=24, fill=PANEL, outline=(42, 89, 98), width=2)
    d.text((78, 68), title, font=font(BOLD, 32), fill=INK)
    d.text((78, 112), subtitle, font=font(FONT, 20), fill=MUTED)
    x0, y0, cs = 82, 188, 24
    draw_grid(d, x0, y0, cs, gate)
    line_to_donor(d, x0, y0, cs, P, gate)
    line_to_donor(d, x0, y0, cs, R, gate)
    for target, label in [(P, "p"), (R, "r")]:
        tx = x0 + (target[0] + .5) * cs
        ty = y0 + (target[1] + .5) * cs
        d.ellipse((tx - 9, ty - 9, tx + 9, ty + 9), outline=INK, width=3)
        d.text((tx + 11, ty - 28), label, font=font(BOLD, 21), fill=INK)
    d.text((82, 664), "Actual OSD learn21 window · 41 × 19 pixels · measured support stays fixed", font=font(FONT, 16), fill=MUTED)

    panel_x = 700
    d.rounded_rectangle((panel_x, 180, 1188, 570), radius=16, fill=(9, 28, 37), outline=(42, 89, 98), width=2)
    d.text((panel_x + 28, 210), f"Distance gate  τ = {gate} px", font=font(BOLD, 29), fill=TEAL if gate else ORANGE)
    d.text((panel_x + 28, 264), "Two selected targets", font=font(BOLD, 21), fill=INK)
    pc = sample_cell(*P)
    rc = sample_cell(*R)
    p_dist = pc[0] if pc else 0
    r_dist = rc[0] if rc else 0
    p_xyz = sample["donors"][pc[1]] if pc else None
    r_xyz = sample["donors"][rc[1]] if rc else None
    d.text((panel_x + 28, 310), f"p = ({PX + P[0]}, {PY + P[1]})", font=font(BOLD, 21), fill=TEAL)
    d.text((panel_x + 28, 344), f"d(p,q) = {p_dist:.2f} px  {'COPY' if p_dist <= gate else 'ZERO'}", font=font(FONT, 19), fill=INK)
    d.text((panel_x + 28, 378), f"r = ({PX + R[0]}, {PY + R[1]})", font=font(BOLD, 21), fill=PURPLE if r_dist > gate else TEAL)
    d.text((panel_x + 28, 412), f"d(r,q) = {r_dist:.2f} px  {'COPY' if r_dist <= gate else 'ZERO'}", font=font(FONT, 19), fill=INK)
    d.line((panel_x + 28, 448, 1158, 448), fill=(42, 89, 98), width=1)
    if gate and p_xyz and p_dist <= gate:
        d.text((panel_x + 28, 470), "Copied donor XYZ at p", font=font(BOLD, 18), fill=TEAL)
        d.text((panel_x + 28, 503), "(" + ", ".join(f"{v:.3f}" for v in p_xyz) + ") m", font=font(FONT, 18), fill=INK)
    else:
        d.text((panel_x + 28, 470), "Zero encoding at selected targets", font=font(BOLD, 18), fill=ORANGE)
        d.text((panel_x + 28, 503), "XYZ = (0, 0, 0) m", font=font(FONT, 18), fill=INK)
    d.text((panel_x + 28, 542), "The donor is never a newly filled pixel.", font=font(FONT, 17), fill=MUTED)
    return im

def title_frame():
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((72, 58, 1208, 662), radius=28, fill=PANEL, outline=(42, 89, 98), width=2)
    center(d, "ProxFill", 105, font(BOLD, 94), TEAL)
    center(d, "Invalid Depth Is Not Missing Depth", 220, font(BOLD, 39), INK)
    center(d, "A concrete RGB-D case demo with a frozen segmentation pipeline", 302, font(FONT, 25), MUTED)
    d.line((218, 408, 1062, 408), fill=(42, 89, 98), width=2)
    center(d, "ICLR 2027 ACCEPTED  ·  arXiv:2612.37311", 446, font(BOLD, 26), INK)
    center(d, "Yucheng Xiao · Tinghe Zhang · Haojia Xiang · Shilei Chen · Jiaxing Li · Jiaheng Chen", 500, font(FONT, 20), MUTED)
    center(d, "RGB-D  ·  organized XYZ  ·  unseen object instance segmentation", 558, font(FONT, 19), TEAL)
    return im

def qualitative_frame():
    im = Image.new("RGB", (W, H), (248, 250, 250))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 82), fill=BG)
    d.text((58, 23), "Same OSD frames · same frozen UCN · different invalid-depth handling", font=font(BOLD, 28), fill=INK)
    img = Image.open(ASSETS / "example.png").convert("RGB")
    scale = min(1180 / img.width, 600 / img.height)
    img = img.resize((round(img.width * scale), round(img.height * scale)), Image.Resampling.LANCZOS)
    x, y = (W - img.width) // 2, 96 + (600 - img.height) // 2
    im.paste(img, (x, y))
    d.rectangle((x - 3, y - 3, x + img.width + 3, y + img.height + 3), outline=ORANGE, width=3)
    return im

def results_frame():
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    center(d, "What the case means for the frozen model", 80, font(BOLD, 38), INK)
    center(d, "OSD · 20.13% achieved removal · original validity filter on", 136, font(FONT, 22), MUTED)
    cards = [
        ("+17.61", "Object-F points", "zero input → ProxFill", TEAL),
        ("+25.39", "Boundary-F points", "zero input → ProxFill", ORANGE),
        ("88.69", "Object-F", "missingness + donor noise", TEAL),
    ]
    for x, (big, label, note, color) in zip((85, 440, 795), cards):
        d.rounded_rectangle((x, 230, x + 300, 500), radius=18, fill=PANEL, outline=(42, 89, 98), width=2)
        d.text((x + 28, 270), big, font=font(BOLD, 62), fill=color)
        d.text((x + 28, 352), label, font=font(BOLD, 22), fill=INK)
        for i, line in enumerate(wrap(d, note, font(FONT, 18), 240)):
            d.text((x + 28, 414 + i * 27), line, font=font(FONT, 18), fill=MUTED)
    center(d, "The numbers are reported within the evaluated frozen pipelines and corruption settings.", 574, font(FONT, 20), MUTED)
    return im

def end_frame():
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    center(d, "Inspect the full evidence", 132, font(BOLD, 52), INK)
    center(d, "arXiv:2612.37311  ·  project site  ·  interactive demo  ·  code", 234, font(FONT, 26), TEAL)
    center(d, "Invalid depth is not a measurement of zero.", 330, font(FONT, 24), MUTED)
    d.rounded_rectangle((326, 420, 954, 514), radius=16, fill=PANEL, outline=(42, 89, 98), width=2)
    center(d, "xiao-zi-chen.github.io", 448, font(BOLD, 27), INK)
    center(d, "Try the teaching demo and follow the donor line.", 582, font(FONT, 21), MUTED)
    return im

timeline = []

def hold(image, seconds):
    timeline.extend([image] * round(seconds * FPS))


# Keep the concrete case readable while showing the gate changing on the same
# measured support. This is a short teaching video, rather than a slide deck.
hold(title_frame(), 2.0)
hold(case_frame(0, "Case 1 · Zero encoding", "The selected missing pixels are represented at the camera origin."), 2.5)
for gate in (2, 4, 6, 8):
    hold(case_frame(gate, f"Gate sweep · τ = {gate} px", "The same measured support is reused as the distance gate expands."), 0.5)
hold(case_frame(8, "Case 2 · ProxFill at τ = 8 px", "A nearby measured donor is copied at p; r stays outside the gate."), 2.5)
hold(qualitative_frame(), 3.0)
hold(results_frame(), 2.5)
hold(end_frame(), 2.0)

for i, im in enumerate(timeline):
    im.save(FRAMES / f"frame_{i:04d}.png")
case_frame(8, "Case 2 · ProxFill at τ = 8 px", "A nearby measured donor is copied at p; r stays outside the gate.").save(ASSETS / "proxfill-demo-poster.png")
ffmpeg = shutil.which("ffmpeg")
if not ffmpeg:
    raise SystemExit("ffmpeg was not found")
out = ASSETS / "proxfill-demo.mp4"
if out.exists():
    out.unlink()
subprocess.run([
    ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
    "-framerate", str(FPS), "-i", str(FRAMES / "frame_%04d.png"),
    "-c:v", "libx264", "-preset", "medium",
    "-crf", "22", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
    str(out),
], check=True)
(ASSETS / "proxfill-demo.vtt").write_text("""WEBVTT

00:00.000 --> 00:02.000
ProxFill: Invalid Depth Is Not Missing Depth. Accepted at ICLR 2027.

00:02.000 --> 00:04.500
Case 1 uses an actual OSD learn21 window. Missing targets receive the zero XYZ sentinel.

00:04.500 --> 00:06.500
The distance gate expands from 2 to 8 pixels on the same measured support.

00:06.500 --> 00:09.000
At tau equals 8 pixels, the measured donor for p is copied. The farther target r remains outside the gate.

00:09.000 --> 00:12.000
The same OSD frames show a qualitative difference between published handling and ProxFill in frozen UCN.

00:12.000 --> 00:14.500
The reported gains are within the evaluated frozen pipeline and corruption conditions.

00:14.500 --> 00:16.500
Read the paper and use the interactive teaching demo to inspect the donor decision.
""", encoding="utf-8")
for old in FRAMES.glob("*.png"):
    old.unlink()
FRAMES.rmdir()
print(out, out.stat().st_size)
