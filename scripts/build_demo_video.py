from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import subprocess, shutil

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "site" / "assets"
FRAMES = ASSETS / "_frames"
FRAMES.mkdir(parents=True, exist_ok=True)
for old in FRAMES.glob("*.png"):
    old.unlink()
W, H, FPS = 1280, 720, 30
BG = (10, 27, 36)
INK = (235, 244, 246)
MUTED = (167, 190, 195)
TEAL = (58, 210, 177)
ORANGE = (242, 142, 70)
FONT = r"C:\Windows\Fonts\segoeui.ttf"
BOLD = r"C:\Windows\Fonts\segoeuib.ttf"

def font(path, size):
    return ImageFont.truetype(path, size)

def centered(draw, text, y, f, fill=INK):
    box = draw.textbbox((0, 0), text, font=f)
    draw.text(((W - (box[2] - box[0])) / 2, y), text, font=f, fill=fill)

def wrap(draw, text, f, max_width):
    out, line = [], ""
    for word in text.split():
        candidate = (line + " " + word).strip()
        if draw.textbbox((0, 0), candidate, font=f)[2] <= max_width:
            line = candidate
        else:
            if line:
                out.append(line)
            line = word
    if line:
        out.append(line)
    return out

def title_frame():
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((72, 62, 1208, 658), radius=28, fill=(17, 47, 59), outline=(43, 95, 102), width=2)
    centered(d, "ProxFill", 130, font(BOLD, 92), TEAL)
    centered(d, "Invalid Depth Is Not Missing Depth", 248, font(BOLD, 40), INK)
    centered(d, "A training-free input intervention for RGB-D unseen object instance segmentation", 326, font(FONT, 24), MUTED)
    d.line((216, 430, 1064, 430), fill=(43, 95, 102), width=2)
    centered(d, "ICLR 2027  ·  arXiv:2612.37311", 468, font(BOLD, 25), INK)
    centered(d, "Yucheng Xiao · Tinghe Zhang · Haojia Xiang · Shilei Chen · Jiaxing Li · Jiaheng Chen", 516, font(FONT, 20), MUTED)
    return im

def image_frame(src, label, accent=TEAL):
    im = Image.new("RGB", (W, H), (248, 250, 250))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 82), fill=BG)
    d.text((58, 23), label, font=font(BOLD, 30), fill=INK)
    d.text((W - 378, 28), "ProxFill  ·  frozen checkpoint", font=font(FONT, 18), fill=MUTED)
    img = Image.open(src).convert("RGB")
    maxw, maxh = 1180, 600
    scale = min(maxw / img.width, maxh / img.height)
    img = img.resize((round(img.width * scale), round(img.height * scale)), Image.Resampling.LANCZOS)
    x, y = (W - img.width) // 2, 96 + (maxh - img.height) // 2
    im.paste(img, (x, y))
    d.rectangle((x - 3, y - 3, x + img.width + 3, y + img.height + 3), outline=accent, width=3)
    return im

def metrics_frame():
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    centered(d, "What changes when missing XYZ is represented locally?", 72, font(BOLD, 38), INK)
    centered(d, "Same RGB image · same frozen model · only invalid-depth handling changes", 126, font(FONT, 22), MUTED)
    cards = [
        ("17.61", "Object-F points", "OSD · 20.13% achieved removal", TEAL),
        ("25.39", "Boundary-F points", "OSD · 20.13% achieved removal", ORANGE),
        ("88.69", "Object-F", "OSD · missingness + donor noise", TEAL),
    ]
    for x, (big, lab, sub, col) in zip((85, 440, 795), cards):
        d.rounded_rectangle((x, 230, x + 300, 500), radius=18, fill=(17, 47, 59), outline=(43, 95, 102), width=2)
        d.text((x + 28, 270), big, font=font(BOLD, 63), fill=col)
        d.text((x + 28, 354), lab, font=font(BOLD, 23), fill=INK)
        for i, line in enumerate(wrap(d, sub, font(FONT, 18), 240)):
            d.text((x + 28, 414 + i * 27), line, font=font(FONT, 18), fill=MUTED)
    centered(d, "The intervention preserves measured XYZ and copies only from a nearby valid donor.", 574, font(FONT, 21), MUTED)
    return im

def end_frame():
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    centered(d, "Explore the evidence", 142, font(BOLD, 52), INK)
    centered(d, "arXiv:2612.37311  ·  github.com/xiao-zi-chen/ProxFill", 236, font(FONT, 27), TEAL)
    centered(d, "Interactive demo · paired results viewer · reproducibility scripts", 304, font(FONT, 24), MUTED)
    d.rounded_rectangle((344, 418, 936, 512), radius=16, fill=(17, 47, 59), outline=(43, 95, 102), width=2)
    centered(d, "proxfill.github.io", 446, font(BOLD, 27), INK)
    centered(d, "Invalid depth is not a measurement of zero.", 580, font(FONT, 22), MUTED)
    return im

frames = [
    title_frame(),
    image_frame(ASSETS / "method.png", "1  ·  Representation and local XYZ assignment"),
    image_frame(ASSETS / "example.png", "2  ·  Qualitative frozen-UCN comparison", ORANGE),
    metrics_frame(),
    end_frame(),
]
for i, im in enumerate(frames):
    im.save(FRAMES / f"frame_{i:03d}.png")
frames[2].save(ASSETS / "proxfill-demo-poster.png")
ffmpeg = shutil.which("ffmpeg")
if not ffmpeg:
    raise SystemExit("ffmpeg was not found")
out = ASSETS / "proxfill-demo.mp4"
if out.exists():
    out.unlink()
cmd = [
    ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
    "-framerate", str(FPS), "-i", str(FRAMES / "frame_%03d.png"),
    "-vf", "format=yuv420p", "-c:v", "libx264", "-preset", "medium",
    "-crf", "23", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out),
]
subprocess.run(cmd, check=True)
(ASSETS / "proxfill-demo.vtt").write_text("""WEBVTT

00:00.000 --> 00:02.500
ProxFill: Invalid Depth Is Not Missing Depth. ICLR 2027.

00:02.500 --> 00:05.500
The method keeps measured XYZ values and fills an invalid pixel only from a nearby valid donor.

00:05.500 --> 00:08.500
The same frozen checkpoint receives the original zero encoding or the local XYZ assignment.

00:08.500 --> 00:11.000
The reported gains are within the evaluated frozen pipelines and corruption settings.

00:11.000 --> 00:13.500
Read the paper, run the interactive demo, and inspect the paired records.
""", encoding="utf-8")
for old in FRAMES.glob("*.png"):
    old.unlink()
FRAMES.rmdir()
print(out, out.stat().st_size)
