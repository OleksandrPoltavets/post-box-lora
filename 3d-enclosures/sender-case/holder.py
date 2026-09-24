"""Ceiling holder for the sender case — screwed under the roof of the wooden letterbox.

Run:  uv run --with build123d python holder.py
Out:  sender-case-holder.stl

A snap-fit cradle. A ladder-frame plate goes against the ceiling on two countersunk wood
screws; two thin side walls hang from it, each with a hook along its bottom edge. The case
hangs LID DOWN, so the LED window and the lettering face the letterbox floor. Push it
straight up: the lid's long edges ride the hooks' 45 deg lead-ins, the walls spring apart,
and the hooks snap under the lid. To take it out, pull the two walls apart.

Both ends are open, so the USB port, the antenna and the reed jack stay free. Four
3.9 mm blocks inside the walls, just past the case's ends, stop it sliding along the holder. The
case's switch lever stands 1.3 mm proud of its cell-side wall, so that wall has a slot at
the lever, open at the bottom: the lever rises through it, and a finger reaches it there.

Everything is as thin as holds a 111.7 g case: 1.2 mm walls (three lines), a 2.0 mm plate
that just takes the countersinks, and windows wherever nothing bears.

Fits v1 and v2 alike: both cases have the same outside.

Exported standing on the USB end, which needs a brim: the end on the bed is only the thin
profile. Lying on the ceiling plate also prints with no supports, and is how it was sliced on
2026-09-24: the hooks' 3 mm catch faces overhang, and the walls bend across the layers at
about 0.55 % strain.
"""

import math

from build123d import *

import sender_case as V1
import sender_case_v2 as V2

# --- the case it holds ------------------------------------------------------
# the printed rev 2 case, measured closed with calipers. The model says 50.7 x 87.7 x 25.9.
# First reading 2026-09-23: 50.8 x 87.5 x 26.0. Re-measured 2026-09-24: 50.6 x 87.6 x 25.9,
# which is what the holder is sized to
CASE_W, CASE_L, CASE_H = 50.6, 87.6, 25.9
CASE_R = V1.R_SIDE                            # its vertical corners
LID_RIM = min(V1.R_EDGE, V1.LID_T / 3)        # the lid's rounded outer rim
# the switch lever, on the case's cell-side (-X) wall. The case hangs floor-up against the
# plate but keeps its own x, so the lever is on the holder's -X side
SW_PROUD = 1.3                                # measured on the printed case, 2026-09-24
SW_Z = V1.sw_z0 + V1.SW_L / 2 + V1.SW_SLOT_RISE   # lever slot centre, above the case floor
SW_FROM_USB = V1.sw_cy + V1.OUT_L / 2         # lever centre from the case's USB end
SW_ACT_W = V1.SW_ACT_H                        # the lever's width along the case

# --- holder -----------------------------------------------------------------
CLR = 0.25                                    # slack each side, and over the case's height
WALL_T = 1.2                                  # three lines at a 0.4 mm nozzle: the case weighs
                                              # 111.7 g, and a thin wall springs more easily
PLATE_T = 2.0                                 # against the ceiling; just takes the countersinks
HOOK_IN = 3.0                                 # how far each hook reaches in from its wall
HOOK_TIP = 0.8                                # flat tip below the catching face
END_M = 2.0                                   # stop blocks past each end of the case
STOP_IN = 3.9                                 # and how far they reach in from the wall: past
                                              # the case's 4 mm corner rounds, onto its flat end
                                              # faces, so it cannot slide along
JACK_X = V1.term_cx                           # the reed jack drilled into the built v1 case,
JACK_NUT_R = 4.6                              # where its reed slot was; nut ~8 mm across flats
FRAME = 2.5                                   # rails left along the plate and above the hooks
PLATE_RAIL = 3.0                              # plate rail beside each wall, inside
POST = 5.0                                    # posts between the wall windows
N_WIN = 4                                     # windows per wall
BAR = 10.0                                    # plate cross bar round each screw
MID_RIB = 4.0                                 # plate rib down the middle: standing up to print,
                                              # a plate window's top edge is a bridge, and the rib
                                              # halves it to about 20 mm
WIN_R = 2.0                                   # window corners
NOTCH_W = SW_ACT_W + 5.0                      # slot for the lever, along the case
NOTCH_ABOVE = 1.0                             # and how far it runs past the lever's top
R_PLATE, R_FOOT, R_INSIDE = 1.6, 0.5, 1.0     # rounds: plate's outer edges, wall feet, inside
WOOD_SCREW_D, WOOD_HEAD_D = 3.5, 7.0          # countersunk wood screws, 3.5 mm

IN_W = CASE_W + 2 * CLR
IN_H = CASE_H + CLR
IN_L = CASE_L + CLR
XI, XO = IN_W / 2, IN_W / 2 + WALL_T
Z_CATCH = PLATE_T + IN_H                      # the hooks' catching face, under the lid
Z_FOOT = Z_CATCH + HOOK_TIP + HOOK_IN         # the walls' bottom edge
TOTAL_L = IN_L + 2 * END_M
TOTAL_H = Z_FOOT
Y0 = END_M                                    # the case's USB end
SCREW_AT = (18.0, TOTAL_L - 18.0)
WIN_Y0, WIN_Y1 = END_M + 2.0, TOTAL_L - END_M - 2.0
WIN_L = (WIN_Y1 - WIN_Y0 - (N_WIN - 1) * POST) / N_WIN
win_ys = [WIN_Y0 + WIN_L / 2 + i * (WIN_L + POST) for i in range(N_WIN)]
SW_Y = Y0 + CLR / 2 + SW_FROM_USB             # the lever, along the holder
SW_TOP = PLATE_T + SW_Z - V1.SW_SLOT_L / 2    # the lever's highest point, nearest the plate


def edges_at(shape, x, z, tol=0.05):
    """Edges running along Y at a given (x, z) of the profile."""
    return shape.edges().filter_by(Axis.Y).filter_by(
        lambda e: abs(e.center().X - x) < tol and abs(e.center().Z - z) < tol)


def holder():
    # frame: x across, y along (USB end at y = 0), z from the ceiling (0) down to the feet.
    # The profile: plate, two walls, a hook on each with a 45 deg lead-in below it.
    pts = [(-XO, 0), (XO, 0), (XO, Z_FOOT), (XI, Z_FOOT),
           (XI - HOOK_IN, Z_FOOT - HOOK_IN), (XI - HOOK_IN, Z_CATCH), (XI, Z_CATCH),
           (XI, PLATE_T), (-XI, PLATE_T), (-XI, Z_CATCH), (-XI + HOOK_IN, Z_CATCH),
           (-XI + HOOK_IN, Z_FOOT - HOOK_IN), (-XI, Z_FOOT), (-XO, Z_FOOT)]
    # drawn in XY with y standing for z, extruded along Z, then turned so Z runs along y
    p = Pos(0, TOTAL_L, 0) * Rot(90, 0, 0) * extrude(Polygon(*pts, align=None), TOTAL_L)
    for sx in (-1, 1):
        p = fillet(edges_at(p, sx * XO, 0), R_PLATE)
        p = fillet(edges_at(p, sx * XO, Z_FOOT), R_FOOT)
        p = fillet(edges_at(p, sx * XI, PLATE_T), R_INSIDE)

    # stop blocks inside both walls, just past each end of the case
    for sx in (-1, 1):
        for y in (END_M / 2, TOTAL_L - END_M / 2):
            p += Pos(sx * (XI - STOP_IN / 2), y, (PLATE_T + Z_CATCH) / 2) * Box(
                STOP_IN, END_M, Z_CATCH - PLATE_T)

    # windows through both walls, between the plate rail and the hook rail
    wz0, wz1 = PLATE_T + FRAME, Z_CATCH - FRAME
    for y in win_ys:
        for sx in (-1, 1):
            w = Pos(sx * (XI + WALL_T / 2), y, (wz0 + wz1) / 2) * Box(
                WALL_T + 1.0, WIN_L, wz1 - wz0)
            p -= fillet(w.edges().filter_by(Axis.X), WIN_R)

    # the lever's slot in the -X wall, open at the bottom: the lever rises through it
    notch_z0 = SW_TOP - NOTCH_ABOVE
    p -= Pos(-(XO + XI - HOOK_IN) / 2, SW_Y, (notch_z0 + Z_FOOT + 1.0) / 2) * Box(
        WALL_T + HOOK_IN + 1.0, NOTCH_W, Z_FOOT + 1.0 - notch_z0)

    # the plate: a ladder of two rails and a middle rib, end bars and a bar round each screw
    px0, px1 = MID_RIB / 2, XI - PLATE_RAIL
    bars = [(0.0, END_M + 2.0)] + [(s - BAR / 2, s + BAR / 2) for s in SCREW_AT] + [
        (TOTAL_L - END_M - 2.0, TOTAL_L)]
    for (_, a), (b, _) in zip(bars[:-1], bars[1:]):
        for sx in (-1, 1):
            w = Pos(sx * (px0 + px1) / 2, (a + b) / 2, PLATE_T / 2) * Box(
                px1 - px0, b - a, PLATE_T + 0.4)
            p -= fillet(w.edges().filter_by(Axis.Z), WIN_R)

    # countersunk wood screw holes through the plate, from the case side
    hole_r = WOOD_SCREW_D / 2 + 0.25
    head_r = WOOD_HEAD_D / 2 + 0.25
    for y in SCREW_AT:
        p -= Pos(0, y, PLATE_T / 2) * Cylinder(hole_r, PLATE_T + 0.4)
        sink = head_r - hole_r
        p -= Pos(0, y, PLATE_T - sink / 2 + 0.01) * Cone(hole_r, head_r, sink)
    return p


def check():
    fails = []
    reach = HOOK_IN - CLR                     # how far a hook reaches under the lid
    led_in = CASE_W / 2 - (V1.board_cx + V1.BOARD_W / 2 - V1.LED_FROM_EDGE
                           + V1.LED_WIN_W / 2 + V1.LED_DISH_W)
    corner = CASE_R - math.sqrt(CASE_R ** 2 - (CASE_R - (STOP_IN - CLR)) ** 2)
    checks = [
        ("measured case within 0.3 mm of the model",
         0.3 - max(abs(CASE_W - V1.OUT_W), abs(CASE_L - V1.OUT_L),
                   abs(CASE_H - V1.BASE_H - V1.LID_T)), 0.0),
        ("v1 and v2 cases have the same outside",
         0.01 - max(abs(V1.OUT_W - V2.OUT_W), abs(V1.OUT_L - V2.OUT_L),
                    abs(V1.BASE_H + V1.LID_T - V2.BASE_H - V2.LID_T)), 0.0),
        ("hook catches flat lid past its rounded rim", reach - LID_RIM, 1.5),
        ("hook clear of the LED window", led_in - reach, 1.0),
        ("walls spring apart under 1 % strain",
         0.01 - 3 * reach * WALL_T / (2 * (Z_FOOT - PLATE_T) ** 2), 0.0),
        ("walls at least three lines", WALL_T - 3 * 0.4, -0.01),
        ("stop blocks hold the case to within 0.3 mm along",
         0.3 - (CLR + corner), 0.0),
        ("stop block clears the reed jack's nut on the v1 case",
         (XI - STOP_IN) - (CLR + JACK_X + JACK_NUT_R), 0.3),
        ("stop block clears the USB plug's dish",
         (XI - STOP_IN) - (CLR + V1.board_cx + V2.USB_DISH_W / 2), 0.3),
        ("lever slot runs past the lever's highest point", NOTCH_ABOVE, 0.8),
        ("lever slot stops short of the plate", (SW_TOP - NOTCH_ABOVE) - PLATE_T, 2.0),
        ("lever slot wide enough for the lever and a finger", NOTCH_W - SW_ACT_W, 4.0),
        ("lever slot misses the stop block", (SW_Y - NOTCH_W / 2) - END_M, 1.0),
        ("lever clears the wall by the slot, not by slack", SW_PROUD - CLR, 0.5),
        ("windows clear of the screw countersinks",
         BAR / 2 - (WOOD_HEAD_D / 2 + 0.25), 1.0),
        ("windows long enough to be worth it", WIN_L, 12.0),
        ("plate window bridges short enough to print", 25.0 - (XI - PLATE_RAIL - MID_RIB / 2), 0.0),
        ("wall window bridges short enough to print", 25.0 - (Z_CATCH - FRAME - PLATE_T - FRAME), 0.0),
        ("posts wide enough", POST - 3 * 0.4, 3.0),
        ("countersink leaves plate under it",
         PLATE_T - ((WOOD_HEAD_D / 2 + 0.25) - (WOOD_SCREW_D / 2 + 0.25)), 0.2),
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
    # print standing on the USB end: y becomes z
    export_stl(Rot(90, 0, 0) * holder(), "sender-case-holder.stl")
    print(f"holder {2 * XO:.1f} x {TOTAL_L:.1f} mm on the ceiling, hangs {TOTAL_H:.1f} mm")
