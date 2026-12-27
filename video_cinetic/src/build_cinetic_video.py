"""Build the ProxFill Cinetic-style launch film from real paper assets.

The cut is intentionally evidence-first. Every image comes from the ProxFill
release package, while motion, labels, and the short procedural sound bed are
editable here. The export is 1920x1080, 60 fps, H.264, AAC stereo.
"""
from __future__ import annotations

import math
import shutil
import struct
import subprocess
import wave
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "site" / "assets"
OUT_DIR = ROOT / "video_cinetic" / "out"
OUT_DIR.mkdir(parents=True, exist_ok=True)

W, H, FPS = 1920, 1080, 60
LIGHT = (247, 250, 248)
LIGHT2 = (238, 245, 242)
INK = (13, 34, 40)
MUTED = (83, 108, 112)
LINE = (200, 218, 214)
TEAL = (0, 132, 117)
TEAL_LIGHT = (78, 215, 184)
TEAL_PALE = (218, 242, 236)
ORANGE = (209, 102, 35)
ORANGE_PALE = (252, 232, 218)
NAVY = (8, 30, 39)
NAVY2 = (12, 44, 53)
WHITE = (250, 253, 252)

FONT = r"C:\Windows\Fonts\segoeui.ttf"
BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
if not Path(FONT).exists():
    FONT = r"C:\Windows\Fonts\arial.ttf"
    BOLD = r"C:\Windows\Fonts\arialbd.ttf"


def f(size: int, bold: bool = False):
    return ImageFont.truetype(BOLD if bold else FONT, size)


def clamp(x: float, a: float = 0.0, b: float = 1.0) -> float:
    return max(a, min(b, x))


def smooth(x: float) -> float:
    x = clamp(x)
    return x * x * (3.0 - 2.0 * x)


def spring(x: float) -> float:
    x = clamp(x)
    return 1.0 - math.exp(-7.5 * x) * math.cos(10.0 * x)


def lerp(a: float, b: float, p: float) -> float:
    return a + (b - a) * p


def text(d: ImageDraw.ImageDraw, xy, value: str, size: int, fill=INK, bold=False, anchor=None):
    d.text(xy, value, font=f(size, bold), fill=fill, anchor=anchor)


def rounded(d: ImageDraw.ImageDraw, box, radius=20, fill=WHITE, outline=None, width=1):
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def shadow_card(im: Image.Image, box, radius=24, fill=WHITE, outline=LINE):
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(im)
    # A crisp offset shadow keeps the paper-like depth while avoiding a full
    # canvas blur on every 60 fps frame.
    d.rounded_rectangle((x0 + 5, y0 + 8, x1 + 5, y1 + 8), radius=radius, fill=(215, 227, 223))
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=2)


def fit(im: Image.Image, max_w: int, max_h: int) -> Image.Image:
    scale = min(max_w / im.width, max_h / im.height)
    return im.resize((max(1, round(im.width * scale)), max(1, round(im.height * scale))), Image.Resampling.LANCZOS)


def cover(im: Image.Image, w: int, h: int) -> Image.Image:
    scale = max(w / im.width, h / im.height)
    out = im.resize((round(im.width * scale), round(im.height * scale)), Image.Resampling.LANCZOS)
    left = (out.width - w) // 2
    top = (out.height - h) // 2
    return out.crop((left, top, left + w, top + h))


def arrow(d, a, b, color=TEAL, width=5, head=18):
    d.line((*a, *b), fill=color, width=width)
    angle = math.atan2(b[1] - a[1], b[0] - a[0])
    for off in (2.65, -2.65):
        d.line((b[0], b[1], b[0] - head * math.cos(angle + off), b[1] - head * math.sin(angle + off)), fill=color, width=width)


def rule(d, x0, y, x1, color=LINE, width=2):
    d.line((x0, y, x1, y), fill=color, width=width)


def light_base() -> Image.Image:
    im = Image.new("RGB", (W, H), LIGHT)
    d = ImageDraw.Draw(im)
    for y in range(0, H, 8):
        shade = int(247 - 5 * y / H)
        d.line((0, y, W, y), fill=(shade, 250, 248), width=8)
    return im


def dark_base() -> Image.Image:
    im = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(im)
    for y in range(0, H, 8):
        shade = int(8 + 9 * y / H)
        d.line((0, y, W, y), fill=(shade, 30 + int(12 * y / H), 39 + int(12 * y / H)), width=8)
    return im


def topbar(d, section: str, progress: float, dark=False):
    fg = (198, 222, 219) if dark else MUTED
    line = (44, 86, 93) if dark else LINE
    accent = TEAL_LIGHT if dark else TEAL
    text(d, (76, 42), "PROXFILL  /  INVALID DEPTH IS NOT MISSING DEPTH", 16, fg, True)
    text(d, (1844, 42), "ICLR 2027 ACCEPTED", 16, accent, True, anchor="ra")
    rule(d, 76, 80, 1844, line, 2)
    d.line((76, 96, 76 + int(1768 * clamp(progress)), 96), fill=accent, width=4)
    text(d, (76, 1032), "arXiv:2612.37311  ·  OSD learn21  ·  frozen UCN  ·  organized XYZ", 14, fg)
    text(d, (1844, 1032), section, 14, accent, True, anchor="ra")


def panel_label(d, x, y, label, accent=TEAL):
    text(d, (x, y), label.upper(), 15, accent, True)


EXAMPLE = Image.open(ROOT / "docs" / "assets" / "example.png").convert("RGB")
METHOD = Image.open(ROOT / "docs" / "assets" / "method.png").convert("RGB")
GEO = Image.open(ROOT / "docs" / "assets" / "geometry-schematic.png").convert("RGB")


def ex_col(col: int, row: int = 0) -> Image.Image:
    cw = EXAMPLE.width // 5
    rh = EXAMPLE.height // 3
    return EXAMPLE.crop((col * cw, row * rh, (col + 1) * cw, (row + 1) * rh))


def image_frame(im, src: Image.Image, box, label: str, accent=TEAL, subtitle: str | None = None):
    x, y, w, h = box
    shadow_card(im, (x, y, x + w, y + h), radius=18)
    d = ImageDraw.Draw(im)
    text(d, (x + 22, y + 19), label, 17, accent, True)
    top = y + 55
    bottom = y + h - (38 if subtitle else 18)
    pic = cover(src, w - 34, bottom - top)
    im.paste(pic, (x + (w - pic.width) // 2, top), None)
    if subtitle:
        text(d, (x + 22, y + h - 27), subtitle, 13, MUTED)


def hook(local: float, duration: float) -> Image.Image:
    im = dark_base(); d = ImageDraw.Draw(im)
    topbar(d, "OPEN", local / duration, dark=True)
    p = smooth(local / 1.0)
    text(d, (94, 170), "Invalid depth", 78, WHITE, True)
    text(d, (94, 258), "is not missing depth.", 78, TEAL_LIGHT, True)
    text(d, (98, 382), "A real RGB-D input convention can change a frozen model's evidence.", 24, (200, 224, 221))
    text(d, (98, 450), "PROXFILL  ·  training-free  ·  post-acquisition", 17, TEAL_LIGHT, True)
    text(d, (98, 490), "arXiv:2612.37311", 18, (176, 204, 202), True)

    # A real paired view enters from the right. The orange invalid return is visible
    # before the camera-origin marker appears.
    card = (870, 140, 1810, 840)
    shadow_card(im, card, radius=28, fill=(18, 51, 60), outline=(59, 107, 110))
    x0, y0, x1, y1 = card
    text(d, (x0 + 38, y0 + 34), "OSD / learn21 / native depth", 16, (190, 220, 216), True)
    w, h = 390, 425
    x_left = int(950 + (1 - spring(clamp(local / 0.9))) * 220)
    x_right = int(1325 + (1 - spring(clamp((local - 0.15) / 0.9))) * 220)
    image_frame(im, ex_col(0), (x_left, 238, w, h), "RGB", TEAL_LIGHT, "recorded frame")
    image_frame(im, ex_col(1), (x_right, 238, w, h), "NO DEPTH RETURN", ORANGE, "invalid pixels")
    if local > 0.8:
        q = smooth((local - 0.8) / 0.7)
        # Camera-origin marker and the sentence complete the thought of the hook.
        cx, cy = 1448, 747
        d.ellipse((cx - 12, cy - 12, cx + 12, cy + 12), fill=ORANGE)
        d.line((cx, cy - 12, cx, cy - 72), fill=ORANGE, width=4)
        text(d, (cx + 24, cy - 83), "(0, 0, 0)", 21, ORANGE, True)
        text(d, (cx + 24, cy - 48), "camera origin", 16, (237, 195, 170))
        text(d, (950, 790), "The intervention starts after acquisition, before segmentation.", 17, (217, 232, 229))
    return im


def evidence(local: float, duration: float) -> Image.Image:
    im = light_base(); d = ImageDraw.Draw(im)
    topbar(d, "CASE", (3.6 + local) / TOTAL)
    text(d, (90, 142), "Same RGB. Different XYZ.", 50, INK, True)
    text(d, (92, 210), "The image, target frame and frozen checkpoint stay fixed.", 23, MUTED)
    text(d, (1844, 210), "ONE INPUT DECISION", 15, TEAL, True, anchor="ra")
    rule(d, 90, 250, 1830, LINE, 2)
    labels = [(0, "RGB", "measured frame", TEAL), (1, "NO DEPTH RETURN", "native holes", ORANGE), (3, "PUBLISHED", "merged output", MUTED), (4, "PROXFILL", "separated output", TEAL)]
    w, gap = 397, 28
    start = 90
    reveal = smooth(clamp(local / 1.25))
    for i, (col, label, sub, accent) in enumerate(labels):
        x = int(start + i * (w + gap) + (1 - reveal) * (3 - i) * 42)
        image_frame(im, ex_col(col, 0), (x, 330, w, 380), label, accent, sub)
    # A restrained handoff: the shared RGB line stays in place, while the input
    # representation changes underneath it.
    shadow_card(im, (90, 785, 1830, 930), radius=20, fill=(237, 246, 243), outline=LINE)
    d = ImageDraw.Draw(im)
    text(d, (130, 824), "SHARED RGB", 16, MUTED, True)
    arrow(d, (340, 850), (650, 850), MUTED, 3, 12)
    text(d, (690, 823), "frozen UCN", 23, INK, True)
    arrow(d, (880, 850), (1130, 850), TEAL, 4, 14)
    text(d, (1170, 823), "zero XYZ", 20, ORANGE, True)
    text(d, (1170, 864), "or", 16, MUTED)
    text(d, (1230, 864), "local XYZ copy", 20, TEAL, True)
    text(d, (1810, 823), "same weights", 16, MUTED, True, anchor="ra")
    return im


def donor(local: float, duration: float) -> Image.Image:
    im = dark_base(); d = ImageDraw.Draw(im)
    topbar(d, "LOCALITY", (8.8 + local) / TOTAL, dark=True)
    text(d, (90, 142), "A donor stays local to the measured surface.", 46, WHITE, True)
    text(d, (92, 205), "The gate decides whether a missing pixel receives recorded XYZ support.", 22, (191, 219, 216))
    # Real method detail remains the anchor. A bright wipe reveals the target.
    crop = METHOD.crop((0, 510, METHOD.width, METHOD.height))
    left = fit(crop, 1110, 545)
    x0, y0 = 90, 300
    shadow_card(im, (x0 - 12, y0 - 12, x0 + left.width + 12, y0 + left.height + 12), radius=22, fill=(245, 249, 247), outline=(80, 121, 120))
    im.paste(left, (x0, y0))
    scale = left.width / crop.width
    # The rectangles are placed over the real p and r columns in the figure.
    q = smooth(clamp((local - 0.35) / 1.2))
    d.rounded_rectangle((x0 + int(170 * scale), y0 + int(115 * scale), x0 + int(758 * scale), y0 + int(407 * scale)), radius=12, outline=TEAL, width=5)
    d.rounded_rectangle((x0 + int(760 * scale), y0 + int(115 * scale), x0 + int(1112 * scale), y0 + int(407 * scale)), radius=12, outline=ORANGE, width=5)
    if local > 1.0:
        # A moving route line makes the rule legible without manufacturing a scan.
        y = int(470 + 24 * math.sin(local * 3))
        arrow(d, (x0 + int(205 * scale), y), (x0 + int(470 * scale), y), TEAL_LIGHT, 4, 14)
    shadow_card(im, (1320, 300, 1810, 865), radius=22, fill=(16, 49, 57), outline=(65, 109, 111))
    d = ImageDraw.Draw(im)
    text(d, (1362, 350), "DONOR DECISION", 16, (188, 220, 216), True)
    text(d, (1362, 430), "p", 30, TEAL_LIGHT, True)
    text(d, (1430, 436), "d(p,q) = 5.79 px", 23, WHITE, True)
    text(d, (1430, 480), "≤ 8 px  →  copy XYZ", 20, TEAL_LIGHT)
    rule(d, 1362, 550, 1770, (66, 105, 107), 2)
    text(d, (1362, 620), "r", 30, ORANGE, True)
    text(d, (1430, 626), "d(r,q) = 8.59 px", 23, WHITE, True)
    text(d, (1430, 670), "> 8 px  →  keep zero", 20, (248, 180, 121))
    rounded(d, (1362, 754, 1770, 825), 16, fill=(21, 74, 74), outline=TEAL_LIGHT, width=2)
    text(d, (1393, 778), "filled pixels never become donors", 16, TEAL_LIGHT, True)
    return im


def pipeline(local: float, duration: float) -> Image.Image:
    im = light_base(); d = ImageDraw.Draw(im)
    topbar(d, "PIPELINE", (14.3 + local) / TOTAL)
    text(d, (90, 142), "One frozen predictor. Two input conventions.", 46, INK, True)
    text(d, (92, 205), "ProxFill changes the representation before the existing pipeline.", 22, MUTED)
    # Keep the complete real data flow on screen and use motion to call out the
    # two branches instead of replacing the figure with decorative boxes.
    pic = fit(METHOD, 1290, 690)
    x0, y0 = 90, 292
    shadow_card(im, (x0 - 14, y0 - 14, x0 + pic.width + 14, y0 + pic.height + 14), radius=22)
    im.paste(pic, (x0, y0))
    scale = pic.width / METHOD.width
    draw = ImageDraw.Draw(im)
    draw.rounded_rectangle((x0 + int(286 * scale), y0 + int(158 * scale), x0 + int(708 * scale), y0 + int(382 * scale)), radius=12, outline=ORANGE, width=5)
    reveal = smooth(clamp((local - 0.25) / 1.1))
    draw.rounded_rectangle((x0 + int(286 * scale), y0 + int(384 * scale), x0 + int(708 * scale), y0 + int(573 * scale)), radius=12, outline=TEAL, width=5)
    # Moving vertical scanline marks the handoff through the frozen block.
    sx = int(x0 + 288 * scale + 420 * scale * smooth(clamp((local - 0.55) / 1.4)))
    draw.line((sx, y0 + 150, sx, y0 + 590), fill=TEAL, width=4)
    shadow_card(im, (1450, 292, 1830, 855), radius=22, fill=WHITE)
    d = ImageDraw.Draw(im)
    text(d, (1490, 342), "WHAT CHANGES", 16, MUTED, True)
    steps = [("01", "keep measured XYZ", TEAL), ("02", "find a valid neighbor", TEAL), ("03", "copy only within τ", TEAL), ("04", "leave distant holes", ORANGE)]
    for i, (num, label, accent) in enumerate(steps):
        y = 425 + i * 88
        text(d, (1490, y), num, 22, accent, True)
        text(d, (1550, y + 2), label, 17, INK, True)
        if i < len(steps) - 1:
            rule(d, 1490, y + 48, 1790, LINE, 2)
    rounded(d, (1490, 760, 1790, 823), 14, fill=TEAL_PALE, outline=TEAL, width=2)
    text(d, (1518, 782), "τ = 8 px  ·  no retraining", 17, TEAL, True)
    return im


def payoff(local: float, duration: float) -> Image.Image:
    im = dark_base(); d = ImageDraw.Draw(im)
    topbar(d, "EVIDENCE", (19.3 + local) / TOTAL, dark=True)
    text(d, (90, 142), "The same case changes the measured output.", 46, WHITE, True)
    text(d, (92, 205), "OSD  ·  20.13% achieved removal  ·  original validity filter  ·  frozen UCN", 21, (192, 220, 216))
    # Real qualitative board on the left.
    row = fit(EXAMPLE, 1080, 535)
    shadow_card(im, (90, 300, 90 + row.width + 28, 300 + row.height + 28), radius=22, fill=(245, 249, 247), outline=(77, 115, 113))
    im.paste(row, (104, 314))
    # Right side is a measured result, with bars revealing in time.
    x = 1260
    reveal = smooth(clamp(local / 1.4))
    boxes = [("+17.61", "Object-F points", TEAL_LIGHT, 0.74), ("+25.39", "Boundary-F points", (246, 163, 103), 0.91)]
    for i, (big, label, color, amount) in enumerate(boxes):
        y = 322 + i * 235
        shadow_card(im, (x, y, 1830, y + 185), radius=22, fill=(17, 54, 62), outline=(64, 108, 111))
        text(d, (x + 34, y + 27), big, 58, color, True)
        text(d, (x + 36, y + 104), label, 19, WHITE, True)
        d.rounded_rectangle((x + 36, y + 148, 1788, y + 162), radius=8, fill=(53, 88, 91))
        d.rounded_rectangle((x + 36, y + 148, x + 36 + int(750 * amount * reveal), y + 162), radius=8, fill=color)
    rounded(d, (1260, 820, 1830, 885), 14, fill=(22, 75, 74), outline=TEAL_LIGHT, width=2)
    text(d, (1295, 842), "no retraining  ·  no new parameters", 16, TEAL_LIGHT, True)
    return im


def close(local: float, duration: float) -> Image.Image:
    im = dark_base(); d = ImageDraw.Draw(im)
    topbar(d, "TAKEAWAY", (24.1 + local) / TOTAL, dark=True)
    text(d, (90, 165), "Make invalid-depth handling explicit.", 52, WHITE, True)
    text(d, (92, 250), "ProxFill is a post-acquisition intervention for evaluated frozen RGB-D pipelines.", 24, TEAL_LIGHT)
    cards = [
        ("LOCAL SUPPORT", "Nearby recorded support is useful when it stays on the same surface.", TEAL_LIGHT),
        ("SCALE AWARE", "The pixel gate depends on resolution, calibration and range.", (246, 163, 103)),
        ("PIPELINE BOUNDED", "Other validity conventions need their own evaluation.", (204, 167, 213)),
    ]
    for i, (title, body, accent) in enumerate(cards):
        x = 90 + i * 590
        rounded(d, (x, 420, x + 510, 660), 22, fill=(16, 53, 61), outline=(61, 106, 109), width=2)
        text(d, (x + 31, 460), title, 17, accent, True)
        # body is intentionally short enough to read at phone width
        words = body.split(); lines = []; line = ""
        for word in words:
            candidate = (line + " " + word).strip()
            if d.textbbox((0, 0), candidate, font=f(18))[2] < 440:
                line = candidate
            else:
                lines.append(line); line = word
        if line: lines.append(line)
        for j, value in enumerate(lines):
            text(d, (x + 31, 535 + j * 32), value, 18, (224, 239, 236))
    text(d, (90, 790), "Paper", 15, TEAL_LIGHT, True)
    text(d, (190, 790), "arXiv:2612.37311", 17, (224, 239, 236))
    text(d, (520, 790), "Code", 15, TEAL_LIGHT, True)
    text(d, (600, 790), "github.com/xiao-zi-chen/INVALID-DEPTH-IS-NOT-MISSING-DEPTH", 17, (224, 239, 236))
    text(d, (90, 870), "Invalid-depth encoding  ·  structured missingness  ·  RGB-D organized point clouds  ·  unseen-object instance segmentation", 17, (157, 190, 189))
    return im


SCENES = [("hook", 3.6), ("evidence", 5.2), ("donor", 5.5), ("pipeline", 5.0), ("payoff", 4.8), ("close", 3.9)]
TOTAL = sum(duration for _, duration in SCENES)
RENDERERS = {"hook": hook, "evidence": evidence, "donor": donor, "pipeline": pipeline, "payoff": payoff, "close": close}


def frame_at(t: float) -> Image.Image:
    acc = 0.0
    for i, (name, duration) in enumerate(SCENES):
        if t < acc + duration or i == len(SCENES) - 1:
            local = t - acc
            current = RENDERERS[name](local, duration)
            transition = 0.22
            if local < transition and i > 0:
                prev_name, prev_duration = SCENES[i - 1]
                prev = RENDERERS[prev_name](prev_duration, prev_duration)
                current = Image.blend(prev, current, smooth(local / transition))
            elif local > duration - transition and i < len(SCENES) - 1:
                next_name, next_duration = SCENES[i + 1]
                nxt = RENDERERS[next_name](0, next_duration)
                current = Image.blend(current, nxt, smooth((local - duration + transition) / transition))
            return current
        acc += duration
    return close(TOTAL, SCENES[-1][1])


def write_audio(path: Path):
    """Create a restrained original audio bed with transition ticks."""
    rate = 48000
    n = int(round(TOTAL * rate))
    scene_starts = []
    cursor = 0.0
    for _, dur in SCENES:
        scene_starts.append(cursor)
        cursor += dur
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(2); wav.setsampwidth(2); wav.setframerate(rate)
        chunk = bytearray()
        for i in range(n):
            t = i / rate
            fade = min(1.0, t / 0.8, (TOTAL - t) / 0.8)
            pulse = 0.70 + 0.30 * math.sin(2 * math.pi * 0.11 * t)
            pad = (0.050 * math.sin(2 * math.pi * 164.81 * t) + 0.035 * math.sin(2 * math.pi * 246.94 * t) + 0.023 * math.sin(2 * math.pi * 329.63 * t)) * pulse
            air = 0.008 * math.sin(2 * math.pi * 659.25 * t + 0.4 * math.sin(2 * math.pi * 0.07 * t))
            tick = 0.0
            for start in scene_starts[1:]:
                dt = t - start
                if 0 <= dt < 0.16:
                    tick += 0.12 * math.sin(2 * math.pi * 880 * dt) * math.exp(-18 * dt)
            # Raise the deliberately quiet bed to a web-readable level while
            # leaving enough headroom for the transition ticks.
            sample_l = max(-0.60, min(0.60, (pad + air + tick) * fade * 2.25))
            sample_r = max(-0.60, min(0.60, (pad * 0.92 - air * 0.7 + tick * 0.8) * fade * 2.25))
            chunk += struct.pack("<hh", int(sample_l * 32767), int(sample_r * 32767))
            if len(chunk) >= 192000:
                wav.writeframes(chunk); chunk.clear()
        if chunk:
            wav.writeframes(chunk)


def render():
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise SystemExit("ffmpeg was not found")
    silent = OUT_DIR / "proxfill-cinetic-silent.mp4"
    audio = OUT_DIR / "proxfill-cinetic-bed.wav"
    final = OUT_DIR / "proxfill-cinetic-demo.mp4"
    for p in (silent, audio, final):
        if p.exists(): p.unlink()
    proc = subprocess.Popen([
        ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24",
        "-thread_queue_size", "2", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-threads", "1", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "18",
        "-vf", "setsar=1", "-pix_fmt", "yuv420p", "-color_range", "tv",
        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
        "-x264-params", "colorprim=bt709:transfer=bt709:colormatrix=bt709",
        "-movflags", "+faststart", str(silent)
    ], stdin=subprocess.PIPE)
    try:
        for i in range(round(TOTAL * FPS)):
            frame = frame_at(i / FPS)
            payload = frame.tobytes()
            proc.stdin.write(payload)
            frame.close()
            del payload, frame
    finally:
        proc.stdin.close(); proc.wait()
    if proc.returncode:
        raise subprocess.CalledProcessError(proc.returncode, proc.args)
    write_audio(audio)
    subprocess.run([
        ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-i", str(silent), "-i", str(audio),
        "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
        "-ar", "48000", "-ac", "2", "-movflags", "+faststart", str(final)
    ], check=True)
    silent.unlink(missing_ok=True)
    audio.unlink(missing_ok=True)
    poster = frame_at(TOTAL - 1.2)
    poster.save(OUT_DIR / "proxfill-cinetic-poster.png")
    (OUT_DIR / "proxfill-cinetic.vtt").write_text(
        """WEBVTT\n\n00:00.000 --> 00:03.600\nInvalid depth is not missing depth. A real RGB-D input convention can change a frozen model's evidence.\n\n00:03.600 --> 00:08.800\nThe RGB frame, target frame and checkpoint stay fixed while the XYZ input changes.\n\n00:08.800 --> 00:14.300\nA nearby measured point is copied only inside the distance gate. A distant target keeps the sentinel.\n\n00:14.300 --> 00:19.300\nProxFill changes the representation before the existing frozen pipeline.\n\n00:19.300 --> 00:24.100\nOn OSD at 20.13 percent achieved removal, the paired result gains 17.61 Object-F points and 25.39 Boundary-F points.\n\n00:24.100 --> 00:28.000\nThe claim is bounded by the evaluated input conventions, image scale, materials, pipelines and missingness regimes.\n""",
        encoding="utf-8",
    )
    print(final, final.stat().st_size, "duration", TOTAL, "fps", FPS)


if __name__ == "__main__":
    render()
