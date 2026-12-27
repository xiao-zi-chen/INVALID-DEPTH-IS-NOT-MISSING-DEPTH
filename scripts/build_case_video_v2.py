from pathlib import Path
import json
import math
import re
import shutil
import subprocess

from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "site" / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)
W, H, FPS = 1920, 1080, 30
BG = (7, 22, 30)
PANEL = (13, 39, 49)
PANEL2 = (10, 31, 40)
INK = (241, 247, 246)
MUTED = (164, 187, 193)
TEAL = (57, 211, 177)
TEAL2 = (125, 239, 213)
ORANGE = (244, 143, 71)
PURPLE = (171, 99, 150)
GREY = (86, 111, 120)
LINE = (50, 95, 104)
WHITE = (255, 255, 255)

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
    return x * x * (3.0 - 2.0 * x)


def fade_in(x, duration=0.7):
    return ease(clamp(x / duration))


def text(draw, xy, value, size, fill=INK, bold=False, anchor=None):
    draw.text(xy, value, font=font(size, bold), fill=fill, anchor=anchor)


def rounded(draw, box, radius=18, fill=PANEL, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def pill(draw, xy, value, fill=TEAL, fg=BG, size=16):
    f = font(size, True)
    bb = draw.textbbox((0, 0), value, font=f)
    pad_x, pad_y = 15, 8
    box = (xy[0], xy[1], xy[0] + bb[2] - bb[0] + pad_x * 2, xy[1] + bb[3] - bb[1] + pad_y * 2)
    rounded(draw, box, 20, fill=fill)
    draw.text((box[0] + pad_x, box[1] + pad_y - 1), value, font=f, fill=fg)
    return box


_BACKGROUND = None


def base_frame():
    global _BACKGROUND
    if _BACKGROUND is None:
        _BACKGROUND = Image.new("RGB", (W, H), BG)
        d = ImageDraw.Draw(_BACKGROUND)
        for y in range(0, H, 4):
            c = int(7 + 9 * y / H)
            d.line((0, y, W, y), fill=(c, 22 + int(12 * y / H), 30 + int(14 * y / H)))
        for x in range(0, W, 80):
            d.line((x, 0, x, H), fill=(10, 29, 37), width=1)
        for y in range(0, H, 80):
            d.line((0, y, W, y), fill=(10, 29, 37), width=1)
    return _BACKGROUND.copy()


def chrome(draw, section, index, progress):
    text(draw, (80, 44), "PROXFILL  /  INVALID DEPTH IS NOT MISSING DEPTH", 19, MUTED, True)
    text(draw, (W - 80, 44), "ICLR 2027 ACCEPTED", 18, TEAL, True, anchor="ra")
    draw.line((80, 88, W - 80, 88), fill=LINE, width=2)
    text(draw, (80, H - 42), "arXiv:2612.37311  |  OSD learn21  |  frozen UCN  |  RGB-D organized XYZ", 16, MUTED)
    sections = ["INPUT", "REPRESENTATION", "DONOR", "OUTPUT", "RESULTS", "SCOPE"]
    x0 = 880
    for j, label in enumerate(sections):
        x = x0 + j * 135
        fill = TEAL if j == index else (86, 111, 120)
        draw.ellipse((x, 48, x + 10, 58), fill=fill)
        text(draw, (x + 18, 44), label, 13, fill, j == index)
    draw.line((80, H - 72, W - 80, H - 72), fill=LINE, width=1)
    draw.line((80, 100, 80 + int((W - 160) * clamp(progress)), 100), fill=TEAL, width=4)


def fit_image(im, max_w, max_h):
    scale = min(max_w / im.width, max_h / im.height)
    return im.resize((max(1, round(im.width * scale)), max(1, round(im.height * scale))), Image.Resampling.LANCZOS)


def paste_card(canvas, im, box, title, subtitle=None, accent=TEAL):
    x, y, w, h = box
    rounded(ImageDraw.Draw(canvas), (x, y, x + w, y + h), 22, fill=PANEL2, outline=LINE, width=2)
    inner = fit_image(im, w - 28, h - 92 if subtitle else h - 65)
    canvas.paste(inner, (x + (w - inner.width) // 2, y + 50))
    d = ImageDraw.Draw(canvas)
    text(d, (x + 18, y + 15), title, 21, accent, True)
    if subtitle:
        text(d, (x + 18, y + h - 34), subtitle, 15, MUTED)


def crop_example(col, row=None):
    x0 = col * 262
    if row is None:
        return EXAMPLE.crop((x0, 0, min(x0 + 262, EXAMPLE.width), EXAMPLE.height))
    ys = [(38, 208), (210, 430), (432, 629)]
    y0, y1 = ys[row]
    return EXAMPLE.crop((x0, y0, min(x0 + 262, EXAMPLE.width), y1))


def draw_grid(d, x0, y0, cell, tau):
    for yy, row in enumerate(SAMPLE["rows"]):
        for xx, value in enumerate(row):
            if not value:
                color = GREY
            elif tau <= 0:
                color = ORANGE
            elif value[0] <= tau:
                color = TEAL
            else:
                color = PURPLE
            d.rounded_rectangle((x0 + xx * cell + 1, y0 + yy * cell + 1,
                                 x0 + (xx + 1) * cell - 2, y0 + (yy + 1) * cell - 2),
                                radius=3, fill=color)


def donor_for(target):
    cell = SAMPLE["rows"][target[1]][target[0]]
    if not cell:
        return None, None
    u, v = map(int, cell[1].split(","))
    return cell, (u - SAMPLE["x"], v - SAMPLE["y"])


def draw_target_line(d, x0, y0, cell, target, tau, label):
    cell_data, donor = donor_for(target)
    if not cell_data or donor is None:
        return
    tx = x0 + (target[0] + 0.5) * cell
    ty = y0 + (target[1] + 0.5) * cell
    dx = x0 + (donor[0] + 0.5) * cell
    dy = y0 + (donor[1] + 0.5) * cell
    inside = cell_data[0] <= tau
    if inside:
        d.line((tx, ty, dx, dy), fill=TEAL2, width=4)
    else:
        steps = 12
        for k in range(steps):
            if k % 2 == 0:
                a, b = k / steps, min(1, (k + 1) / steps)
                d.line((tx + (dx - tx) * a, ty + (dy - ty) * a,
                        tx + (dx - tx) * b, ty + (dy - ty) * b), fill=ORANGE, width=3)
    d.ellipse((tx - 11, ty - 11, tx + 11, ty + 11), outline=WHITE, width=3)
    d.text((tx + 14, ty - 31), label, font=font(23, True), fill=TEAL if inside else ORANGE)
    d.rectangle((dx - 8, dy - 8, dx + 8, dy + 8), outline=TEAL2 if inside else ORANGE, width=3)


def scene_intro(local, dur):
    im = base_frame(); d = ImageDraw.Draw(im)
    p = fade_in(local)
    text(d, (110, 180 + int((1 - p) * 25)), "Invalid depth", 76, INK, True)
    text(d, (110, 275 + int((1 - p) * 25)), "is not missing depth.", 76, TEAL, True)
    text(d, (114, 390), "A concrete RGB-D case study of representation and locality.", 25, MUTED)
    pill(d, (114, 470), "ICLR 2027 ACCEPTED", fill=TEAL)
    text(d, (114, 555), "Yucheng Xiao  ·  Tinghe Zhang  ·  Haojia Xiang  ·  Shilei Chen", 18, INK)
    text(d, (114, 588), "Jiaxing Li  ·  Jiaheng Chen", 18, INK)
    text(d, (114, 660), "arXiv:2612.37311", 21, TEAL2, True)
    rounded(d, (1050, 170, 1775, 805), 30, fill=PANEL, outline=LINE, width=2)
    text(d, (1100, 215), "What reaches the frozen model?", 26, INK, True)
    text(d, (1100, 260), "organized XYZ returns along one scanline", 17, MUTED)
    y1, y2 = 410, 610
    d.line((1110, y1, 1715, y1), fill=LINE, width=2)
    d.line((1110, y2, 1715, y2), fill=LINE, width=2)
    values = [1, 1, 1, 1, 0, 0, 0, 0, 1, 1, 1, 1, 0, 0, 1, 1, 1, 0, 0, 1, 1, 1]
    sweep = clamp((local - 0.4) / 2.2)
    for i, v in enumerate(values):
        x = 1130 + i * 26
        if v:
            color = TEAL if i / len(values) < sweep else (197, 219, 220)
            d.ellipse((x - 6, y1 - 6, x + 6, y1 + 6), fill=color)
            d.line((x, y1 + 10, x, y2 - 10), fill=color, width=2)
        else:
            d.ellipse((x - 5, y2 - 5, x + 5, y2 + 5), outline=ORANGE, width=2)
    text(d, (1110, 350), "measured return", 17, TEAL)
    text(d, (1110, 555), "missing return", 17, ORANGE)
    rounded(d, (1100, 710, 1725, 770), 14, fill=PANEL2, outline=LINE, width=1)
    text(d, (1125, 728), "same RGB  ·  same checkpoint  ·  changed input representation", 17, INK)
    chrome(d, "", -1, local / dur)
    return im


def scene_input(local, dur):
    im = base_frame(); d = ImageDraw.Draw(im)
    text(d, (100, 145), "01  /  Start from the recorded RGB-D frame", 38, INK, True)
    text(d, (100, 200), "The depth camera returns a structured pattern of valid and invalid observations.", 21, MUTED)
    p = fade_in(local)
    cards = [(INPUT_CARDS[0], "RGB", "native OSD frame"),
             (INPUT_CARDS[1], "NO DEPTH RETURN", "invalid pixels highlighted"),
             (INPUT_CARDS[2], "TARGET INSTANCES", "reference masks")]
    x_positions = [100, 695, 1290]
    for idx, (img, title, sub) in enumerate(cards):
        x = x_positions[idx] + int((1 - p) * (1 - idx) * 70)
        paste_card(im, img, (x, 290, 520, 395), title, sub, TEAL if idx != 1 else ORANGE)
    rounded(d, (100, 760, 1710, 900), 22, fill=PANEL, outline=LINE, width=2)
    text(d, (135, 800), "Invalid pixels are often sent downstream as", 22, INK)
    text(d, (640, 795), "XYZ = (0, 0, 0)", 32, ORANGE, True)
    text(d, (1030, 800), "a camera-origin coordinate that was never measured.", 22, MUTED)
    draw_arrow(d, (530, 830), (620, 830), ORANGE)
    chrome(d, "", 0, (3.5 + local) / 37.5)
    return im


def draw_arrow(d, a, b, color=TEAL, width=4):
    d.line((*a, *b), fill=color, width=width)
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    size = 13
    for off in (2.6, -2.6):
        d.line((b[0], b[1], b[0] - size * math.cos(ang + off), b[1] - size * math.sin(ang + off)), fill=color, width=width)


def scene_representation(local, dur):
    im = base_frame(); d = ImageDraw.Draw(im)
    text(d, (100, 145), "02  /  Same checkpoint, different representation", 38, INK, True)
    text(d, (100, 200), "ProxFill changes the input contract before segmentation. Model weights remain frozen.", 21, MUTED)
    method_top = METHOD_TOP
    x, y = 95, 275
    rounded(d, (x - 18, y - 18, x + method_top.width + 18, y + method_top.height + 18), 22, fill=(244, 246, 245), outline=LINE, width=2)
    im.paste(method_top, (x, y))
    # Reveal a clear teal band over the ProxFill branch as the scene progresses.
    reveal = clamp((local - 0.6) / 2.0)
    band_y = y + int(method_top.height * 0.55)
    if reveal > 0.01:
        d.rectangle((x + 5, band_y, x + max(5, int(method_top.width * reveal)), band_y + int(method_top.height * 0.31)), outline=TEAL, width=5)
    rounded(d, (1330, 275, 1815, 770), 24, fill=PANEL, outline=LINE, width=2)
    text(d, (1370, 315), "Representation", 23, TEAL, True)
    rows = [("measured XYZ", "preserved", TEAL), ("invalid XYZ", "local copy if d <= tau", TEAL), ("distant target", "zero remains", ORANGE), ("model weights", "unchanged", INK)]
    for i, (a, b, c) in enumerate(rows):
        yy = 400 + i * 82
        d.line((1370, yy - 18, 1775, yy - 18), fill=LINE, width=1)
        text(d, (1370, yy), a, 18, INK, True)
        text(d, (1370, yy + 29), b, 17, c)
    rounded(d, (1330, 815, 1815, 900), 14, fill=PANEL2, outline=TEAL, width=2)
    text(d, (1360, 842), "post-acquisition  ·  training-free", 18, TEAL2, True)
    chrome(d, "", 1, (9.5 + local) / 37.5)
    return im


def scene_donor(local, dur):
    im = base_frame(); d = ImageDraw.Draw(im)
    text(d, (100, 145), "03  /  One donor decision on a real OSD window", 38, INK, True)
    text(d, (100, 200), "The gate expands over the same original support. Filled pixels never become donors.", 21, MUTED)
    tau = 8.0 * ease(clamp(local / 2.8))
    if local > 3.3:
        tau = 8.0
    x0, y0, cell = 105, 310, 20
    rounded(d, (75, 250, 980, 790), 24, fill=PANEL2, outline=LINE, width=2)
    draw_grid(d, x0, y0, cell, tau)
    P = (17, 9); R = (20, 9)
    draw_target_line(d, x0, y0, cell, P, tau, "p")
    draw_target_line(d, x0, y0, cell, R, tau, "r")
    text(d, (105, 745), "41 x 19 pixels  |  measured support fixed", 17, MUTED)
    rounded(d, (1050, 250, 1815, 790), 24, fill=PANEL, outline=LINE, width=2)
    text(d, (1100, 295), "DISTANCE GATE", 17, MUTED, True)
    text(d, (1100, 335), f"tau = {tau:0.1f} px", 44, TEAL if tau >= 8 else ORANGE, True)
    pcell, _ = donor_for(P); rcell, _ = donor_for(R)
    pxyz = SAMPLE["donors"][pcell[1]] if pcell else None
    text(d, (1100, 455), "p = (215, 176)", 23, TEAL2, True)
    text(d, (1100, 492), "d(p,q) = 5.79 px  ->  COPY", 20, TEAL)
    text(d, (1100, 550), "donor XYZ", 17, MUTED, True)
    text(d, (1100, 580), "(-0.218, -0.120, 1.045) m", 20, INK)
    d.line((1100, 638, 1765, 638), fill=LINE, width=1)
    text(d, (1100, 680), "r = (218, 176)", 23, PURPLE, True)
    text(d, (1100, 717), "d(r,q) = 8.59 px  ->  KEEP ZERO", 20, ORANGE)
    if local > 3.3:
        pill(d, (1100, 835), "LOCAL SUPPORT SELECTED", fill=TEAL)
    else:
        pill(d, (1100, 835), "SEARCHING ORIGINAL SUPPORT", fill=ORANGE)
    chrome(d, "", 2, (16.0 + local) / 37.5)
    return im


def scene_output(local, dur):
    im = base_frame(); d = ImageDraw.Draw(im)
    text(d, (100, 145), "04  /  Same RGB, same frozen model, different output", 38, INK, True)
    text(d, (100, 200), "The qualitative frames show why invalid-depth handling can change object separation.", 21, MUTED)
    full = OUTPUT_FULL
    x, y = 95, 290
    rounded(d, (x - 18, y - 18, x + full.width + 18, y + full.height + 18), 22, fill=(242, 245, 243), outline=LINE, width=2)
    im.paste(full, (x, y))
    # Highlight published and ProxFill columns in the original figure.
    scale = full.width / EXAMPLE.width
    pub_x = x + int(786 * scale)
    prox_x = x + int(1048 * scale)
    d.rectangle((pub_x, y, prox_x, y + full.height), outline=ORANGE, width=5)
    d.rectangle((prox_x, y, x + full.width, y + full.height), outline=TEAL, width=5)
    rounded(d, (1330, 290, 1815, 900), 24, fill=PANEL, outline=LINE, width=2)
    text(d, (1370, 335), "FROZEN UCN", 17, MUTED, True)
    text(d, (1370, 375), "same RGB / weights / seed", 20, INK, True)
    d.line((1370, 430, 1775, 430), fill=LINE, width=1)
    text(d, (1370, 480), "published", 20, ORANGE, True)
    text(d, (1370, 515), "merged instance masks", 18, MUTED)
    text(d, (1370, 600), "ProxFill", 20, TEAL, True)
    text(d, (1370, 635), "separated instances", 18, MUTED)
    text(d, (1370, 735), "input handling is measurable", 20, TEAL2, True)
    text(d, (1370, 770), "without retraining", 18, INK)
    chrome(d, "", 3, (23.5 + local) / 37.5)
    return im


def scene_results(local, dur):
    im = base_frame(); d = ImageDraw.Draw(im)
    text(d, (100, 145), "05  /  The effect is visible in the frozen-pipeline metrics", 38, INK, True)
    text(d, (100, 200), "OSD  |  20.13% achieved removal  |  original validity filter on", 21, MUTED)
    p = ease(clamp(local / 2.4))
    cards = [("+17.61", "Object-F points", "zero input -> ProxFill", TEAL),
             ("+25.39", "Boundary-F points", "zero input -> ProxFill", ORANGE),
             ("88.69", "Object-F", "missingness + donor noise", TEAL2)]
    for i, (big, label, note, color) in enumerate(cards):
        x = 105 + i * 585
        rounded(d, (x, 330, x + 500, 720), 28, fill=PANEL, outline=LINE, width=2)
        text(d, (x + 42, 390), big, 76, color, True)
        text(d, (x + 42, 505), label, 24, INK, True)
        text(d, (x + 42, 555), note, 19, MUTED)
        bar_w = 380
        val = [0.76, 0.92, 0.88][i] * p
        d.rounded_rectangle((x + 42, 625, x + 42 + bar_w, 649), radius=12, fill=(42, 76, 83))
        d.rounded_rectangle((x + 42, 625, x + 42 + int(bar_w * val), 649), radius=12, fill=color)
        text(d, (x + 42, 670), "paired frozen-model evaluation", 16, MUTED)
    rounded(d, (105, 805, 1815, 900), 18, fill=PANEL2, outline=TEAL, width=2)
    text(d, (140, 837), "The diagnosis is scoped to the evaluated RGB-D input conventions, pipelines, and missingness regimes.", 20, INK)
    chrome(d, "", 4, (29.0 + local) / 37.5)
    return im


def scene_scope(local, dur):
    im = base_frame(); d = ImageDraw.Draw(im)
    text(d, (100, 145), "06  /  A precise takeaway", 42, INK, True)
    text(d, (100, 220), "Invalid depth is an input representation choice with measurable downstream consequences.", 27, TEAL2, True)
    cards = [("POST-ACQUISITION", "Sensor calibration and confidence checks can precede ProxFill.", TEAL),
             ("SCALE-AWARE", "The pixel gate depends on resolution, intrinsics, and range.", ORANGE),
             ("PIPELINE-BOUNDED", "Models with explicit validity handling need their own evaluation.", PURPLE)]
    for i, (title, body, color) in enumerate(cards):
        x = 105 + i * 585
        rounded(d, (x, 370, x + 500, 650), 24, fill=PANEL, outline=LINE, width=2)
        text(d, (x + 35, 415), title, 20, color, True)
        lines = []
        words = body.split()
        line = ""
        for word in words:
            trial = (line + " " + word).strip()
            if draw_text_width(trial, 19) <= 420:
                line = trial
            else:
                lines.append(line); line = word
        if line: lines.append(line)
        for j, line in enumerate(lines):
            text(d, (x + 35, 490 + j * 34), line, 19, INK)
    text(d, (105, 790), "Read the paper  |  run the interactive donor lesson  |  inspect the code and stored evidence", 21, MUTED)
    pill(d, (105, 850), "arXiv:2612.37311", fill=TEAL)
    text(d, (400, 865), "xiao-zi-chen.github.io/INVALID-DEPTH-IS-NOT-MISSING-DEPTH", 19, INK)
    chrome(d, "", 5, (33.5 + local) / 37.5)
    return im


def draw_text_width(value, size):
    return ImageDraw.Draw(Image.new("RGB", (1, 1))).textbbox((0, 0), value, font=font(size))[2]


sample_text = re.search(r'<script id="sample" type="application/json">(.*?)</script>',
                        (ROOT / "docs" / "index.html").read_text(encoding="utf-8"), re.S).group(1)
SAMPLE = json.loads(sample_text)
EXAMPLE = Image.open(ROOT / "docs" / "assets" / "example.png").convert("RGB")
METHOD = Image.open(ROOT / "docs" / "assets" / "method.png").convert("RGB")
INPUT_CARDS = [crop_example(0, 0), crop_example(1, 0), crop_example(2, 0)]
METHOD_TOP = fit_image(METHOD.crop((0, 0, 1540, 510)), 1160, 500)
OUTPUT_FULL = fit_image(EXAMPLE, 1110, 610)

SCENES = [("intro", 3.5), ("input", 6.0), ("representation", 6.5), ("donor", 7.5),
          ("output", 5.5), ("results", 4.5), ("scope", 4.0)]
TOTAL = sum(d for _, d in SCENES)
RENDERERS = {"intro": scene_intro, "input": scene_input, "representation": scene_representation,
             "donor": scene_donor, "output": scene_output, "results": scene_results, "scope": scene_scope}

ffmpeg = shutil.which("ffmpeg")
if not ffmpeg:
    raise SystemExit("ffmpeg was not found")
out = ASSETS / "proxfill-demo.mp4"
if out.exists():
    out.unlink()
encoder = subprocess.Popen([
    ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
    "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24",
    "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
    "-c:v", "libx264", "-preset", "medium", "-crf", "19",
    "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)
], stdin=subprocess.PIPE)
try:
  for n in range(round(TOTAL * FPS)):
    t = n / FPS
    acc = 0.0
    for idx, (name, duration) in enumerate(SCENES):
        if t < acc + duration or idx == len(SCENES) - 1:
            local = t - acc
            frame = RENDERERS[name](local, duration)
            # Brief fades keep scene changes intentional and reduce visual jumps.
            edge = min(local / 0.28, (duration - local) / 0.28, 1.0)
            if edge < 1.0:
                overlay = Image.new("RGB", (W, H), BG)
                frame = Image.blend(overlay, frame, ease(clamp(edge)))
            encoder.stdin.write(frame.tobytes())
            break
        acc += duration
finally:
    encoder.stdin.close()
    encoder.wait()
    if encoder.returncode:
        raise subprocess.CalledProcessError(encoder.returncode, encoder.args)

poster = RENDERERS["donor"](4.8, 7.5)
poster.save(ASSETS / "proxfill-demo-poster.png")

(ASSETS / "proxfill-demo.vtt").write_text("""WEBVTT

00:00.000 --> 00:03.500
Invalid Depth Is Not Missing Depth. A concrete RGB-D case study from ProxFill, accepted at ICLR 2027.

00:03.500 --> 00:09.500
The real OSD learn21 frame contains measured RGB-D observations and structured missing-depth regions.

00:09.500 --> 00:16.000
The same frozen UCN receives either zero XYZ encoding or a local post-acquisition representation.

00:16.000 --> 00:23.500
On the real 41 by 19 window, p is within 5.79 pixels and copies the donor XYZ. r is 8.59 pixels away and keeps zero.

00:23.500 --> 00:29.000
The RGB frame, checkpoint, clustering seed, and validity filter stay fixed while the input representation changes.

00:29.000 --> 00:33.500
OSD gains are reported within the evaluated frozen pipeline and corruption condition.

00:33.500 --> 00:37.500
ProxFill is a post-acquisition input intervention with explicit scale, material, and pipeline limits.
""", encoding="utf-8")

print(out, out.stat().st_size, "duration", TOTAL, "seconds")
