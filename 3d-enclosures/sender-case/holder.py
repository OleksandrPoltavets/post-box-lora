"""Ceiling holder for the sender case — screwed under the roof of the wooden letterbox.

Run:  uv run --with build123d python holder.py
Out:  sender-case-holder.stl

A C-channel: a plate against the ceiling, two side walls, and a lip on each that holds the
lid's long edges. The case hangs LID DOWN, so the LED window and the lettering face the
letterbox floor. It slides in USB end first, against a closed end wall. The service end
stays open: the antenna and the reed cables leave there. At the open end, the last 30 mm of
each lip is cut free of its wall into a spring tongue with a hook on its tip. The case's
lid pushes both tongues down as it slides in, and at the end the hooks spring up behind the
lid and lock it. To take the case out, pull the two tongue tips down and slide it out.

Fits v1 and v2 alike: both cases have the same outside.

Prints standing on its closed end, with no supports: everything else is the same C profile
all the way up, and the screw holes are small horizontal holes. The tongues then bend across
the layers, which is why they are long: 30 mm keeps the strain under 1 %.
"""

from build123d import *

import sender_case as V1
import sender_case_v2 as V2

# --- the case it holds ------------------------------------------------------
# the printed rev 2 case, measured closed with calipers 2026-09-23. The model says
# 50.7 x 87.7 x 25.9: the print came out 0.1 wider, 0.2 shorter and 0.1 taller
CASE_W, CASE_L, CASE_H = 50.8, 87.5, 26.0

# --- holder -----------------------------------------------------------------
CLR = 0.25                                    # slack each side, and over the case's height
# thin on purpose: the built case weighs 111.7 g (2026-09-23). 1.6 mm is four lines at a 0.4 mm nozzle
PLATE_T = 2.4                                 # against the ceiling; takes the countersinks
SIDE_T = 1.6
LIP_W, LIP_T = 3.0, 1.6                       # under the lid's long edges. The lid's screw
                                              # heads sit 4.5 mm in and flush, so a lip may
                                              # cover them
END_T = 1.6                                   # the closed wall at the USB end
TONGUE_L = 30.0                               # the free end of each lip, at the open end
SLOT_W = 0.6                                  # cut between the tongue and its wall
HOOK_H = 2.0                                  # how far the hook stands above the lip. The lid's
                                              # rim is rounded 1.0 mm, so it catches 1.0 mm of
                                              # flat end face
HOOK_FLAT, HOOK_RAMP = 1.0, 2.0               # the hook's top, and its 45 deg lead-in
END_SLACK = 0.3                               # case end to the hook's catching face
R_OUT = 2.0                                   # outside: the long edges on the ceiling side
R_LID = 1.0                                   # and on the lid side: under the 1.6 mm wall, so the
                                              # wall beside each tongue keeps a flat foot
R_END = 0.8                                   # outside at the closed end. Larger here meshes with
                                              # holes where it meets the long rounds
R_OPEN = 0.8                                  # outside at the open end: more would eat the tongues
R_IN = 1.0                                    # inside, along the channel. The case's own rims are
                                              # rounded 1.0 (lid) and 1.2 mm (base), so it still
                                              # sits flat
WOOD_SCREW_D, WOOD_HEAD_D = 3.5, 7.0          # countersunk wood screws, 3.5 mm
SCREW_AT = (20.0, 70.0)                       # along the channel, from the closed end

IN_W = CASE_W + 2 * CLR
IN_H = CASE_H + CLR
IN_L = CASE_L + CLR                           # closed end to the case's service end
OUT_W = IN_W + 2 * SIDE_T
HOOK_Y = END_T + IN_L + END_SLACK             # the hooks' catching face
TOTAL_L = HOOK_Y + HOOK_FLAT + HOOK_RAMP      # the channel ends where the lead-in does
TONGUE_W = LIP_W - SLOT_W
TOTAL_H = PLATE_T + IN_H + LIP_T


def holder():
    # frame: x across, y along (closed end at y = 0), z down from the ceiling side is not
    # used — z = 0 is the plate's outer face, the case floor sits at z = PLATE_T
    p = Pos(0, TOTAL_L / 2, TOTAL_H / 2) * Box(OUT_W, TOTAL_L, TOTAL_H)
    long = p.edges().filter_by(Axis.Y).group_by(Axis.Z)
    p = fillet(long[0], R_OUT)
    p = fillet(p.edges().filter_by(Axis.Y).group_by(Axis.Z)[-1], R_LID)
    p = fillet(p.edges().group_by(Axis.Y)[0], R_END)       # the closed end
    p = fillet(p.edges().group_by(Axis.Y)[-1], R_OPEN)     # the open end
    cavity = Pos(0, TOTAL_L / 2 + END_T / 2 + 1.0, PLATE_T + IN_H / 2) * Box(
        IN_W, TOTAL_L + 2.0, IN_H)
    p -= fillet(cavity.edges().filter_by(Axis.Y), R_IN)
    # open the lid side between the lips, and the whole lip band past the case
    p -= Pos(0, TOTAL_L / 2 + END_T / 2, PLATE_T + IN_H + LIP_T / 2) * Box(
        IN_W - 2 * LIP_W, TOTAL_L, LIP_T + 0.2)

    # spring tongues: free the last TONGUE_L of each lip from its wall with a slot through
    # the lip band, then put a hook on each tip. The hook's catching face looks back at the
    # case; its lead-in faces the open end.
    lip_z = PLATE_T + IN_H + LIP_T / 2
    for sx in (-1, 1):
        p -= Pos(sx * (IN_W / 2 - SLOT_W / 2), TOTAL_L - TONGUE_L / 2 + 0.1, lip_z) * Box(
            SLOT_W, TONGUE_L + 0.2, LIP_T + 0.2)
        tx = sx * (IN_W / 2 - SLOT_W - TONGUE_W / 2)
        hook = Pos(tx, HOOK_Y + HOOK_FLAT / 2, PLATE_T + IN_H - HOOK_H / 2) * Box(
            TONGUE_W, HOOK_FLAT, HOOK_H)
        # 45 deg lead-in: one quarter of a diamond, from the hook's top down to the lip at
        # the open end
        y0, z0 = HOOK_Y + HOOK_FLAT, PLATE_T + IN_H
        d = HOOK_H * 2 ** 0.5
        diamond = Pos(tx, y0, z0) * Rot(45, 0, 0) * Box(TONGUE_W, d, d)
        quarter = Pos(tx, y0 + HOOK_RAMP / 2, z0 - HOOK_H / 2) * Box(
            TONGUE_W, HOOK_RAMP, HOOK_H)
        p += hook + (diamond & quarter)

    # countersunk wood screw holes through the plate, from the case side
    for y in SCREW_AT:
        p -= Pos(0, y, PLATE_T / 2) * Cylinder(WOOD_SCREW_D / 2 + 0.25, PLATE_T + 0.2)
        sink = (WOOD_HEAD_D + 0.5 - WOOD_SCREW_D) / 2
        p -= Pos(0, y, PLATE_T - sink / 2 + 0.01) * Cone(
            WOOD_SCREW_D / 2 + 0.25, WOOD_HEAD_D / 2 + 0.25, sink)
    return p


def check():
    fails = []
    checks = [
        ("measured case within 0.3 mm of the model",
         0.3 - max(abs(CASE_W - V1.OUT_W), abs(CASE_L - V1.OUT_L),
                   abs(CASE_H - V1.BASE_H - V1.LID_T)), 0.0),
        ("v1 and v2 cases have the same outside",
         0.01 - max(abs(V1.OUT_W - V2.OUT_W), abs(V1.OUT_L - V2.OUT_L),
                    abs(V1.BASE_H + V1.LID_T - V2.BASE_H - V2.LID_T)), 0.0),
        ("lip clear of the LED window",
         (CASE_W / 2 - (V1.board_cx + V1.BOARD_W / 2 - V1.LED_FROM_EDGE + V1.LED_WIN_W / 2
                        + V1.LED_DISH_W)) - (LIP_W - CLR), 1.0),
        ("lip wide enough to hold", LIP_W - CLR - V1.R_EDGE, 1.0),
        ("inside rounding no bigger than the case's rims", min(V1.R_EDGE, V1.LID_T / 3) - R_IN, 0.0),
        ("outside rounding leaves the wall whole", SIDE_T + LIP_T - R_OUT, 1.0),
        ("wall beside a tongue keeps a flat foot", SIDE_T - R_LID, 0.4),
        ("open-end rounding leaves the lip whole", LIP_T - R_OPEN, 0.8),
        ("hook catches flat lid face past its rounded rim",
         HOOK_H - min(V1.R_EDGE, V1.LID_T / 3), 0.8),
        ("hook clear of the case's service-end wall, not only its lid",
         V1.LID_T - HOOK_H, 0.5),
        ("tongue wide enough to print", TONGUE_W - 2 * 0.4, 1.2),
        ("tongue bends under 1 % strain",
         0.01 - 3 * HOOK_H * LIP_T / (2 * TONGUE_L ** 2), 0.0),
        ("countersunk head stays inside the plate",
         PLATE_T - (WOOD_HEAD_D + 0.5 - WOOD_SCREW_D) / 2, 0.3),
    ]
    for label, value, lo in checks:
        good = value >= lo
        print(f"{'ok  ' if good else 'FAIL'} {label}: {value:+.2f} mm (want >= {lo})")
        if not good:
            fails.append(label)
    if fails:
        raise SystemExit("holder check failed")


if __name__ == "__main__":
    check()
    # print standing on the closed end: y becomes z
    export_stl(Rot(90, 0, 0) * holder(), "sender-case-holder.stl")
    print(f"holder {OUT_W:.1f} x {TOTAL_L:.1f} mm on the ceiling, hangs {TOTAL_H:.1f} mm")
