"""Render a concise, paper-first ProxFill case video.

The video uses the real OSD example and the published method figure. It is
intentionally closer to a conference teaser than to a slide deck: fewer words,
larger evidence panels, and one consistent operation per shot.
"""
from pathlib import Path
import math
import shutil
import subprocess

from PIL import Image, ImageDraw, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "site" / "assets"
DOC_ASSETS = ROOT / "docs" / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

W, H, FPS = 1920, 1080, 30
BG = (247, 249, 247)
INK = (15, 35, 39)
MUTED = (92, 112, 116)
LINE = (206, 219, 216)
TEAL = (0, 128, 112)
TEAL_LIGHT = (61, 197, 172)
ORANGE = (204, 102, 35)
ORANGE_LIGHT = (242, 158, 93)
NAVY = (13, 35, 43)
WHITE = (255, 255, 255)

FONT_PATH = r"C:\Windows\Fonts\segoeui.ttf"
BOLD_PATH = r"C:\Windows\Fonts\segoeuib.ttf"
if not Path(FONT_PATH).exists():
    FONT_PATH = r"C:\Windows\Fonts\arial.ttf"
    BOLD_PATH = r"C:\Windows\Fonts\arialbd.ttf"


def font(size, bold=False):
    from PIL import ImageFont
    return ImageFont.truetype(BOLD_PATH if bold else FONT_PATH, size)


def clamp(x, lo=0.0, hi=1.0):
    return max(lo, min(hi, x))


def ease(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def fade(x, duration=0.55):
    return ease(clamp(x / duration))


def txt(d, xy, value, size, fill=INK, bold=False, anchor=None):
    d.text(xy, value, font=font(size, bold), fill=fill, anchor=anchor)


def rounded(d, box, radius=20, fill=WHITE, outline=None, width=1):
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def fit(im, max_w, max_h):
    scale = min(max_w / im.width, max_h / im.height)
    return im.resize((max(1, round(im.width * scale)), max(1, round(im.height * scale))), Image.Resampling.LANCZOS)


def shadow_card(canvas, box, radius=22, fill=WHITE, outline=LINE, shadow=16):
    x0, y0, x1, y1 = box
    shadow_im = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow_im)
    sd.rounded_rectangle((x0 + 3, y0 + 7, x1 + 3, y1 + 7), radius=radius, fill=(14, 35, 38, 28))
    shadow_im = shadow_im.filter(ImageFilter.GaussianBlur(shadow))
    canvas.paste(shadow_im, (0, 0), shadow_im)
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=2)


def header(d, section, progress, dark=False):
    fg = (222, 236, 231) if dark else MUTED
    line = (53, 92, 97) if dark else LINE
    accent = TEAL_LIGHT if dark else TEAL
    txt(d, (76, 42), "PROXFILL  /  INVALID DEPTH IS NOT MISSING DEPTH", 17, fg, True)
    txt(d, (1844, 42), "ICLR 2027 ACCEPTED", 17, accent, True, anchor="ra")
    d.line((76, 79, 1844, 79), fill=line, width=2)
    d.line((76, 95, 76 + int(1768 * clamp(progress)), 95), fill=accent, width=4)
    txt(d, (76, 1030), "arXiv:2612.37311  ·  OSD learn21  ·  frozen UCN  ·  organized XYZ", 15, fg)
    txt(d, (1844, 1030), section, 15, accent, True, anchor="ra")


def base(dark=False):
    im = Image.new("RGB", (W, H), NAVY if dark else BG)
    d = ImageDraw.Draw(im)
    if not dark:
        for y in range(0, H, 8):
            shade = int(247 - 4 * y / H)
            d.line((0, y, W, y), fill=(shade, 249, 247), width=8)
    else:
        for y in range(0, H, 8):
            shade = int(13 + 8 * y / H)
            d.line((0, y, W, y), fill=(shade, 35 + int(8 * y / H), 43 + int(8 * y / H)), width=8)
    return im


def arrow(d, a, b, color=TEAL, width=4):
    d.line((*a, *b), fill=color, width=width)
    angle = math.atan2(b[1] - a[1], b[0] - a[0])
    for off in (2.65, -2.65):
        d.line((b[0], b[1], b[0] - 14 * math.cos(angle + off), b[1] - 14 * math.sin(angle + off)), fill=color, width=width)


def crop_col(col, row=0):
    cw = EXAMPLE.width // 5
    rh = EXAMPLE.height // 3
    return EXAMPLE.crop((col * cw, row * rh, (col + 1) * cw, (row + 1) * rh))


def image_card(canvas, image, box, label, subtitle=None, accent=TEAL):
    x, y, w, h = box
    shadow_card(canvas, (x, y, x + w, y + h), radius=18)
    d = ImageDraw.Draw(canvas)
    txt(d, (x + 20, y + 16), label, 19, accent, True)
    top = y + 57
    bottom = y + h - (38 if subtitle else 18)
    im = fit(image, w - 34, bottom - top)
    canvas.paste(im, (x + (w - im.width) // 2, top + (bottom - top - im.height) // 2))
    if subtitle:
        txt(d, (x + 20, y + h - 28), subtitle, 14, MUTED)


EXAMPLE = Image.open(DOC_ASSETS / "example.png").convert("RGB")
METHOD = Image.open(DOC_ASSETS / "method.png").convert("RGB")
GEO = Image.open(ASSETS / "geometry-schematic.png").convert("RGB")


def intro(local, duration):
    im = base(); d = ImageDraw.Draw(im); p = fade(local)
    header(d, "OPENING", local / duration)
    txt(d, (90, 170 + int((1 - p) * 22)), "Invalid depth", 76, INK, True)
    txt(d, (90, 258 + int((1 - p) * 22)), "is not missing depth.", 76, TEAL, True)
    txt(d, (94, 380), "A real RGB-D case study of input representation and locality.", 25, MUTED)
    rounded(d, (94, 444, 470, 505), 22, fill=TEAL)
    txt(d, (124, 462), "ICLR 2027 ACCEPTED", 18, WHITE, True)
    txt(d, (94, 560), "ProxFill  ·  training-free  ·  frozen model", 20, INK, True)
    txt(d, (94, 604), "arXiv:2612.37311", 20, TEAL, True)
    txt(d, (94, 654), "Yucheng Xiao  ·  Tinghe Zhang  ·  Jiaxing Li  ·  Jiaheng Chen", 17, MUTED)
    shadow_card(im, (870, 150, 1810, 840), radius=26)
    d = ImageDraw.Draw(im)
    txt(d, (920, 196), "OSD / learn21 / native depth", 17, MUTED, True)
    img = fit(crop_col(0, 0), 810, 520)
    im.paste(img, (920 + (800 - img.width) // 2, 265))
    txt(d, (920, 700), "same RGB", 18, MUTED, True)
    txt(d, (1175, 700), "same checkpoint", 18, MUTED, True)
    txt(d, (1474, 700), "different XYZ input", 18, TEAL, True)
    d.line((920, 744, 1762, 744), fill=LINE, width=2)
    txt(d, (920, 782), "The intervention happens after acquisition and before segmentation.", 18, INK)
    return im


def evidence(local, duration):
    im = base(); d = ImageDraw.Draw(im); p = fade(local)
    header(d, "CASE", (4 + local) / TOTAL)
    txt(d, (90, 145), "A real OSD frame exposes the input confound", 42, INK, True)
    txt(d, (90, 205), "The RGB frame, target masks, and frozen UCN stay fixed.", 22, MUTED)
    labels = [(0, "RGB", "recorded frame", TEAL), (1, "NO DEPTH RETURN", "invalid pixels", ORANGE), (3, "PUBLISHED", "merged output", MUTED), (4, "PROXFILL", "separated output", TEAL)]
    for i, (col, label, sub, accent) in enumerate(labels):
        x = 90 + i * 420 + int((1 - p) * 30 * (3 - i))
        image_card(im, crop_col(col, 0), (x, 330, 380, 380), label, sub, accent)
    shadow_card(im, (90, 790, 1770, 910), radius=18, fill=(240, 246, 243), outline=LINE)
    d = ImageDraw.Draw(im)
    txt(d, (130, 824), "INVALID XYZ", 18, ORANGE, True)
    txt(d, (385, 822), "= (0, 0, 0)", 28, ORANGE, True)
    txt(d, (705, 826), "camera origin", 18, MUTED)
    arrow(d, (980, 848), (1110, 848), TEAL)
    txt(d, (1150, 824), "local XYZ copy", 20, TEAL, True)
    txt(d, (1432, 826), "only when d ≤ τ", 18, MUTED)
    return im


def method(local, duration):
    im = base(); d = ImageDraw.Draw(im); p = fade(local)
    header(d, "METHOD", (10 + local) / TOTAL)
    txt(d, (90, 142), "One frozen predictor, two XYZ inputs", 42, INK, True)
    txt(d, (90, 202), "ProxFill changes only invalid-depth handling before the existing pipeline.", 22, MUTED)
    left = fit(METHOD, 1250, 700)
    x0, y0 = 90, 280
    shadow_card(im, (x0 - 16, y0 - 16, x0 + left.width + 16, y0 + left.height + 16), radius=20)
    im.paste(left, (x0, y0))
    d = ImageDraw.Draw(im)
    # Highlight the two input branches in the real figure.
    scale = left.width / METHOD.width
    branch = (x0 + int(290 * scale), y0 + int(160 * scale), x0 + int(700 * scale), y0 + int(375 * scale))
    d.rounded_rectangle(branch, radius=12, outline=ORANGE, width=5)
    branch2 = (x0 + int(290 * scale), y0 + int(375 * scale), x0 + int(700 * scale), y0 + int(565 * scale))
    reveal = clamp((local - 0.4) / 1.5)
    if reveal > 0:
        d.rounded_rectangle((branch2[0], branch2[1], branch2[0] + int((branch2[2] - branch2[0]) * reveal), branch2[3]), radius=12, outline=TEAL, width=5)
    shadow_card(im, (1430, 280, 1810, 830), radius=20, fill=WHITE)
    d = ImageDraw.Draw(im)
    txt(d, (1470, 325), "CORE OPERATION", 17, MUTED, True)
    txt(d, (1470, 390), "1", 26, TEAL, True)
    txt(d, (1510, 392), "keep every measured XYZ", 18, INK)
    txt(d, (1470, 470), "2", 26, TEAL, True)
    txt(d, (1510, 472), "find a valid neighbor", 18, INK)
    txt(d, (1470, 550), "3", 26, TEAL, True)
    txt(d, (1510, 552), "copy if d ≤ τ", 18, INK)
    txt(d, (1470, 630), "4", 26, ORANGE, True)
    txt(d, (1510, 632), "leave distant holes at zero", 18, INK)
    d.line((1470, 700, 1770, 700), fill=LINE, width=2)
    txt(d, (1470, 735), "τ = 8 px", 28, TEAL, True)
    txt(d, (1470, 780), "post-acquisition · no retraining", 15, MUTED)
    return im


def donor(local, duration):
    im = base(); d = ImageDraw.Draw(im); p = fade(local)
    header(d, "LOCALITY", (20 + local) / TOTAL)
    txt(d, (90, 142), "The donor rule is visible on the same 41 × 19 window", 40, INK, True)
    txt(d, (90, 202), "A nearby measured point supplies support. A distant target keeps the sentinel.", 22, MUTED)
    crop = METHOD.crop((0, 510, METHOD.width, METHOD.height))
    left = fit(crop, 1120, 560)
    shadow_card(im, (90, 280, 90 + left.width + 24, 280 + left.height + 24), radius=20)
    im.paste(left, (102, 292))
    d = ImageDraw.Draw(im)
    # Color frames around the actual p and r labels in the lower figure.
    scale = left.width / crop.width
    d.rounded_rectangle((102 + int(170 * scale), 292 + int(120 * scale), 102 + int(750 * scale), 292 + int(405 * scale)), radius=12, outline=TEAL, width=5)
    d.rounded_rectangle((102 + int(760 * scale), 292 + int(120 * scale), 102 + int(1115 * scale), 292 + int(405 * scale)), radius=12, outline=ORANGE, width=5)
    shadow_card(im, (1300, 280, 1810, 840), radius=20, fill=WHITE)
    d = ImageDraw.Draw(im)
    txt(d, (1340, 330), "DONOR DECISION", 17, MUTED, True)
    txt(d, (1340, 400), "p", 30, TEAL, True)
    txt(d, (1410, 404), "d(p,q) = 5.79 px", 22, INK, True)
    txt(d, (1410, 446), "≤ 8 px  →  copy XYZ", 20, TEAL)
    d.line((1340, 505, 1770, 505), fill=LINE, width=2)
    txt(d, (1340, 575), "r", 30, ORANGE, True)
    txt(d, (1410, 579), "d(r,q) = 8.59 px", 22, INK, True)
    txt(d, (1410, 621), "> 8 px  →  keep zero", 20, ORANGE)
    rounded(d, (1340, 705, 1770, 780), 15, fill=(238, 247, 244), outline=TEAL, width=2)
    txt(d, (1380, 728), "filled pixels never become donors", 17, TEAL, True)
    return im


def geometry(local, duration):
    im = base(); d = ImageDraw.Draw(im); p = fade(local)
    header(d, "GEOMETRY", (15 + local) / TOTAL)
    txt(d, (90, 142), "Why the representation matters geometrically", 42, INK, True)
    txt(d, (90, 202), "A compact model makes the camera-origin sentinel and local donor explicit.", 22, MUTED)
    geo = fit(GEO, 1260, 690)
    shadow_card(im, (90, 280, 90 + geo.width + 26, 280 + geo.height + 26), radius=20)
    im.paste(geo, (103, 293))
    d = ImageDraw.Draw(im)
    shadow_card(im, (1400, 280, 1810, 870), radius=20, fill=WHITE)
    d = ImageDraw.Draw(im)
    txt(d, (1440, 330), "READ THE SCHEMATIC", 17, MUTED, True)
    txt(d, (1440, 400), "zero input", 19, ORANGE, True)
    txt(d, (1440, 438), "lands at the camera origin", 17, INK)
    txt(d, (1440, 520), "local donor", 19, TEAL, True)
    txt(d, (1440, 558), "stays on the measured surface", 17, INK)
    d.line((1440, 625, 1770, 625), fill=LINE, width=2)
    txt(d, (1440, 670), "τ = 8 px", 28, TEAL, True)
    txt(d, (1440, 716), "p: 5.79 px  →  copy", 17, TEAL)
    txt(d, (1440, 752), "r: 8.59 px  →  keep zero", 17, ORANGE)
    rounded(d, (1440, 800, 1770, 850), 12, fill=(245, 247, 246), outline=LINE, width=1)
    txt(d, (1460, 816), "schematic, not a sensor scan", 14, MUTED, True)
    return im


def results(local, duration):
    im = base(); d = ImageDraw.Draw(im); p = ease(clamp(local / 2.0))
    header(d, "EVIDENCE", (26 + local) / TOTAL)
    txt(d, (90, 142), "The same case changes the measured output", 42, INK, True)
    txt(d, (90, 202), "OSD · 20.13% achieved removal · original validity filter on · frozen UCN", 21, MUTED)
    row = fit(EXAMPLE, 1000, 500)
    shadow_card(im, (90, 290, 90 + row.width + 26, 290 + row.height + 26), radius=20)
    im.paste(row, (103, 303))
    d = ImageDraw.Draw(im)
    x = 1190
    metrics = [("+17.61", "Object-F", TEAL, 0.83), ("+25.39", "Boundary-F", ORANGE, 0.96)]
    for i, (big, label, color, amount) in enumerate(metrics):
        y = 318 + i * 230
        shadow_card(im, (x, y, 1810, y + 190), radius=20, fill=WHITE)
        d = ImageDraw.Draw(im)
        txt(d, (x + 34, y + 27), big, 57, color, True)
        txt(d, (x + 34, y + 102), label + " points", 21, INK, True)
        d.rounded_rectangle((x + 34, y + 145, x + 570, y + 159), radius=8, fill=(218, 230, 227))
        d.rounded_rectangle((x + 34, y + 145, x + 34 + int(536 * amount * p), y + 159), radius=8, fill=color)
    rounded(d, (1190, 815, 1810, 890), 15, fill=(238, 247, 244), outline=TEAL, width=2)
    txt(d, (1223, 838), "no retraining · no new parameters", 17, TEAL, True)
    return im


def close(local, duration):
    im = base(dark=True); d = ImageDraw.Draw(im); p = fade(local)
    header(d, "TAKEAWAY", (32 + local) / TOTAL, dark=True)
    txt(d, (95, 165), "A small input decision can change a robustness claim.", 49, (242, 248, 247), True)
    txt(d, (95, 255), "ProxFill is a post-acquisition intervention for frozen RGB-D pipelines.", 25, TEAL_LIGHT)
    cards = [
        ("LOCAL", "Nearby support is useful when it stays on the same surface.", TEAL_LIGHT),
        ("SCALE-AWARE", "The pixel gate depends on resolution, calibration, and range.", ORANGE_LIGHT),
        ("PIPELINE-BOUNDED", "Models with explicit validity handling need their own evaluation.", (198, 157, 205)),
    ]
    for i, (title, body, color) in enumerate(cards):
        x = 95 + i * 585
        rounded(d, (x, 420, x + 500, 665), 22, fill=(22, 53, 61), outline=(53, 93, 98), width=2)
        txt(d, (x + 32, 462), title, 19, color, True)
        words = body.split(); line = ""; lines = []
        for word in words:
            trial = (line + " " + word).strip()
            if d.textbbox((0, 0), trial, font=font(19))[2] < 420:
                line = trial
            else:
                lines.append(line); line = word
        if line: lines.append(line)
        for j, value in enumerate(lines):
            txt(d, (x + 32, 530 + j * 34), value, 19, (229, 239, 237))
    txt(d, (95, 790), "Paper", 17, TEAL_LIGHT, True)
    txt(d, (210, 790), "arXiv:2612.37311", 18, (229, 239, 237))
    txt(d, (540, 790), "Code", 17, TEAL_LIGHT, True)
    txt(d, (640, 790), "github.com/xiao-zi-chen/INVALID-DEPTH-IS-NOT-MISSING-DEPTH", 18, (229, 239, 237))
    txt(d, (95, 875), "Invalid-depth encoding · missing-depth robustness · RGB-D organized point clouds · unseen-object instance segmentation", 18, (160, 188, 188))
    return im


SCENES = [("intro", 4.0), ("evidence", 6.0), ("method", 5.0), ("geometry", 5.0), ("donor", 6.0), ("results", 6.0), ("close", 4.0)]
TOTAL = sum(v for _, v in SCENES)
RENDERERS = {"intro": intro, "evidence": evidence, "method": method, "geometry": geometry, "donor": donor, "results": results, "close": close}


def render():
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise SystemExit("ffmpeg was not found")
    out = ASSETS / "proxfill-demo.mp4"
    if out.exists():
        out.unlink()
    proc = subprocess.Popen([
        ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)
    ], stdin=subprocess.PIPE)
    try:
        for n in range(round(TOTAL * FPS)):
            t = n / FPS
            acc = 0.0
            for index, (name, dur) in enumerate(SCENES):
                if t < acc + dur or index == len(SCENES) - 1:
                    local = t - acc
                    frame = RENDERERS[name](local, dur)
                    edge = min(local / 0.24, (dur - local) / 0.24, 1.0)
                    if edge < 1.0:
                        frame = Image.blend(Image.new("RGB", (W, H), NAVY), frame, ease(clamp(edge)))
                    proc.stdin.write(frame.tobytes())
                    break
                acc += dur
    finally:
        proc.stdin.close(); proc.wait()
        if proc.returncode:
            raise subprocess.CalledProcessError(proc.returncode, proc.args)
    poster = donor(3.8, 7.0)
    poster.save(ASSETS / "proxfill-demo-poster.png")
    (ASSETS / "proxfill-demo.vtt").write_text("""WEBVTT\n\n00:00.000 --> 00:04.000\nInvalid Depth Is Not Missing Depth. ProxFill is a training-free input intervention for frozen RGB-D segmentation.\n\n00:04.000 --> 00:10.000\nA real OSD frame keeps the RGB image, target masks, and checkpoint fixed while invalid XYZ values change.\n\n00:10.000 --> 00:15.000\nProxFill preserves measured XYZ, copies one valid neighbor within the distance gate, and leaves distant holes at zero.\n\n00:15.000 --> 00:20.000\nThe geometric insert is a labelled schematic. It explains why zero XYZ lands at the camera origin and why a local donor stays on the measured surface.\n\n00:20.000 --> 00:26.000\nOn the same 41 by 19 window, p is 5.79 pixels from its donor and r is 8.59 pixels away.\n\n00:26.000 --> 00:32.000\nThe paired frozen-model evaluation reports gains in Object-F and Boundary-F without retraining.\n\n00:32.000 --> 00:36.000\nThe claim is bounded by the evaluated input conventions, image scale, materials, pipelines, and missingness regimes.\n""", encoding="utf-8")
    print(out, out.stat().st_size, "duration", TOTAL, "seconds")


if __name__ == "__main__":
    render()
