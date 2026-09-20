"""Check the exported STLs, not the constants that made them.

sender_case.check() only proves the numbers agree with each other. It cannot catch an edit
that never landed — which happened: the board supports stayed as four 5 x 5 posts while every
number said "two edge rails". This reads the shapes back.

Run:  uv run --with build123d --with trimesh --with rtree python verify_stl.py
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


def unroll(tris):
    """The lid exports rolled 180 deg for printing; put it back in model coordinates."""
    return [[[v[0], -v[1], -v[2]] for v in t] for t in tris]


base = triangles("sender-case-base.stl")
lid = unroll(triangles("sender-case-lid.stl"))

for name, path in (("base", "sender-case-base.stl"), ("lid", "sender-case-lid.stl")):
    m = trimesh.load(path)
    want(f"{name} is a closed solid", m.is_watertight and m.is_winding_consistent)

# the parts must land print-side-down when a slicer drops them on the bed
lid_mesh = trimesh.load("sender-case-lid.stl")
want("lid exports ready to print, lettered face down",
     abs(lid_mesh.bounds[0][2] - (-C.LID_T)) < 0.01,
     f"lowest point z={lid_mesh.bounds[0][2]:.2f}, lettered face is at z={-C.LID_T:.2f}")
base_mesh = trimesh.load("sender-case-base.stl")
want("base exports ready to print, open side up",
     abs(base_mesh.bounds[0][2]) < 0.01,
     f"lowest point z={base_mesh.bounds[0][2]:.2f}")

# the board's seat: solid under both edge strips, hollow under the middle where the
# battery socket and its SMD parts hang. Tested by asking the mesh, not by counting edges.
mesh = trimesh.load("sender-case-base.stl")
z = C.FLOOR + C.BOARD_POST_H / 2
probe_y = C.sup_cy
edges = [(C.board_cx - C.BOARD_W / 2 + C.SUP_IN, "cell-side edge"),
         (C.board_cx + C.BOARD_W / 2 - C.SUP_IN, "wall-side edge")]
inside = mesh.contains([[x, probe_y, z] for x, _ in edges]
                       + [[C.board_cx, probe_y, z],
                          [C.board_cx, C.board_cy - C.BOARD_L / 2 + 4.0, z]])
want("seat is solid under the board's cell-side edge", bool(inside[0]))
want("seat is solid under the board's wall-side edge", bool(inside[1]))
want("nothing under the middle of the board", not bool(inside[2]))
want("nothing under the battery socket at the USB end", not bool(inside[3]))

# and the seat starts clear of that busy end
along = [[C.board_cx + C.BOARD_W / 2 - C.SUP_IN,
          C.board_cy - C.BOARD_L / 2 + d, z] for d in (2.0, 5.0, 8.0, 10.0, 20.0)]
hits = mesh.contains(along)
want("seat starts about 9 mm in from the USB end",
     not any(hits[:3]) and all(hits[3:]),
     f"solid at 10 and 20 mm, hollow at 2, 5 and 8 mm: {list(map(bool, hits))}")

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
