"""Second, evidence-led ProxFill launch film.

The first cut mixed paper artwork with duplicate labels and card chrome. This
version uses one visual system, keeps the real figures intact, and follows one
OSD example through representation, locality and measured output.
"""
from __future__ import annotations

import math
import shutil
import struct
import subprocess
import wave
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / "docs" / "assets"
OUT = ROOT / "video_cinetic" / "out"
OUT.mkdir(parents=True, exist_ok=True)

W, H, FPS = 1920, 1080, 60
BG = (9, 27, 35)
BG2 = (12, 39, 48)
PAPER = (245, 249, 247)
PAPER2 = (232, 242, 238)
INK = (12, 33, 39)
WHITE = (247, 252, 250)
MUTED = (173, 202, 199)
MUTED_DARK = (77, 108, 110)
TEAL = (73, 220, 185)
TEAL_DARK = (0, 132, 117)
ORANGE = (235, 137, 69)
LINE = (65, 107, 111)

FONT_PATH = r"C:\Windows\Fonts\segoeui.ttf"
BOLD_PATH = r"C:\Windows\Fonts\segoeuib.ttf"
if not Path(FONT_PATH).exists():
    FONT_PATH = r"C:\Windows\Fonts\arial.ttf"
    BOLD_PATH = r"C:\Windows\Fonts\arialbd.ttf"


def font(size, bold=False):
    return ImageFont.truetype(BOLD_PATH if bold else FONT_PATH, size)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def overshoot(x):
    x = clamp(x)
    return 1 - math.exp(-8 * x) * math.cos(9 * x)


def txt(d, xy, value, size, fill=INK, bold=False, anchor=None):
    d.text(xy, value, font=font(size, bold), fill=fill, anchor=anchor)


def line(d, xy, fill=LINE, width=2):
    d.line(xy, fill=fill, width=width)


def round_box(d, box, radius=18, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def fit(im, max_w, max_h):
    s = min(max_w / im.width, max_h / im.height)
    return im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.Resampling.LANCZOS)


def contain(canvas, src, box, fill=None, pad=0):
    x, y, w, h = box
    if fill is not None:
        round_box(ImageDraw.Draw(canvas), (x, y, x + w, y + h), 0, fill=fill)
    pic = fit(src, w - 2 * pad, h - 2 * pad)
    canvas.paste(pic, (x + (w - pic.width) // 2, y + (h - pic.height) // 2))
    return (x + (w - pic.width) // 2, y + (h - pic.height) // 2, pic.width, pic.height)


def dark_base():
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    for y in range(0, H, 8):
        v = int(9 + 7 * y / H)
        d.line((0, y, W, y), fill=(v, 27 + int(10 * y / H), 35 + int(12 * y / H)), width=8)
    return im


def paper_base():
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    for y in range(0, H, 8):
        v = int(245 - 4 * y / H)
        d.line((0, y, W, y), fill=(v, 249, 247), width=8)
    return im


def chrome(d, section, progress, dark=True):
    fg = MUTED if dark else MUTED_DARK
    accent = TEAL if dark else TEAL_DARK
    rule = LINE if dark else (198, 218, 213)
    txt(d, (76, 46), "PROXFILL  /  ICLR 2027", 15, fg, True)
    txt(d, (1844, 46), section.upper(), 15, accent, True, anchor="ra")
    line(d, (76, 78, 1844, 78), rule, 2)
    d.line((76, 92, 76 + int(1768 * clamp(progress)), 92), fill=accent, width=4)
    txt(d, (76, 1030), "arXiv:2612.37311  ·  OSD learn21  ·  organized XYZ", 14, fg)


def arrow(d, a, b, color=TEAL, width=4, head=16):
    d.line((*a, *b), fill=color, width=width)
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    for off in (2.65, -2.65):
        d.line((b[0], b[1], b[0] - head * math.cos(ang + off), b[1] - head * math.sin(ang + off)), fill=color, width=width)


EXAMPLE = Image.open(DOC / "example.png").convert("RGB")
METHOD = Image.open(DOC / "method.png").convert("RGB")


def example_row(row=0):
    cw = EXAMPLE.width // 5
    rh = EXAMPLE.height // 3
    return EXAMPLE.crop((0, row * rh, EXAMPLE.width, (row + 1) * rh))


def first_scene(local, dur):
    im = dark_base(); d = ImageDraw.Draw(im)
    chrome(d, "opening", local / dur)
    # A restrained title leaves room for the real case to carry the hook.
    txt(d, (92, 178), "Invalid depth", 68, WHITE, True)
    txt(d, (92, 258), "is not missing depth.", 64, TEAL, True)
    txt(d, (96, 368), "A representation choice can move a point to the camera origin.", 22, MUTED)
    txt(d, (96, 418), "REAL OSD CASE  /  FROZEN UCN  /  NO RETRAINING", 15, TEAL, True)
    # One real strip, enlarged. The source labels are left untouched.
    x, y, w, h = 890, 160, 880, 565
    round_box(d, (x - 16, y - 16, x + w + 16, y + h + 16), 24, fill=BG2, outline=LINE, width=2)
    p = overshoot(clamp(local / 1.0))
    # Use the complete real board here. A single-row crop leaves too much
    # unused space and makes the opening feel like a loose slide.
    pic = fit(EXAMPLE, w - 34, h - 34)
    px = int(x + (w - pic.width) // 2 + (1 - p) * 120)
    py = y + (h - pic.height) // 2
    im.paste(pic, (px, py))
    if local > 0.75:
        q = ease((local - 0.75) / 0.9)
        # The orange rail is tied to the no-depth column in the real strip.
        rail_x = int(px + pic.width * 0.30)
        d.line((rail_x, py + 22, rail_x, py + pic.height - 20), fill=ORANGE, width=5)
        d.ellipse((rail_x - 10, py + pic.height - 32, rail_x + 10, py + pic.height - 12), fill=ORANGE)
        if q > 0.45:
            cx, cy = 1435, 784
            d.ellipse((cx - 13, cy - 13, cx + 13, cy + 13), fill=ORANGE)
            d.line((cx, cy - 13, cx, cy - 68), fill=ORANGE, width=4)
            txt(d, (cx + 24, cy - 82), "XYZ = (0, 0, 0)", 19, ORANGE, True)
            txt(d, (cx + 24, cy - 48), "camera origin", 15, (244, 192, 154))
    txt(d, (892, 782), "one recorded frame  ·  five visual views  ·  two input conventions", 16, MUTED)
    return im


def case_scene(local, dur):
    im = paper_base(); d = ImageDraw.Draw(im)
    chrome(d, "same frame", (3.7 + local) / TOTAL, dark=False)
    txt(d, (92, 138), "ONE RGB-D FRAME / TWO XYZ INPUTS", 15, TEAL_DARK, True)
    txt(d, (92, 192), "The RGB image and frozen checkpoint stay fixed.", 42, INK, True)
    txt(d, (92, 247), "Only the representation of invalid depth changes.", 22, MUTED_DARK)
    # Keep the paper's 5-column board intact so the labels and qualitative rows align.
    panel = fit(EXAMPLE, 1450, 610)
    p = ease(clamp(local / 1.1))
    x = int(235 + (1 - p) * 100)
    y = 325
    round_box(d, (x - 16, y - 16, x + panel.width + 16, y + panel.height + 16), 22, fill=WHITE, outline=(190, 213, 207), width=2)
    im.paste(panel, (x, y))
    # A single vertical handoff line gives the strip a readable motion cue.
    if local > 0.5:
        sweep = ease((local - 0.5) / 2.2)
        sx = int(x + panel.width * (0.20 + 0.60 * sweep))
        d.line((sx, y - 10, sx, y + panel.height + 10), fill=TEAL_DARK, width=4)
        d.line((sx + 18, y - 10, sx + 18, y + panel.height + 10), fill=ORANGE, width=2)
    txt(d, (x, 980), "shared RGB  →  frozen UCN  →  zero XYZ or local XYZ copy", 17, MUTED_DARK, True)
    return im


def locality_scene(local, dur):
    im = dark_base(); d = ImageDraw.Draw(im)
    chrome(d, "locality", (8.9 + local) / TOTAL)
    txt(d, (92, 140), "The rule is local, explicit and testable.", 45, WHITE, True)
    txt(d, (96, 198), "A measured neighbor supplies support only inside the pixel gate.", 22, MUTED)
    crop = METHOD.crop((0, 510, METHOD.width, METHOD.height))
    pic = fit(crop, 1210, 560)
    x, y = 90, 300
    round_box(d, (x - 12, y - 12, x + pic.width + 12, y + pic.height + 12), 22, fill=PAPER, outline=(80, 118, 116), width=2)
    im.paste(pic, (x, y))
    # Keep highlights aligned to the real p/r areas in the source figure.
    scale = pic.width / crop.width
    d.rounded_rectangle((x + int(168 * scale), y + int(114 * scale), x + int(758 * scale), y + int(407 * scale)), radius=12, outline=TEAL_DARK, width=5)
    d.rounded_rectangle((x + int(760 * scale), y + int(114 * scale), x + int(1114 * scale), y + int(407 * scale)), radius=12, outline=ORANGE, width=5)
    q = ease(clamp((local - 0.4) / 1.5))
    if q > 0:
        arrow(d, (x + int(203 * scale), y + int(225 * scale)), (x + int(470 * scale * q), y + int(225 * scale)), TEAL, 4, 14)
    # A clean text rail avoids another unrelated card.
    txt(d, (1400, 330), "τ = 8 px", 46, TEAL, True)
    txt(d, (1400, 408), "p", 28, TEAL, True)
    txt(d, (1460, 412), "5.79 px  ≤  τ  →  copy XYZ", 22, WHITE, True)
    line(d, (1400, 492, 1800, 492), LINE, 2)
    txt(d, (1400, 570), "r", 28, ORANGE, True)
    txt(d, (1460, 574), "8.59 px  >  τ  →  retain zero", 22, WHITE, True)
    txt(d, (1400, 705), "filled pixels never become donors", 17, TEAL, True)
    txt(d, (1400, 745), "post-acquisition  ·  no retraining", 16, MUTED)
    return im


def pipeline_scene(local, dur):
    im = paper_base(); d = ImageDraw.Draw(im)
    chrome(d, "handoff", (14.4 + local) / TOTAL, dark=False)
    txt(d, (92, 140), "One frozen predictor. Two input conventions.", 44, INK, True)
    txt(d, (96, 198), "The intervention happens before the existing segmentation pipeline.", 22, MUTED_DARK)
    pic = fit(METHOD, 1330, 690)
    x, y = 80, 282
    round_box(d, (x - 12, y - 12, x + pic.width + 12, y + pic.height + 12), 22, fill=WHITE, outline=(188, 211, 206), width=2)
    im.paste(pic, (x, y))
    scale = pic.width / METHOD.width
    # The only overlay is a single handoff beam, aligned to the two real branches.
    q = ease(clamp((local - 0.3) / 2.0))
    beam_x = int(x + (282 + 410 * q) * scale)
    d.line((beam_x, y + 140, beam_x, y + 590), fill=TEAL_DARK, width=4)
    txt(d, (1480, 322), "UNCHANGED", 15, MUTED_DARK, True)
    txt(d, (1480, 372), "RGB frame", 22, INK, True)
    txt(d, (1480, 420), "frozen UCN weights", 22, INK, True)
    line(d, (1480, 475, 1810, 475), (196, 216, 211), 2)
    txt(d, (1480, 535), "CHANGED", 15, TEAL_DARK, True)
    txt(d, (1480, 585), "invalid-depth handling", 22, INK, True)
    txt(d, (1480, 633), "zero XYZ  →  local XYZ support", 19, TEAL_DARK)
    round_box(d, (1480, 742, 1810, 812), 14, fill=(221, 242, 236), outline=TEAL_DARK, width=2)
    txt(d, (1510, 766), "τ = 8 px  ·  no new parameters", 16, TEAL_DARK, True)
    return im


def payoff_scene(local, dur):
    im = dark_base(); d = ImageDraw.Draw(im)
    chrome(d, "evidence", (19.4 + local) / TOTAL)
    txt(d, (92, 140), "The same case changes the measured output.", 45, WHITE, True)
    txt(d, (96, 198), "OSD  ·  20.13% achieved removal  ·  original filter  ·  frozen UCN", 20, MUTED)
    board = fit(EXAMPLE, 1070, 600)
    x, y = 90, 300
    round_box(d, (x - 14, y - 14, x + board.width + 14, y + board.height + 14), 22, fill=PAPER, outline=(76, 116, 114), width=2)
    im.paste(board, (x, y))
    q = ease(clamp(local / 1.25))
    metrics = [("+17.61", "Object-F points", TEAL, 0.74), ("+25.39", "Boundary-F points", ORANGE, 0.91)]
    for i, (value, label, color, amount) in enumerate(metrics):
        yy = 340 + i * 238
        txt(d, (1280, yy), value, 64, color, True)
        txt(d, (1285, yy + 80), label, 19, WHITE, True)
        d.rounded_rectangle((1285, yy + 130, 1795, yy + 147), radius=8, fill=(50, 89, 92))
        d.rounded_rectangle((1285, yy + 130, 1285 + int(510 * amount * q), yy + 147), radius=8, fill=color)
        if i == 0:
            txt(d, (1285, yy + 175), "70.96  →  88.57", 16, MUTED)
        else:
            txt(d, (1285, yy + 175), "47.64  →  73.03", 16, MUTED)
    txt(d, (1285, 865), "no retraining  ·  no new parameters", 17, TEAL, True)
    return im


def close_scene(local, dur):
    im = dark_base(); d = ImageDraw.Draw(im)
    chrome(d, "takeaway", (24.2 + local) / TOTAL)
    txt(d, (92, 170), "Make invalid-depth handling explicit.", 52, WHITE, True)
    txt(d, (96, 248), "ProxFill is a post-acquisition intervention for evaluated frozen RGB-D pipelines.", 23, TEAL)
    cols = [("LOCAL SUPPORT", "Nearby recorded support is useful when it stays on the same surface.", TEAL),
            ("SCALE AWARE", "The pixel gate depends on resolution, calibration and range.", ORANGE),
            ("PIPELINE BOUNDED", "Other validity conventions need their own evaluation.", (206, 166, 216))]
    for i, (head, body, accent) in enumerate(cols):
        x = 92 + i * 590
        round_box(d, (x, 420, x + 510, 654), 22, fill=(14, 51, 60), outline=LINE, width=2)
        txt(d, (x + 30, 462), head, 16, accent, True)
        words = body.split(); lines = []; cur = ""
        for word in words:
            nxt = (cur + " " + word).strip()
            if d.textbbox((0, 0), nxt, font=font(18))[2] < 440:
                cur = nxt
            else:
                lines.append(cur); cur = word
        if cur: lines.append(cur)
        for j, value in enumerate(lines):
            txt(d, (x + 30, 535 + j * 32), value, 18, (222, 238, 235))
    txt(d, (92, 790), "Paper", 15, TEAL, True)
    txt(d, (188, 790), "arXiv:2612.37311", 17, WHITE)
    txt(d, (500, 790), "Code", 15, TEAL, True)
    txt(d, (575, 790), "github.com/xiao-zi-chen/INVALID-DEPTH-IS-NOT-MISSING-DEPTH", 17, WHITE)
    txt(d, (92, 875), "invalid-depth encoding  ·  structured missingness  ·  organized XYZ  ·  unseen-object instance segmentation", 16, MUTED)
    return im


SCENES = [("first", 3.7), ("case", 5.2), ("locality", 5.5), ("pipeline", 5.0), ("payoff", 4.8), ("close", 3.8)]
TOTAL = sum(d for _, d in SCENES)
RENDERERS = {"first": first_scene, "case": case_scene, "locality": locality_scene, "pipeline": pipeline_scene, "payoff": payoff_scene, "close": close_scene}


def frame_at(t):
    acc = 0.0
    for i, (name, dur) in enumerate(SCENES):
        if t < acc + dur or i == len(SCENES) - 1:
            local = t - acc
            cur = RENDERERS[name](local, dur)
            fade = 0.20
            if local < fade and i > 0:
                pn, pd = SCENES[i - 1]
                cur = Image.blend(RENDERERS[pn](pd, pd), cur, ease(local / fade))
            elif local > dur - fade and i < len(SCENES) - 1:
                nn, nd = SCENES[i + 1]
                cur = Image.blend(cur, RENDERERS[nn](0, nd), ease((local - dur + fade) / fade))
            return cur
        acc += dur
    return close_scene(TOTAL, SCENES[-1][1])


def write_audio(path):
    rate = 48000
    n = round(TOTAL * rate)
    starts = []; c = 0.0
    for _, dur in SCENES:
        starts.append(c); c += dur
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(2); wav.setsampwidth(2); wav.setframerate(rate)
        block = bytearray()
        for i in range(n):
            t = i / rate
            fade = min(1.0, t / 0.8, (TOTAL - t) / 0.8)
            pulse = 0.75 + 0.25 * math.sin(2 * math.pi * 0.11 * t)
            bed = (0.050 * math.sin(2 * math.pi * 164.81 * t) + 0.035 * math.sin(2 * math.pi * 246.94 * t) + 0.024 * math.sin(2 * math.pi * 329.63 * t)) * pulse
            air = 0.008 * math.sin(2 * math.pi * 659.25 * t + 0.4 * math.sin(2 * math.pi * 0.07 * t))
            tick = 0.0
            for s in starts[1:]:
                dt = t - s
                if 0 <= dt < 0.16:
                    tick += 0.12 * math.sin(2 * math.pi * 880 * dt) * math.exp(-18 * dt)
            l = max(-0.60, min(0.60, (bed + air + tick) * fade * 2.25))
            r = max(-0.60, min(0.60, (bed * 0.92 - air * 0.7 + tick * 0.8) * fade * 2.25))
            block += struct.pack("<hh", int(l * 32767), int(r * 32767))
            if len(block) >= 192000:
                wav.writeframes(block); block.clear()
        if block: wav.writeframes(block)


def render():
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg: raise SystemExit("ffmpeg was not found")
    silent = OUT / "proxfill-cinetic-silent.mp4"
    wav = OUT / "proxfill-cinetic-bed.wav"
    final = OUT / "proxfill-cinetic-demo.mp4"
    for p in (silent, wav, final): p.unlink(missing_ok=True)
    proc = subprocess.Popen([
        ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24",
        "-thread_queue_size", "2", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-threads", "1",
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "18", "-vf", "setsar=1", "-pix_fmt", "yuv420p",
        "-color_range", "tv", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
        "-x264-params", "colorprim=bt709:transfer=bt709:colormatrix=bt709", "-movflags", "+faststart", str(silent)
    ], stdin=subprocess.PIPE)
    try:
        for i in range(round(TOTAL * FPS)):
            frame = frame_at(i / FPS); payload = frame.tobytes(); proc.stdin.write(payload); frame.close(); del payload, frame
    finally:
        proc.stdin.close(); proc.wait()
    if proc.returncode: raise subprocess.CalledProcessError(proc.returncode, proc.args)
    write_audio(wav)
    subprocess.run([ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-i", str(silent), "-i", str(wav), "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", str(final)], check=True)
    silent.unlink(missing_ok=True); wav.unlink(missing_ok=True)
    frame_at(TOTAL - 1.0).save(OUT / "proxfill-cinetic-poster.png")
    (OUT / "proxfill-cinetic.vtt").write_text("""WEBVTT\n\n00:00.000 --> 00:03.700\nInvalid depth is not missing depth. A representation choice can move a point to the camera origin.\n\n00:03.700 --> 00:08.900\nThe RGB image and frozen checkpoint stay fixed. Only the representation of invalid depth changes.\n\n00:08.900 --> 00:14.400\nA measured neighbor supplies support only inside the pixel gate.\n\n00:14.400 --> 00:19.400\nThe intervention happens before the existing segmentation pipeline.\n\n00:19.400 --> 00:24.200\nOn OSD at 20.13 percent achieved removal, the paired result gains 17.61 Object-F points and 25.39 Boundary-F points.\n\n00:24.200 --> 00:28.000\nThe scope is bounded by input convention, scale, materials, pipelines and missingness regime.\n""", encoding="utf-8")
    print(final, final.stat().st_size, "duration", TOTAL, "fps", FPS)


if __name__ == "__main__":
    render()
