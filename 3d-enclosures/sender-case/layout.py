"""Draw the case layout as a labelled top view.

Run:  uv run --with build123d --with matplotlib python layout.py
Out:  layout.png
"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch

import sender_case as C

fig, ax = plt.subplots(figsize=(7, 10))


def rect(cx, cy, w, l, label, color, z=1, ls="-"):
    ax.add_patch(Rectangle((cx - w / 2, cy - l / 2), w, l, facecolor=color,
                           edgecolor="black", lw=1.0, ls=ls, alpha=0.75, zorder=z))
    ax.text(cx, cy, label, ha="center", va="center", fontsize=8, zorder=z + 1)


# shell
ax.add_patch(FancyBboxPatch((-C.OUT_W / 2 + C.R_SIDE, -C.OUT_L / 2 + C.R_SIDE),
                            C.OUT_W - 2 * C.R_SIDE, C.OUT_L - 2 * C.R_SIDE,
                            boxstyle=f"round,pad={C.R_SIDE}", facecolor="#eeeeee",
                            edgecolor="black", lw=1.5, zorder=0))
ax.add_patch(Rectangle((-C.INNER_W / 2, -C.INNER_L / 2), C.INNER_W, C.INNER_L,
                       facecolor="white", edgecolor="black", lw=1.0, zorder=0))

# contents
rect(C.cell_cx, C.cell_cy, C.CELL_D, C.CELL_L, "18650\ntabbed\n66.5 mm", "#ffd9b3")
rect(C.cell_cx + C.BAY_W / 2 + C.DIVIDER / 2, 0, C.DIVIDER, C.INNER_L, "", "#cccccc")
rect(C.board_cx, C.board_cy, C.BOARD_W, C.BOARD_L,
     "Heltec Stick Lite V3\n58.1 x 22.6 x 8.2", "#b3d9ff")
term_cy = C.INNER_L / 2 - C.TERM_W / 2 - 0.6
rect(C.term_cx, term_cy, C.TERM_L, C.TERM_W, "KF301\npins snipped", "#b3ffcc")
rect(-C.INNER_W / 2 + C.SW_D / 2, C.sw_cy, C.SW_D, C.SW_H, "switch", "#ffb3b3")

# openings
ax.add_patch(FancyBboxPatch((C.term_cx - (C.REED_SLOT_W - C.REED_SLOT_H) / 2,
                             C.OUT_L / 2 - C.REED_SLOT_H / 2),
                            C.REED_SLOT_W - C.REED_SLOT_H, C.REED_SLOT_H,
                            boxstyle=f"round,pad={C.REED_SLOT_H / 2}", facecolor="white",
                            edgecolor="red", lw=1.5, zorder=3))
ax.text(C.term_cx - 6, C.OUT_L / 2 + 2.5, "reed slot 7 x 4", fontsize=8, color="red", ha="right")
ax.text(-C.OUT_W / 2 - 1, C.sw_cy - 5, "switch lever\n(vertical slot)", fontsize=8,
        color="red", ha="center")
rect(C.board_cx, -C.OUT_L / 2, C.USB_W, 3.0, "", "#ffffff")
ax.text(C.board_cx, -C.OUT_L / 2 - 3.5, "USB-C 13 x 7.5", fontsize=8, ha="center", color="red")
led_x = C.board_cx + C.LED_SIDE * (C.BOARD_W / 2 - C.LED_FROM_EDGE)
led_y = C.board_cy - C.BOARD_L / 2 + C.LED_FROM_USB
ax.add_patch(Rectangle((led_x - C.LED_WIN_W / 2, led_y - C.LED_WIN_L / 2),
                       C.LED_WIN_W, C.LED_WIN_L, facecolor="none", edgecolor="green",
                       lw=1.5, zorder=4))
ax.text(led_x + 4, led_y, "LED window\n(in lid)", fontsize=8, color="green", va="center")
ax.add_patch(Circle((C.ant_cx, C.OUT_L / 2), C.ANT_SMA_D / 2, facecolor="white",
                    edgecolor="red", lw=1.5, zorder=4))
ax.annotate("", xy=(C.ant_cx, C.INNER_L / 2 - C.ANT_RUN), xytext=(C.ant_cx, C.INNER_L / 2),
            arrowprops=dict(arrowstyle="<->", color="red"), zorder=5)
ax.text(C.ant_cx + 2, C.INNER_L / 2 - C.ANT_RUN / 2, f"SMA 6.5 mm\n{C.ANT_RUN:.0f} mm run",
        fontsize=8, color="red")

for x, y in C.screw_xy:
    ax.add_patch(Circle((x, y), C.INSERT_D / 2, facecolor="#999999", edgecolor="black", zorder=4))
ax.text(-C.SCREW_DX, -C.OUT_L / 2 + 1.0, "M1.6 insert", fontsize=7, ha="center", va="bottom")

ax.set_xlim(-C.OUT_W / 2 - 12, C.OUT_W / 2 + 14)
ax.set_ylim(-C.OUT_L / 2 - 10, C.OUT_L / 2 + 10)
ax.set_aspect("equal")
ax.set_title(f"sender case, looking into the open base — "
             f"{C.OUT_W:.1f} x {C.OUT_L:.1f} x {C.BASE_H + C.LID_T:.1f} mm", fontsize=10)
ax.set_xlabel("x (mm)")
ax.set_ylabel("y (mm)")
ax.grid(alpha=0.25)
plt.tight_layout()
plt.savefig("layout.png", dpi=110)
print("layout.png")
