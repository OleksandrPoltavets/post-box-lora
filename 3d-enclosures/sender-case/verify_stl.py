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
# the first probe starts inside the cavity: the board's own USB end is BOARD_SINK deep in
# the end wall, so anything nearer than that is solid wall by design
probes = (C.BOARD_SINK + 1.0, 5.0, 8.0, 10.0, 20.0)
along = [[C.board_cx + C.BOARD_W / 2 - C.SUP_IN,
          C.board_cy - C.BOARD_L / 2 + d, z] for d in probes]
hits = mesh.contains(along)
want("seat starts about 9 mm in from the USB end",
     not any(hits[:3]) and all(hits[3:]),
     f"solid at 10 and 20 mm, hollow at {probes[0]:.0f}, 5 and 8 mm: {list(map(bool, hits))}")

# the board's USB end really has a pocket to slide into
sink_y = -C.INNER_L / 2 - C.BOARD_SINK / 2
sink = mesh.contains([[C.board_cx, sink_y, C.FLOOR + C.BOARD_POST_H + C.PCB_T / 2],
                      [C.board_cx, sink_y, C.FLOOR + C.BAT_RELIEF_FLOOR + 1.0],
                      [C.board_cx, sink_y, C.FLOOR + C.BAT_RELIEF_FLOOR / 2],
                      [C.board_cx + C.BOARD_W / 2 + 1.5, sink_y, C.FLOOR + 1.5]])
want("board pocket is open in the USB end wall", not bool(sink[0]))
# the battery socket hangs off the underside here, so the pocket floor is cut away for it
want("battery relief is open below the board pocket", not bool(sink[1]))
want("floor left under the battery relief", bool(sink[2]))
want("wall beside the battery relief is solid", bool(sink[3]))

# THE CELL AGAINST THE CLOSED LID, as an exact solid intersection.
# Probing points is not enough here: the lid lip bit 1.0 mm into the cell's far end for three
# prints and every point probe missed it, because the cell only reaches under the lip over its
# last 2 mm. build123d answers it exactly. The lid is modelled at z = 0 on the base's rim, so
# it has to be lifted by BASE_H to sit where it closes.
cell = (C.Pos(C.cell_cx, C.cell_cy, C.FLOOR + C.CELL_D / 2)
        * C.Rot(90, 0, 0) * C.Cylinder(C.CELL_D / 2, C.CELL_L))
clash = cell & (C.Pos(0, 0, C.BASE_H) * C.lid())
vol = clash.volume if clash.volume else 0.0
want("the closed lid never touches the cell", vol < 0.01, f"overlap {vol:.2f} mm3")

# the antenna pigtail passes through the divider beside the switch
div_x = C.cell_cx + C.BAY_W / 2 + C.DIVIDER / 2
past_y = C.ant_pass_cy + C.ANT_PASS_L / 2 + 1.5
passes = mesh.contains([[div_x, C.ant_pass_cy, C.FLOOR + 1.0],
                        [div_x, C.ant_pass_cy, C.FLOOR + C.DIVIDER_H - 0.5],
                        [div_x, -C.INNER_L / 2 + 0.3, C.FLOOR + 1.0],
                        [div_x, past_y, C.FLOOR + 1.0],
                        [div_x, past_y, C.FLOOR + C.DIVIDER_H - 0.5]])
want("antenna pass is open through the divider", not bool(passes[0]))
want("antenna pass is open to the top of the divider", not bool(passes[1]))
want("antenna pass reaches the end wall, leaving no fin", not bool(passes[2]))
# and it must not have eaten into that wall: probe the wall itself, beside the divider
want("USB end wall is whole beside the antenna pass",
     bool(mesh.contains([[div_x, -C.INNER_L / 2 - C.END_WALL / 2, C.FLOOR + 1.0]])[0]))
want("divider is solid past the antenna pass", bool(passes[3]))
want("divider is full height past the antenna pass", bool(passes[4]))

# the board name stands proud of the bay floor instead of being cut into it. Probe a grid
# over the letter block: some points land in a stroke and some between letters, so what we
# assert is that SOME are solid at letter height and NONE are solid above the letters.
name = mesh.contains([[C.board_cx, C.board_cy, C.FLOOR - 0.3]])
want("board name is not cut into the bay floor", bool(name[0]))
half = C.text_width("HTIT-WSL V3", C.PART_SIZE) / 2
grid_y = [C.board_cy - half + i * (2 * half) / 60 for i in range(61)]
grid_x = [C.board_cx + dx for dx in (-1.5, -0.5, 0.5, 1.5)]
at_letters = mesh.contains([[x, y, C.FLOOR + C.PART_RAISE / 2] for y in grid_y for x in grid_x])
above = mesh.contains([[x, y, C.FLOOR + C.PART_RAISE + 0.4] for y in grid_y for x in grid_x])
want("board name really stands proud of the floor", int(sum(at_letters)) > 0,
     f"{int(sum(at_letters))} of {len(at_letters)} probes land in a letter stroke")
want("nothing above the raised board name", not any(above))

# the button pockets are really cut into both bay walls, and only there
btn_y = C.board_cy - C.BOARD_L / 2 + (C.btn_y0 + C.btn_y1) / 2
btn_z = C.FLOOR + C.BOARD_POST_H + C.PCB_T + 1.0   # a button's own height
btn_pts = []
for sx in (-1, 1):
    x = C.board_cx + sx * (C.BOARD_BAY_W / 2 + C.BTN_POCKET_D / 2)
    btn_pts += [[x, btn_y, btn_z], [x, C.board_cy, btn_z]]
btn = mesh.contains(btn_pts)
want("button pocket is open in the cell-side bay wall", not bool(btn[0]))
want("bay wall is solid away from that pocket", bool(btn[1]))
want("button pocket is open in the outer bay wall", not bool(btn[2]))
want("outer bay wall is solid away from that pocket", bool(btn[3]))

# the pocket is open along its whole run, and the sink is wide enough for a button that
# lands inside it
ends, names = [], []
for sx, side in ((-1, "cell-side"), (1, "outer")):
    x = C.board_cx + sx * (C.BOARD_BAY_W / 2 + C.BTN_POCKET_D / 2)
    for d, where in ((C.btn_y0 + 0.3, "at the wall"), (C.btn_y1 - 0.3, "at its far end")):
        ends.append([x, C.board_cy - C.BOARD_L / 2 + d, btn_z])
        names.append(f"{side} button pocket is open {where}")
    ends.append([C.board_cx + sx * (C.BTN_SPAN / 2 - 0.3),
                 -C.INNER_L / 2 - C.BOARD_SINK / 2, btn_z])
    names.append(f"{side} button clears the sink pocket")
hit = mesh.contains(ends)
for i, n in enumerate(names):
    want(n, not bool(hit[i]))

# and the pocket is ROOFED: the wall above it is whole again, so the lid still has 2.4 mm
# of rim to sit on
# the cell side is the 12 mm divider, so it is whole up to ITS top, not to the rim
roof_y = C.board_cy - C.BOARD_L / 2 + (C.btn_y0 + C.btn_y1) / 2
xin = C.board_cx - (C.BOARD_BAY_W / 2 + C.BTN_POCKET_D / 2)
xout = C.board_cx + (C.BOARD_BAY_W / 2 + C.BTN_POCKET_D / 2)
# past the antenna notch, that is — the notch takes the whole divider out over its own 6 mm
div_y = max(roof_y, C.ant_pass_cy + C.ANT_PASS_L / 2 + 1.5)
roof = mesh.contains([[xin, div_y, C.btn_z1 + 1.0],
                      [xin, div_y, C.FLOOR + C.DIVIDER_H - 0.5],
                      [xout, roof_y, C.btn_z1 + 1.0],
                      [xout, roof_y, C.FLOOR + C.INNER_H - 1.0]])
want("cell-side pocket has a roof over it, past the notch", bool(roof[0]))
want("divider is whole up to its top, past the notch", bool(roof[1]))
want("outer pocket has a roof over it", bool(roof[2]))
want("outer wall is whole at the rim, so the lid still seats", bool(roof[3]))

# the end stop, the terminal nest and the antenna's straight run: probe the solid itself
board_top = C.FLOOR + C.BOARD_POST_H + C.PCB_T + 1.0
stop_mid = (C.stop_x0 + C.stop_x1) / 2
nest_x = C.TERM_L / 2 + C.NEST_CLR + C.NEST_RIB / 2
probe = mesh.contains([
    [stop_mid, C.stop_face + 1.0, board_top],          # 0 the stop itself
    [stop_mid, C.stop_face - 1.0, board_top],          # 1 where the board's end sits
    [C.term_cx, C.term_cy, C.FLOOR + 1.5],             # 2 where the block sits
    [C.term_cx - nest_x, C.term_cy, C.FLOOR + 1.5],    # 3 nest rib, antenna side
    [C.term_cx + nest_x, C.term_cy, C.FLOOR + 1.5],    # 4 nest rib, wall side
    [C.term_cx, C.stop_face + 2.0 + 0.3, C.FLOOR + 1.5],   # 5 just past the stop's back
    [C.term_cx, C.stop_face + 2.0 - 0.3, C.FLOOR + 1.5],   # 6 just inside the stop's back
])
want("end stop is solid where it holds the board", bool(probe[0]))
want("the board's own space is clear in front of it", not bool(probe[1]))
want("terminal nest is hollow where the block goes", not bool(probe[2]))
want("nest rib on the antenna side is solid", bool(probe[3]))
want("nest rib on the wall side is solid", bool(probe[4]))
want("no gap between the stop and the terminal",
     bool(probe[6]) and not bool(probe[5]))

# the antenna's stiff 19 mm must meet nothing at all
run = [[C.ant_cx + dx, C.INNER_L / 2 - d, C.ant_cz]
       for d in (1.0, 5.0, 10.0, 15.0, C.ANT_RUN - 0.5)
       for dx in (-C.ANT_BODY_D / 2 + 0.2, 0.0, C.ANT_BODY_D / 2 - 0.2)]
want("the antenna's 19 mm straight run is empty", not any(mesh.contains(run)))

# the lid rails: solid where they press the board's edge strips, absent over the LED window
lid_model = trimesh.load("sender-case-lid.stl")
lid_model.apply_transform(trimesh.transformations.rotation_matrix(3.14159265358979, [1, 0, 0]))
rail_z = -C.PRESS_PAD_H / 2
rail_pts, rail_names = [], []
for sx, side in ((-1, "cell-side"), (1, "wall-side")):
    x = C.board_cx + sx * (C.BOARD_W / 2 - C.RAIL_IN)
    rail_pts += [[x, (C.rail_y0 + C.rail_y1) / 2, rail_z],
                 [x, C.rail_y0 + 1.0, rail_z],
                 [x, C.rail_y1 - 1.0, rail_z],
                 [x, C.led_cy, rail_z]]
    rail_names += [f"{side} rail is solid at its middle",
                   f"{side} rail reaches its USB-end start",
                   f"{side} rail reaches its far end",
                   f"{side} rail stays off the LED window"]
rail_hit = lid_model.contains(rail_pts)
for i, name in enumerate(rail_names):
    want(name, (not bool(rail_hit[i])) if "stays off" in name else bool(rail_hit[i]))

# the LED window really goes through the lid
led_x = C.board_cx + C.LED_SIDE * (C.BOARD_W / 2 - C.LED_FROM_EDGE)
led_y = C.board_cy - C.BOARD_L / 2 + C.LED_FROM_USB
through = all(any(abs(p[0] - led_x) < 4 and abs(p[1] - led_y) < 5
                  for p in section(lid, 2, zz))
              for zz in (0.3, C.LID_T / 2, C.LID_T - 0.3))
want("LED window is open at every level of the lid", through)

# the lid's letters are cut exactly LID_ENGRAVE deep, measured off the exported solid: the
# lettered face lies on the bed at z = -LID_T, so the letter floors sit one step above it
faces = lid_mesh.triangles
flat = [t for t, n in zip(faces, lid_mesh.face_normals) if abs(n[2]) > 0.99]
want_z = -C.LID_T + C.LID_ENGRAVE
area = sum(trimesh.triangles.area([t]) [0] for t in flat
           if abs(t[:, 2].mean() - want_z) < 0.05)
want("lid letters are cut to the depth the model says", area > 20.0,
     f"{area:.0f} mm2 of floor at z={want_z:.2f}")
deeper = [t[:, 2].mean() for t in flat
          if -C.LID_T + 0.05 < t[:, 2].mean() < want_z - 0.05]
want("nothing on the lettered face is cut shallower or deeper than that",
     not deeper, "" if not deeper else f"levels at {sorted(set(round(z,2) for z in deeper))}")

# the USB opening matches the socket it serves
usb_z = C.FLOOR + C.BOARD_POST_H + C.PCB_T + C.USB_SOCKET_H / 2
# the window is tight on purpose: the insert holes sit less than 10 mm away in x and would
# otherwise be measured as part of the opening
pts = [p for p in section(base, 1, -C.OUT_L / 2 + 2.5)
       if abs(p[0] - C.board_cx) < 7 and abs(p[2] - usb_z) < 5]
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
