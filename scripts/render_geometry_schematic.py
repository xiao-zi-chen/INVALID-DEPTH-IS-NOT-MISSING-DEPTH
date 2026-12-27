"""Render a clearly labelled 3-D schematic for the ProxFill case video.

This is an explanatory model, not a sensor capture. It uses the paper's
reported gate and donor distances as labels while keeping the geometry itself
visibly marked as schematic.
"""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "site" / "assets" / "geometry-schematic.png"
OUT.parent.mkdir(parents=True, exist_ok=True)
DOC_OUT = ROOT / "docs" / "assets" / "geometry-schematic.png"
DOC_OUT.parent.mkdir(parents=True, exist_ok=True)
COMPACT_OUT = ROOT / "site" / "assets" / "geometry-schematic-compact.png"
DOC_COMPACT_OUT = ROOT / "docs" / "assets" / "geometry-schematic-compact.png"

plt.rcParams["font.family"] = "DejaVu Sans"
fig = plt.figure(figsize=(16, 9), dpi=160, facecolor="#F7F9F7")
ax = fig.add_subplot(111, projection="3d", facecolor="#F7F9F7")
ax.set_proj_type("persp")

teal = "#008070"
teal_light = "#3DC5AC"
orange = "#CC6623"
ink = "#0F2327"
muted = "#5C7074"
grid = "#C8D9D6"

# A compact camera frame at the origin and an organized depth surface at z=1.
cam = np.array([0.0, 0.0, 0.0])
surface_x = np.linspace(-0.42, 0.42, 11)
surface_y = np.linspace(-0.27, 0.27, 8)
X, Y = np.meshgrid(surface_x, surface_y)
Z = 1.0 + 0.05 * np.sin(3 * X) + 0.03 * np.cos(4 * Y)

# Draw the measured surface and a small local neighbourhood.
for i in range(X.shape[0]):
    ax.plot(X[i], Y[i], Z[i], color=grid, lw=0.8, alpha=0.85)
for j in range(X.shape[1]):
    ax.plot(X[:, j], Y[:, j], Z[:, j], color=grid, lw=0.8, alpha=0.85)
ax.scatter(X.ravel(), Y.ravel(), Z.ravel(), s=9, c=teal_light, alpha=0.82, depthshade=False)

# The reported local donor and target values are represented on the schematic.
q = np.array([-0.218, -0.120, 1.045])
p = np.array([-0.158, -0.092, 1.035])
r = np.array([-0.058, -0.075, 1.025])
zero = np.array([0.0, 0.0, 0.0])

def ray(point, color, lw=2.3, alpha=0.85, ls="-"):
    ax.plot([cam[0], point[0]], [cam[1], point[1]], [cam[2], point[2]], color=color, lw=lw, alpha=alpha, ls=ls)

ray(q, teal, lw=2.6)
ray(p, teal_light, lw=2.0, alpha=0.55)
ray(r, orange, lw=2.0, alpha=0.65, ls="--")
ax.scatter(*q, s=115, c=teal, edgecolors="white", linewidths=1.5, depthshade=False)
ax.scatter(*p, s=135, c=teal_light, edgecolors="white", linewidths=1.8, depthshade=False)
ax.scatter(*r, s=135, facecolors="white", edgecolors=orange, linewidths=2.4, depthshade=False)
ax.scatter(*zero, s=150, c=orange, marker="X", linewidths=1.2, edgecolors="white", depthshade=False)

# A small image-plane grid behind the camera makes the pixel-to-ray connection explicit.
plane_z = 0.12
plane_x = np.linspace(-0.17, 0.17, 8)
plane_y = np.linspace(-0.12, 0.12, 6)
for x in plane_x:
    ax.plot([x, x], [plane_y[0], plane_y[-1]], [plane_z, plane_z], color=grid, lw=0.7, alpha=0.75)
for y in plane_y:
    ax.plot([plane_x[0], plane_x[-1]], [y, y], [plane_z, plane_z], color=grid, lw=0.7, alpha=0.75)

ax.scatter(*cam, s=120, c=ink, marker="^", depthshade=False)
ax.text(cam[0] - 0.03, cam[1] - 0.04, cam[2] - 0.08, "camera origin", color=ink, fontsize=10)
ax.text(q[0] - 0.06, q[1] - 0.05, q[2] + 0.05, "q  measured donor", color=teal, fontsize=11, weight="bold")
ax.text(p[0] - 0.03, p[1] + 0.03, p[2] + 0.05, "p  target", color=teal, fontsize=11, weight="bold")
ax.text(r[0] + 0.02, r[1] - 0.03, r[2] - 0.07, "r  distant target", color=orange, fontsize=11, weight="bold")
ax.text(zero[0] + 0.04, zero[1] + 0.02, zero[2] + 0.04, "zero XYZ", color=orange, fontsize=11, weight="bold")

ax.set_xlim(-0.32, 0.34)
ax.set_ylim(-0.27, 0.27)
ax.set_zlim(-0.04, 1.16)
ax.view_init(elev=18, azim=-63)
ax.set_position([0.06, 0.12, 0.88, 0.73])
ax.set_axis_off()

fig.text(0.055, 0.92, "Post-acquisition geometry: a local donor stays on the measured surface", fontsize=22, color=ink, weight="bold")
fig.text(0.055, 0.875, "GEOMETRIC SCHEMATIC · values taken from the ProxFill OSD analysis", fontsize=11, color=muted, weight="bold")
fig.text(0.055, 0.075, "p: d(p,q)=5.79 px ≤ τ=8 px  →  copy X(q)     |     r: d(r,q)=8.59 px > τ  →  retain zero", fontsize=13, color=ink)
fig.text(0.055, 0.035, "The model is an explanatory rendering. It is not a recovered sensor scan or a new measurement.", fontsize=10, color=muted)

plt.savefig(OUT, dpi=160, facecolor=fig.get_facecolor(), bbox_inches="tight", pad_inches=0.04)
fig.savefig(DOC_OUT, dpi=160, facecolor=fig.get_facecolor(), bbox_inches="tight", pad_inches=0.04)
plt.close(fig)
# The full figure is useful for the paper and video. The web layout uses a
# tighter crop so the geometric construction remains legible at card width.
for source, destination in ((OUT, COMPACT_OUT), (DOC_OUT, DOC_COMPACT_OUT)):
    with Image.open(source) as image:
        image.crop((500, 300, 1800, 1050)).save(destination, optimize=True)
print(OUT)
