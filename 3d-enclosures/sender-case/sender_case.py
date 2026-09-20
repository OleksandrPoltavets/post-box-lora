"""Post-box LoRa sender case — Heltec Wireless Stick Lite V3 + one tabbed 18650.

Run:  uv run --with build123d python sender_case.py
Out:  sender-case-base.stl, sender-case-lid.stl

Every fit is a number below. After a test fit, change the number and re-run.
"""

from build123d import *

# --- parts we house -------------------------------------------------------
BOARD_L, BOARD_W, BOARD_H = 58.1, 22.6, 8.2   # HTIT-WSL_V3 datasheet, no headers
CELL_D, CELL_L = 18.5, 66.5                   # 18650 with tabs folded
GAP = 1.2                                     # clearance around each part

# --- shell ----------------------------------------------------------------
WALL, FLOOR, LID_T = 2.4, 2.4, 2.4
BAY_W = CELL_D + GAP                          # cell side
BOARD_BAY_W = BOARD_W + GAP                   # board side
DIVIDER = 2.0
INNER_W = BAY_W + DIVIDER + BOARD_BAY_W
INNER_L = max(CELL_L, BOARD_L) + GAP
INNER_H = CELL_D + 2.0                        # cell is the tall part; rest is wire room
OUT_W, OUT_L = INNER_W + 2 * WALL, INNER_L + 2 * WALL
BASE_H = FLOOR + INNER_H

# --- lid fit --------------------------------------------------------------
LIP_H, LIP_GAP = 3.0, 0.25                    # lip drops into the base opening
BOARD_POST_H = 2.0                            # lifts the board off the floor
PRESS_PAD_H = INNER_H - BOARD_POST_H - BOARD_H - 0.3   # lid pad holds the board down

# --- holes ----------------------------------------------------------------
REED_HOLE_D = 5.0                             # reed cable exit
ANTENNA_HOLE_D = 0.0                          # set to 6.5 for an external SMA bulkhead
SCREW_CLEAR_D, SCREW_PILOT_D = 3.2, 2.6       # M3 self-tapping
EAR, EAR_HOLE_INSET = 9.0, 4.5                # screw ears outside the walls

cell_cx = -(INNER_W / 2) + BAY_W / 2          # cell side sits at -X
board_cx = (INNER_W / 2) - BOARD_BAY_W / 2    # board side sits at +X
ear_at = [(x, y) for x in (-(OUT_W / 2 + EAR / 2), OUT_W / 2 + EAR / 2)
          for y in (-(OUT_L / 2 - EAR / 2), OUT_L / 2 - EAR / 2)]


def ears(height, hole_d):
    """Four screw tabs on the long walls, outside the sealed cavity."""
    solid = Part()
    for x, y in ear_at:
        solid += Pos(x, y, height / 2) * Box(EAR, EAR, height)
        solid += Pos(x - (EAR / 2) * (1 if x > 0 else -1), y, height / 2) * Box(EAR, EAR, height)
    for x, y in ear_at:
        hx = x - (EAR_HOLE_INSET - EAR / 2) * (1 if x > 0 else -1)
        solid -= Pos(hx, y, height / 2) * Cylinder(hole_d / 2, height + 1)
    return solid


def base():
    p = Pos(0, 0, BASE_H / 2) * Box(OUT_W, OUT_L, BASE_H)
    p += ears(BASE_H, SCREW_PILOT_D)
    p -= Pos(0, 0, FLOOR + INNER_H / 2) * Box(INNER_W, INNER_L, INNER_H)
    # divider between cell and board, low enough to pass wires over
    p += Pos(cell_cx + BAY_W / 2 + DIVIDER / 2, 0, FLOOR + 6) * Box(DIVIDER, INNER_L, 12)
    # posts under the board
    for sx in (-1, 1):
        for sy in (-1, 1):
            p += Pos(board_cx + sx * (BOARD_BAY_W / 2 - 4),
                     sy * (BOARD_L / 2 - 4),
                     FLOOR + BOARD_POST_H / 2) * Box(5, 5, BOARD_POST_H)
    # end stops so the board cannot slide along the bay
    for sy in (-1, 1):
        p += Pos(board_cx, sy * (BOARD_L / 2 + GAP / 2 + 1.5),
                 FLOOR + 4) * Box(BOARD_BAY_W, 3, 8)
    # reed cable exit, cell end wall
    p -= Pos(cell_cx, -OUT_L / 2, FLOOR + INNER_H - REED_HOLE_D) * Rot(90, 0, 0) * Cylinder(
        REED_HOLE_D / 2, 3 * WALL)
    if ANTENNA_HOLE_D:
        p -= Pos(board_cx, OUT_L / 2, FLOOR + INNER_H - 7) * Rot(90, 0, 0) * Cylinder(
            ANTENNA_HOLE_D / 2, 3 * WALL)
    return p


def lid():
    p = Pos(0, 0, LID_T / 2) * Box(OUT_W, OUT_L, LID_T)
    p += ears(LID_T, SCREW_CLEAR_D)
    p += Pos(0, 0, -LIP_H / 2) * Box(INNER_W - 2 * LIP_GAP, INNER_L - 2 * LIP_GAP, LIP_H)
    p -= Pos(0, 0, -LIP_H / 2) * Box(INNER_W - 2 * LIP_GAP - 2 * WALL,
                                     INNER_L - 2 * LIP_GAP - 2 * WALL, LIP_H)
    # rails that press the board's bare long edges onto its posts.
    # They stay off the USB socket and the spring antenna in the middle.
    if PRESS_PAD_H > 0.4:
        for sx in (-1, 1):
            p += Pos(board_cx + sx * (BOARD_BAY_W / 2 - 1.5), 0, -PRESS_PAD_H / 2) * Box(
                3, BOARD_L - 12, PRESS_PAD_H)
    return p


if __name__ == "__main__":
    export_stl(base(), "sender-case-base.stl")
    export_stl(lid(), "sender-case-lid.stl")
    print(f"outer {OUT_W:.1f} x {OUT_L:.1f} mm, base {BASE_H:.1f} mm high, "
          f"lid {LID_T:.1f} mm + {LIP_H:.1f} mm lip, press pad {PRESS_PAD_H:.1f} mm")
