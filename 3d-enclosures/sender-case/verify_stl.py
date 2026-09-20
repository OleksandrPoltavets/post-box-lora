"""Check the exported STLs, not the constants that made them.

sender_case.check() only proves the numbers agree with each other. It cannot catch an edit
that never landed — which happened: the board supports stayed as four 5 x 5 posts while every
number said "two edge rails". This reads the shapes back.

Run:  uv run --with build123d --with trimesh python verify_stl.py
"""

import struct
import sys

import trimesh

import sender_case as C


def triangles(path):
    d = open(path, "rb").read()
    n = struct.unpack("<I", d[80:84])[0]
    return [[struct.unpack("<3f", d[84 + k * 50 + 12 + j * 12: 84 + k * 50 + 24 + j * 12])
             for j in range(3)] for k in range(n)]


def section(tris, axis, value):
    """Points where the mesh crosses a plane."""
    out = []
    for t in tris:
        for i in range(3):
            a, b = t[i], t[(i + 1) % 3]
            if (a[axis] - value) * (b[axis] - value) < 0:
                s = (value - a[axis]) / (b[axis] - a[axis])
                out.append(tuple(a[m] + s * (b[m] - a[m]) for m in range(3)))
    return out


fails = []


def want(label, ok, detail=""):
    print(f"{'ok  ' if ok else 'FAIL'} {label}{'' if not detail else '  ' + detail}")
    if not ok:
        fails.append(label)


base, lid = triangles("sender-case-base.stl"), triangles("sender-case-lid.stl")

for name, path in (("base", "sender-case-base.stl"), ("lid", "sender-case-lid.stl")):
    m = trimesh.load(path)
    want(f"{name} is a closed solid", m.is_watertight and m.is_winding_consistent)

# the board's supports: exactly two uprights in the bay, on the edge strips
z = C.FLOOR + C.BOARD_POST_H / 2
bay_x0 = C.board_cx - C.BOARD_W / 2 - 0.05    # under the board only: the side ribs that
bay_x1 = C.board_cx + C.BOARD_W / 2 + 0.05    # locate it stand outside this band
xs = sorted({round(p[0], 2) for p in section(base, 2, z)
             if bay_x0 < p[0] < bay_x1
             and C.board_cy - C.BOARD_L / 2 < p[1] < C.board_cy + C.BOARD_L / 2})
groups = []
for x in xs:
    if groups and x - groups[-1][-1] < 1.0:
        groups[-1].append(x)
    else:
        groups.append([x])
want("board rests on two rails, not on posts", len(groups) == 2,
     f"found {len(groups)} uprights at x {[round(sum(g) / len(g), 2) for g in groups]}")
for g in groups:
    want("  each rail is the width it should be", abs((g[-1] - g[0]) - C.SUP_W) < 0.2,
         f"{g[-1] - g[0]:.2f} mm")

ys = sorted({round(p[1], 2) for p in section(base, 2, z)
             if abs(p[0] - (C.board_cx + C.BOARD_W / 2 - C.SUP_IN)) < 1.5
             and -C.INNER_L / 2 < p[1] < C.INNER_L / 2})
want("rails start clear of the busy USB end",
     ys and (ys[0] - (C.board_cy - C.BOARD_L / 2)) >= 8.0,
     f"{ys[0] - (C.board_cy - C.BOARD_L / 2):.2f} mm in")

# the LED window really goes through the lid
led_x = C.board_cx + C.LED_SIDE * (C.BOARD_W / 2 - C.LED_FROM_EDGE)
led_y = C.board_cy - C.BOARD_L / 2 + C.LED_FROM_USB
through = all(any(abs(p[0] - led_x) < 4 and abs(p[1] - led_y) < 5
                  for p in section(lid, 2, zz))
              for zz in (0.3, C.LID_T / 2, C.LID_T - 0.3))
want("LED window is open at every level of the lid", through)

# the USB opening matches the socket it serves
usb_z = C.FLOOR + C.BOARD_POST_H + C.PCB_T + C.USB_SOCKET_H / 2
pts = [p for p in section(base, 1, -C.OUT_L / 2 + 2.5)
       if abs(p[0] - C.board_cx) < 10 and abs(p[2] - usb_z) < 8]
if pts:
    h = max(p[2] for p in pts) - min(p[2] for p in pts)
    w = max(p[0] for p in pts) - min(p[0] for p in pts)
    want("USB opening is the size the socket needs",
         abs(w - C.USB_W) < 0.3 and abs(h - C.USB_H) < 0.3, f"{w:.2f} x {h:.2f} mm")
else:
    want("USB opening is the size the socket needs", False, "not found")

print()
if fails:
    sys.exit(f"{len(fails)} shape check(s) failed")
print("shapes agree with the numbers")
