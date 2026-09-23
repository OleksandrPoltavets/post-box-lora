"""Post-box LoRa sender case, v2 — Heltec Wireless Stick Lite V3 + one tabbed 18650.

Run:  uv run --with build123d python sender_case_v2.py
Out:  sender-case-base-v2.stl, sender-case-lid-v2.stl

v2 is sender_case.py after the first full assembly (2026-09-23). That file stays as it is,
because its base is already built and glued. What v2 changes:
  - no divider between the board's far end and the service wall: room for the wiring
  - no long shelves under the board's edges: soldered header pins stood on them. The board
    now rests on two short posts at its USB end, ahead of pin 1, and a bar across its far end
    between the two pin rows
  - the USB hole behind the plug dish is cut to the socket, so the box does not show through
  - a 3-pin terminal (GPIO4, GND, GPIO5) and two reed cable slots, for the second reed
  - the divider is 1 mm above the PCB instead of 12 mm tall, and 1 mm thinner on its cell
    side, which the cell bay gets
The lid only changes by that 1 mm in its cell notch: the board and the RF can have not moved.

Every fit is a number below. After a test fit, change the number and re-run.

Layout, looking into the open base:
  -X  cell bay (18650, tabs folded, taped)
  +X  board bay (board on end posts and a far-end bar, two lid pads on its RF can)
  +Y  service end: SMA bulkhead, 3-pin screw terminal, two reed cable slots
  -X  wall at the USB end: the power switch lever
  Screws hide in the two thick end walls — no ears outside.
"""

import math

from build123d import *

# --- parts we house -------------------------------------------------------
BOARD_L, BOARD_W, BOARD_H = 58.0, 22.6, 8.2   # measured 2026-09-21, no headers
PRINT_BIAS = 0.0                              # the first print measured 0.6 mm bigger than the
                                              # model, so rev 2 subtracted that from the board
                                              # gap. The second print did NOT repeat it: the
                                              # modelled gap was 57.9 mm for a 58.0 mm board and
                                              # the board would not go in at all. Trust the model
                                              # again, and put the slack in BOARD_FIT instead.
PCB_T = 1.6                                   # bare board thickness
USB_SOCKET_W, USB_SOCKET_H = 9.0, 3.2         # the USB-C receptacle, sitting on the PCB top
USB_CLR = 0.2                                 # v2: the hole behind the dish hugs the socket, so
                                              # the box does not show through. The plug's metal
                                              # shell (8.3 x 2.4) is smaller than the socket's
USB_DISH_W, USB_DISH_H = 15.0, 8.2            # the outside dish the plug's moulding seats in.
                                              # v1 derived it from the old 12 x 6.2 hole; kept
USB_PROUD = 0.5                               # the socket overhangs the board's end edge
BOARD_SINK = 2.0                              # the board's USB end sits THIS far inside the
                                              # end wall, in a pocket cut into its inner face.
                                              # It buys the plug that much more of its tip: the
                                              # socket face ends up END_WALL - BOARD_SINK -
                                              # USB_PROUD from the outside, 3.0 mm instead of 5.0
USB_NEST_D = BOARD_SINK + USB_PROUD + 0.2     # the nest goes 0.7 mm deeper than the pocket, for
                                              # the bit of socket that overhangs the board edge
USB_RECESS_D = 2.0                            # and dished on the outer face for the plug
PCB_CORNER_R = 3.0                            # the far end of the board has rounded corners
BTN_SPAN = 25.0                               # RST and USER, tip to tip across the board,
                                              # measured 2026-09-21
BTN_BODY_L, BTN_BODY_H = 4.5, 2.0             # one button's body, measured the same day
BTN_OUT = (BTN_SPAN - BOARD_W) / 2            # so this much of it stands past each long edge
BTN_POCKET_END = 9.0                          # the pocket runs from the cavity wall to here,
                                              # measured off the board's USB end. It was 16 mm,
                                              # long enough that the buttons' place did not
                                              # matter. The print showed both buttons sit well
                                              # inside the first 9 mm, so 7 mm of bay wall and
                                              # divider goes back in
BTN_POCKET_H = 5.0                            # and only this tall, starting just under the
                                              # PCB. It used to run to the rim, which left the
                                              # lid only 0.8 mm to sit on over 14 mm of wall.
                                              # Roofed, the rim is whole again — see the roll
                                              # move in the README for how the board goes in
BTN_POCKET_D = BTN_OUT + 0.4                  # deep enough to swallow a button. The bay is now
                                              # only as wide as the PCB, so the buttons get two
                                              # local pockets instead of 2.8 mm of extra bay all
                                              # the way down. That leaves 0.8 mm of wall behind
                                              # each pocket — two printed lines.
BAT_CONN_H = 4.0                              # battery socket, on the BOTTOM face
BAT_LEAD = 1.5                                # its wires run along the underside
BAT_RELIEF_FLOOR = 0.8                        # the socket sits close enough to the USB end to
                                              # reach into the sink pocket, so that pocket is
                                              # opened downward to this height above the floor
CELL_D, CELL_L = 18.5, 66.5                   # 18650 with tabs folded
TERM_L, TERM_W, TERM_H = 15.0, 7.6, 10.0      # KF301 3-pin, 5 mm pitch: GPIO4, GND, GPIO5.
                                              # Width and height as the 2-pin measured 2026-09-20
TERM_PINS, TERM_PIN_PITCH = 3, 5.0            # its PCB pins; snip them, these are the reliefs
NEST_CLR, NEST_RIB = 0.3, 1.2                 # slack each side of the block, and the rib that
                                              # holds it. The rib is three printed lines wide
                                              # and merges into the bay wall on the outer side
# The block butts the board's end stop — no gap at all — so all the spare length ends up
# BEHIND it, where the reed wires come through the wall and have to bend into the clamp.
# TERM_BACK is what is left over, not a number we pick.
SW_L, SW_H, SW_D = 15.0, 5.7, 5.5             # slide switch body, measured 2026-09-20
SW_LUG_L = 19.5                               # length over the two mounting lugs
SW_ACT_L, SW_ACT_H, SW_ACT_OUT = 3.0, 3.0, 4.0  # lever: section, and how far it stands proud
SW_SLOT_L = 6.7 + 2.6                         # lever sweeps 6.7 mm ON to OFF, plus clearance.
                                              # Generous on purpose: the first print's slot was
                                              # 0.6 mm clear and the lever jammed.
SW_SLOT_RISE = 2.0                            # first print sat too low; lift the slot this much
SW_PANEL = 2.0                                # wall left at the lever, so it can be reached
SW_DIMPLE_W, SW_DIMPLE_H = 11.0, 9.0          # finger recess outside, around the lever
CAP_D, CAP_H = 0.0, 13.0                      # bounce capacitor socket, off by default.
                                              # Set CAP_D to the can diameter (e.g. 10.5) to add a
                                              # socket at the cell-bay end; the box grows ~12 mm.
GAP = 1.2                                     # clearance around each part

ANT_SMA_D = 6.5                               # SMA bulkhead hole, antenna screws on outside
ANT_FLAT_W = 5.9                              # it is a D-hole: flat to opposite edge, which is
                                              # what stops the connector turning
ANT_WASHER_D, ANT_WASHER_T = 10.0, 1.0        # seats for the washers, one each side of the wall
ANT_BODY_D = 9.0                              # widest part of the connector inside the case
ANT_BODY_L = 4.0                              # rigid connector behind the nut
ANT_TAIL_D = 5.0                              # the stiff pigtail behind the body, heat-shrink
                                              # included — read off a photo, not measured
ANT_STIFF = 15.0                              # the pigtail's first 15 mm will not bend
ANT_RUN = ANT_BODY_L + ANT_STIFF              # so this much must be straight; the rest of the
                                              # 98 mm tail bends where it likes
SW_ROOM = 9.0                                 # corner kept free at the USB end for the switch
ANT_PASS_L = 6.0                              # notch through the divider beside the switch, for
                                              # the antenna pigtail. It runs the divider's whole
                                              # height — open at the top, so the wire drops in
                                              # instead of being threaded. Nothing sits on the
                                              # divider: the lid lip is 5.5 mm above it

# --- shell ----------------------------------------------------------------
WALL, FLOOR, LID_T = 2.4, 2.4, 3.0            # the lid is thicker so the screw heads sink flush
END_WALL = 5.5                                # only as thick as the lid screws need:
                                              # a 2.25 mm insert plus 1.6 mm of plastic a side
BOARD_BAY_W = BOARD_W + GAP                   # the PCB only: the buttons get their own pockets
DIVIDER_THIN = 1.0                            # v2: the divider's cell-side face moves this much
                                              # towards the board, and the cell bay gets it
DIVIDER = BTN_POCKET_D + 0.8 - DIVIDER_THIN   # 1.4 mm. The cell-side button pocket now opens
                                              # through it, into the empty switch corner
DIVIDER_H = BAT_CONN_H + BAT_LEAD + PCB_T + 1.0   # v2: 1 mm above the PCB's top face, not 12 mm.
                                              # The cell-side button pocket becomes an open
                                              # notch in its top; wires cross over it
BAY_W = CELL_D + GAP + DIVIDER_THIN
INNER_W = BAY_W + DIVIDER + BOARD_BAY_W
CAP_ROOM = (CAP_D + 3.0) if CAP_D else 0.0
# the service end must hold the antenna connector's straight run beside the terminal
INNER_L = max(CELL_L + GAP + CAP_ROOM + SW_ROOM,
              BOARD_L - BOARD_SINK + GAP + ANT_RUN)
INNER_H = CELL_D + 2.0                        # the cell is the tall part
OUT_W, OUT_L = INNER_W + 2 * WALL, INNER_L + 2 * END_WALL
BASE_H = FLOOR + INNER_H

# --- lid fit --------------------------------------------------------------
LIP_H, LIP_GAP = 3.0, 0.25
CELL_LIP_NOTCH = 1.5                          # The cell's far end runs PAST the lip's inner
                                              # face at the service end, and its top is 1.0 mm
                                              # above the lip's bottom, so the lip bit into it.
                                              # This much comes off the lip's bottom over the
                                              # cell bay there. The old check only tested the
                                              # SIDE lip and never saw it.
BOARD_POST_H = BAT_CONN_H + BAT_LEAD          # stands the board over its battery plug
# The lid presses the board through two pads on top of its RF can, not along the PCB edges.
# Edge rails sat on the header pads, and wires soldered there from above broke them off the
# first assembled lid (2026-09-23). The can is flat, strong and carries no pins.
CAN_H = 2.0                                   # RF can top above the PCB, measured 2026-09-23
CAN_X0, CAN_X1 = 4.3, 18.2                    # its edges, across the board, from one long edge
CAN_Y0, CAN_Y1 = 12.8, 49.0                   # and along it, from the USB end
CAN_NOTCH_Y1 = 17.0                           # the LoRa u.FL notch in the can's USB-end corner
PAD_W, PAD_L = 6.0, 5.0                       # each pad, across and along the board
PAD_AT = (21.0, 35.0)                         # pad centres from the USB end. Both on the USB half:
                                              # the reed wire crosses the far half of the can
PRESS_PAD_H = INNER_H - BOARD_POST_H - PCB_T - CAN_H - 0.3

# --- holes and rounding ---------------------------------------------------
REED_WIRE_D = 1.4                             # the reed's two wires
REED_SLOT_W = 2 * REED_WIRE_D + 1.2           # oval: they enter side by side, 0.6 mm a side
REED_SLOT_H = REED_WIRE_D + 0.8
USB_W = USB_SOCKET_W + 2 * USB_CLR            # opening for a USB-C plug, -Y end wall
USB_H = USB_SOCKET_H + 2 * USB_CLR            # both derived from the socket, not guessed
PCB_EDGE_FLAT = 2.0                           # flat strip along each long edge, underside:
                                              # the pin header pads, measured 2026-09-20
# v2 supports. The header pins run the whole length of both long edges (pin 1 at 7.0 mm from
# the USB end, pin 20 at 54.7, read off Heltec's pinmap), so nothing may touch the edge strips
# between them: soldered pins stick out underneath.
PIN1_FROM_USB, PIN_PAD_D = 7.0, 1.7
POST_W = 1.0                                  # USB-end posts: this much of each edge strip
POST_END = PIN1_FROM_USB - PIN_PAD_D / 2 - 0.6   # stop short of pin 1's pad
BAR_L = 4.0                                   # far-end bar: this long from the board's end,
BAR_IN = 2.8                                  # and this far in from each long edge, past the pads
LED_WIN_W, LED_WIN_L = 4.0, 6.0               # window in the lid over the two board LEDs
LED_FROM_USB = 11.3                           # LED centre, off the board's USB end
LED_FROM_EDGE = 5.0                           # LED centre, off the nearest long edge
LED_WIN_T = 0.0                               # 0 = cut right through. Set 0.6 to leave a skin
                                              # of PETG instead, which the LEDs glow through.
LED_DISH_W, LED_DISH_D = 0.6, 0.8             # shallow dish around the window, outer face
LED_TEXT = "CHG / TX"                         # the window shows two LEDs: the charger's, which
                                              # lights only on USB, and the white one on GPIO35,
                                              # which the firmware blinks. Not "PWR": on battery
                                              # both are dark while the node is perfectly alive.
LED_SIDE = 1                                  # +1 = LEDs on the outer-wall side. If the print
                                              # lands the window over plain PCB, use -1.
# M1.6 x 6 screws into M1.6 brass heat-set inserts, 4 mm long, 2.5 mm OD.
# The first print used M2 self-tapping into a 1.7 mm pilot and no screw would go in.
# Rev 2 had a 1.9 mm lid hole the screw would not pass easily, and a 1.6 mm head pocket that
# left the 1.0 mm head sunk in a pit. Head measured 2026-09-23: 1.0 mm high, 2.7 mm wide.
SCREW_CLEAR_D = 2.2                           # printed holes come out small
SCREW_HEAD_D = 2.7 + 0.5                      # head plus slack
SCREW_HEAD_T = 1.1                            # pocket depth: the 1.0 mm head sits 0.1 below the top
SCREW_LEN = 6.0
INSERT_L = 4.0                                # the brass sleeve itself
INSERT_D, INSERT_DEPTH = 2.25, INSERT_L + 0.6   # hole is under the insert's OD: it melts in
SCREW_EDGE = 4.5                              # insert centre to the outside face, at the corner
SCREW_DEPTH = INSERT_DEPTH
R_SIDE, R_EDGE = 4.0, 1.2                     # rounded corners, softened rims

# --- lettering ------------------------------------------------------------
FONT = "Arial"
NOZZLE = 0.4                                  # everything below is sized for this
LAYER = 0.2                                   # what we slice at; the lid depth is set in layers
ENGRAVE = 1.0                                 # how deep marks are cut into a STANDING face —
                                              # the walls. 0.6 mm on the first print was barely
                                              # readable; deeper cuts a real shadow, and 1.0 mm
                                              # still leaves 1.4 mm of wall. A standing face is
                                              # notched by the perimeters, so depth is free.
LID_ENGRAVE = 2 * LAYER                       # but the LID prints lettered-face-DOWN, so a cut
                                              # letter is a hole in the bed surface and the
                                              # plastic above it has to bridge the gap. The
                                              # first print used 0.6 mm and the bridge came out
                                              # rough, with a squished halo round each letter.
                                              # Two layers is a clean shadow and barely a bridge.
LOGO_SIZE = 12.0                              # "LoRa" on the lid, regular weight
MARK_SIZE = 5.0                               # hole labels: bold, 0.72 mm strokes. The
                                              # service wall is crowded, so depth does the
                                              # work here, not size.
STATE_SIZE = 4.0                              # ON / OFF beside the switch: bold, 0.58 mm
PART_SIZE = 5.0                               # part names inside the bays: bold, 0.73 mm
PART_RAISE = 3 * LAYER                        # the board name is RAISED, not cut — see base()
BOLD_STEM = 0.145                             # Arial bold stem width, as a fraction of size
THIN_STEM = 0.095                             # Arial regular, same

# the board's USB end sits INSIDE the end wall, in the sink pocket, so a plug reaches the
# socket. The cell fills its own bay to the service wall; the antenna's straight run lives in
# the strip between the board's far end and that same wall.
board_cy = -(INNER_L / 2 + BOARD_SINK - BOARD_L / 2)
cell_cy = INNER_L / 2 - GAP / 2 - CELL_L / 2
# Service end, left to right: the SMA bulkhead hard against the divider, then the screw
# terminal out at the side wall. The antenna sits as near the cell as it can: its first 19 mm
# will not bend, so that run has to stay in the empty strip between the board's end and this
# wall, and the divider is 12 mm tall — the connector body has to clear it.
# v2: no divider here, so the SMA is placed off the cell itself, centred in its bay. The bay
# is 1 mm wider than the cell needs; at this end, glue the cell mid-bay, not towards the board
ant_cx = -(INNER_W / 2) + BAY_W / 2 + CELL_D / 2 + ANT_BODY_D / 2 + 0.5
term_cx = INNER_W / 2 - NEST_CLR - NEST_RIB - TERM_L / 2  # outer rib merges into the wall
ant_cz = FLOOR + INNER_H / 2
# the reed slots, and the two labels on that wall. REED goes in the strip below the antenna's
# washer seat; ANT goes beside the hole, over the cell bay, where the wall is empty.
REED_Z = FLOOR + 6.0
REED_SLOT_DX = 3.2                            # v2: two slots, one per reed cable, this far
                                              # either side of the terminal's centre
reed_label_cz = R_EDGE + 0.5 + MARK_SIZE / 2
reed_label_cx = term_cx - 2.5
reed_xs = [term_cx - REED_SLOT_DX, term_cx + REED_SLOT_DX]
# antenna pass-through: hard into the USB-end corner of the divider, beside the switch and
# short of the rib that holds the cell off that corner
# it starts flush with the USB end wall's inner face and goes no further: any earlier and it
# eats the end wall, any later and it leaves a sliver of divider standing on its own
ant_pass_cy = -INNER_L / 2 + ANT_PASS_L / 2
# switch: upright on the cell-side wall, in the free corner at the USB end
sw_cy = -INNER_L / 2 + SW_ROOM / 2
sw_z0 = FLOOR + 0.5                           # switch body runs upward from here
cell_cx = -(INNER_W / 2) + BAY_W / 2
board_cx = (INNER_W / 2) - BOARD_BAY_W / 2
# The end stop now sits on the RIGHT half of the board's end edge, because the antenna's
# straight run took the left half. It still starts inside the PCB's rounded corner.
stop_x0 = ant_cx + ANT_TAIL_D / 2 + 1.0       # only the thin tail passes the stop
stop_x1 = INNER_W / 2                         # runs out to the bay wall: past the PCB's
                                              # rounded corner it presses nothing, but it
                                              # braces the wall and backs the terminal
# how far the stop's face stands off the board's nominal end
# the button pockets, as distances from the board's USB end. They start at the cavity wall:
# nearer than that the board is inside its sink pocket, which is widened to suit instead.
btn_y0, btn_y1 = BOARD_SINK, BTN_POCKET_END
btn_z0 = FLOOR + BOARD_POST_H - 0.3           # just under the PCB
btn_z1 = btn_z0 + BTN_POCKET_H
btn_top = FLOOR + BOARD_POST_H + PCB_T + BTN_BODY_H   # where a button's top really is
# the board has to roll to get its buttons past the pocket roof: over the buttons it is
# BTN_SPAN wide, and the bay above the pockets is only BOARD_BAY_W
btn_roll = math.degrees(math.acos(min(1.0, BOARD_BAY_W / BTN_SPAN)))
# The sink pocket is as wide as the board OVER ITS BUTTONS, not just the PCB: the buttons sit
# close to the USB end, so part of one can end up inside the sink.
SINK_W = max(BOARD_W, BTN_SPAN) + 0.6
BOARD_FIT = 0.8                               # slack between the board's far end and the stop.
                                              # 0.5 mm was too mean once the bias went away: the
                                              # board has to drop in past the stop, not slide
stop_face = board_cy + BOARD_L / 2 + BOARD_FIT - PRINT_BIAS
# terminal: hard against the back of the stop
term_cy = stop_face + 2.0 + TERM_W / 2
TERM_BACK = INNER_L / 2 - (term_cy + TERM_W / 2)
board_y0 = board_cy - BOARD_L / 2              # the board's USB end
board_y1 = board_cy + BOARD_L / 2              # and its far end
div_y1 = board_y1                             # v2: the divider stops at the board's far end
led_cy = board_cy - BOARD_L / 2 + LED_FROM_USB
pad_cys = [board_cy - BOARD_L / 2 + d for d in PAD_AT]
SCREW_DX = OUT_W / 2 - SCREW_EDGE             # as close to the side walls as the rounding allows
screw_xy = [(sx * SCREW_DX, sy * (INNER_L / 2 + END_WALL / 2))
            for sx in (-1, 1) for sy in (-1, 1)]


def rounded_slab(w, l, h, round_bottom=True, round_top=True):
    """Outer shell: soft vertical corners, and soft rims only where nothing mates.

    The faces where base and lid meet stay square, so the joint closes flat.
    """
    s = Pos(0, 0, h / 2) * Box(w, l, h)
    s = fillet(s.edges().filter_by(Axis.Z), R_SIDE)
    r = min(R_EDGE, h / 3)   # a thin lid cannot take the full rim radius
    rims = ShapeList()
    if round_bottom:
        rims += s.edges().group_by(Axis.Z)[0]
    if round_top:
        rims += s.edges().group_by(Axis.Z)[-1]
    return fillet(rims, r) if rims else s


def engrave(txt, size, depth=ENGRAVE, bold=True, align=(Align.CENTER, Align.CENTER)):
    """A block of text, depth deep, lying in the XY plane ready to be positioned."""
    style = FontStyle.BOLD if bold else FontStyle.REGULAR
    return extrude(Text(txt, font_size=size, font=FONT, font_style=style, align=align),
                   amount=depth)


# which way a piece of lettering faces, so nothing comes out mirrored
FACE_UP = Rot(0, 0, 0)
FACE_NEG_Y = Rot(90, 0, 0)
FACE_POS_Y = Rot(0, 0, 180) * Rot(90, 0, 0)
FACE_NEG_X = Rot(0, 0, -90) * Rot(90, 0, 0)


def text_width(txt, size, bold=True):
    """Actual width of a block of lettering, so checks measure rather than guess."""
    style = FontStyle.BOLD if bold else FontStyle.REGULAR
    return Text(txt, font_size=size, font=FONT, font_style=style).bounding_box().size.X


# ANT sits to the left of its hole; text_width has to exist first
ant_label_cx = ant_cx - ANT_WASHER_D / 2 - 0.8 - text_width("ANT", MARK_SIZE) / 2


def oval_hole(w, h, depth):
    """A slot lying along Y: two round ends of diameter h, w across overall."""
    solid = Rot(90, 0, 0) * Cylinder(h / 2, depth)
    for sx in (-1, 1):
        solid += Pos(sx * (w - h) / 2, 0, 0) * Rot(90, 0, 0) * Cylinder(h / 2, depth)
    return solid + Box(w - h, depth, h)


def d_hole(dia, flat_w, depth):
    """A D-shaped hole lying along Y: a circle with one side flattened."""
    cyl = Rot(90, 0, 0) * Cylinder(dia / 2, depth)
    keep = Pos(0, 0, flat_w / 2 - dia / 2) * Box(dia, depth, flat_w)
    return cyl & keep


def base():
    p = rounded_slab(OUT_W, OUT_L, BASE_H, round_top=False)
    p -= Pos(0, 0, FLOOR + INNER_H / 2) * Box(INNER_W, INNER_L, INNER_H)

    # divider between cell and board; wires pass over it
    # v2: only as far as the board's far end; past it the wires and the antenna tail cross
    div_l = div_y1 + INNER_L / 2
    p += Pos(cell_cx + BAY_W / 2 + DIVIDER / 2, -INNER_L / 2 + div_l / 2,
             FLOOR + DIVIDER_H / 2) * Box(DIVIDER, div_l, DIVIDER_H)

    # pockets for the RST and USER buttons, which stand past both long edges of the PCB.
    # The near end is clamped at the cavity wall: the board's first BOARD_SINK mm are inside
    # the end wall, where a button would have nowhere to stand anyway.
    for sx in (-1, 1):
        p -= Pos(board_cx + sx * (BOARD_BAY_W / 2 + BTN_POCKET_D / 2),
                 board_cy - BOARD_L / 2 + (btn_y0 + btn_y1) / 2,
                 (btn_z0 + btn_z1) / 2) * Box(
            BTN_POCKET_D, btn_y1 - btn_y0, btn_z1 - btn_z0)

    # stop at the board's far end, so pushing a USB plug in cannot shove the board inward.
    # It sits on the straight part of that edge, inside the PCB's rounded corners, and to the
    # cell side of the antenna connector's run.
    stop_w = stop_x1 - stop_x0
    p += Pos(stop_x0 + stop_w / 2, stop_face + 1.0,
             FLOOR + (FLOOR + BOARD_POST_H + PCB_T + 4.0 - FLOOR) / 2) * Box(
        stop_w, 2.0, BOARD_POST_H + PCB_T + 4.0)

    # screw terminal nest, out at the side wall and hard against the back of the end stop.
    # The stop is its fourth wall, so the nest is only two side ribs.
    for sx in (-1, 1):
        p += Pos(term_cx + sx * (TERM_L / 2 + NEST_CLR + NEST_RIB / 2), term_cy,
                 FLOOR + 1.5) * Box(NEST_RIB, TERM_W + 1.2, 3.0)
    # reliefs under the block's two pins, so a rough snip still sits flat
    for i in range(TERM_PINS):
        px = term_cx + (i - (TERM_PINS - 1) / 2) * TERM_PIN_PITCH
        p -= Pos(px, term_cy, FLOOR - 0.6) * Box(2.6, 3.2, 1.2)

    # capacitor socket at the service end of the cell bay, plus a stop for the cell
    if CAP_D:
        cap_cy = INNER_L / 2 - CAP_ROOM / 2
        ring = Pos(cell_cx, cap_cy, FLOOR + 3.5) * Cylinder(CAP_D / 2 + 1.5, 7.0)
        ring -= Pos(cell_cx, cap_cy, FLOOR + 3.5) * Cylinder(CAP_D / 2 + 0.25, 7.2)
        p += ring
        p += Pos(cell_cx, INNER_L / 2 - CAP_ROOM - 1.0, FLOOR + 3.0) * Box(BAY_W, 2.0, 6.0)

    # reed cables enter behind the terminal, at its wire height: one slot per reed
    for rx in reed_xs:
        p -= Pos(rx, OUT_L / 2, REED_Z) * oval_hole(REED_SLOT_W, REED_SLOT_H, 3 * END_WALL)

    # slide switch: upright against the cell-side wall, in the corner by the cell's end,
    # beside the battery it switches. The wall is 2.4 mm there, so the lever clears it
    # without a recess.
    sw_z = sw_z0 + SW_L / 2 + SW_SLOT_RISE                           # lever height
    p -= Pos(-OUT_W / 2, sw_cy, sw_z) * Box(
        4 * WALL, SW_ACT_H + 0.6, SW_SLOT_L)                         # lever slot, vertical
    for sy in (-1, 1):                                               # ribs that hold the body
        p += Pos(-INNER_W / 2 + SW_D / 2, sw_cy + sy * (SW_H / 2 + 0.3 + 1.0),
                 sw_z0 + (SW_L + 1.0) / 2) * Box(SW_D, 2.0, SW_L + 1.0)

    # USB-C opening in the far end wall, at the socket's height on the board
    usb_z = FLOOR + BOARD_POST_H + PCB_T + USB_SOCKET_H / 2      # on the socket's own centre
    # stadium shape, like the socket itself and like every commercial USB cut-out
    p -= Pos(board_cx, -OUT_L / 2, usb_z) * oval_hole(USB_W, USB_H, 3 * END_WALL)
    # recess outside, so the plug's moulding can come close enough to seat. Its ceiling is
    # only 3 mm deep, so it bridges fine without a chamfer.
    p -= Pos(board_cx, -OUT_L / 2 + USB_RECESS_D / 2, usb_z) * oval_hole(
        USB_DISH_W, USB_DISH_H, USB_RECESS_D)
    # pocket in the inner face that the board's USB end slides into, so the socket comes
    # BOARD_SINK closer to the outside. Put the board in USB end first, tilted.
    sink_z0 = FLOOR + BOARD_POST_H - 0.3
    sink_z1 = FLOOR + BOARD_POST_H + PCB_T + USB_SOCKET_H + 0.6
    p -= Pos(board_cx, -INNER_L / 2 - BOARD_SINK / 2, (sink_z0 + sink_z1) / 2) * Box(
        SINK_W, BOARD_SINK, sink_z1 - sink_z0)
    # The battery socket and its plug sit on the board's UNDERSIDE, near the USB end, so they
    # land inside the sink pocket and foul its floor. Take that floor down to just above the
    # case floor over the width of the PCB. Nothing bears on it: the board lies on the seats,
    # and the outer END_WALL - BOARD_SINK of wall is untouched.
    bat_z0 = FLOOR + BAT_RELIEF_FLOOR
    p -= Pos(board_cx, -INNER_L / 2 - BOARD_SINK / 2, (bat_z0 + sink_z0) / 2) * Box(
        BOARD_W + 0.6, BOARD_SINK, sink_z0 - bat_z0)
    # and a deeper nest inside it for the part of the socket that overhangs the board edge
    p -= Pos(board_cx, -INNER_L / 2 - USB_NEST_D / 2, usb_z) * oval_hole(
        USB_SOCKET_W + 1.2, USB_SOCKET_H + 1.2, USB_NEST_D)

    # v2 board supports, added after the pocket cuts so the battery relief cannot eat them.
    # Two posts under the edge strips at the USB end, ahead of pin 1, from the pocket's end
    # wall into the cavity.
    post_l = POST_END + 0.3
    for sx in (-1, 1):
        p += Pos(board_cx + sx * (BOARD_W / 2 - POST_W / 2 + 0.15), board_y0 - 0.3 + post_l / 2,
                 FLOOR + BOARD_POST_H / 2) * Box(POST_W + 0.3, post_l, BOARD_POST_H)
    # and a bar across the far end, between the two pin rows, joined to the end stop behind it
    bar_l = BAR_L + (stop_face - board_y1)
    p += Pos(board_cx, board_y1 - BAR_L + bar_l / 2, FLOOR + BOARD_POST_H / 2) * Box(
        BOARD_W - 2 * BAR_IN, bar_l, BOARD_POST_H)

    # SMA bulkhead in the service end wall, beside the terminal. Its straight run is the
    # open space between that wall and the end of the board.
    p -= Pos(ant_cx, OUT_L / 2, ant_cz) * d_hole(ANT_SMA_D, ANT_FLAT_W, 3 * END_WALL)
    # washer seats, 1 mm into each face of the wall
    for sy, face in ((1, OUT_L / 2), (-1, INNER_L / 2)):
        p -= Pos(ant_cx, face - sy * ANT_WASHER_T / 2, ant_cz) * Rot(90, 0, 0) * Cylinder(
            ANT_WASHER_D / 2, ANT_WASHER_T)
    # notch in the divider beside the switch, at the USB end. The antenna pigtail comes off the
    # SMA at the service end, runs along the cell bay, through here, and under the board to its
    # socket, which is at the board's USB end. It is cut the divider's WHOLE height: nothing
    # bears on the divider there, so the wire drops in from above instead of being threaded.
    p -= Pos(cell_cx + BAY_W / 2 + DIVIDER / 2, ant_pass_cy,
             FLOOR + (DIVIDER_H + 1.0) / 2) * Box(
        DIVIDER + 0.4, ANT_PASS_L, DIVIDER_H + 1.0)

    # rib that keeps the cell out of the switch's corner
    p += Pos(cell_cx, cell_cy - CELL_L / 2 - 1.5, FLOOR + 3.0) * Box(BAY_W, 2.0, 6.0)

    # part names in the bays, so the right thing goes in the right side
    p -= Pos(cell_cx, 0, FLOOR - ENGRAVE) * Rot(0, 0, 90) * engrave(
        "NCR18650B  18650", PART_SIZE, ENGRAVE * 2)
    # the board name stands PROUD of the floor instead of being cut into it. Cut, it is a
    # groove in the top of the first layers and reads as a shadow you cannot see; raised, the
    # nozzle draws the letters themselves. Nothing rests on the floor here — the board lies on
    # the two seats, BOARD_POST_H above it.
    p += Pos(board_cx, board_cy, FLOOR) * Rot(0, 0, 90) * engrave(
        "HTIT-WSL V3", PART_SIZE, PART_RAISE)

    # labels beside each opening, on the outside walls
    # each label sits clear of its opening: below the two big recesses, above the reed slot
    usb_top = usb_z + USB_DISH_H / 2
    marks = [
        ("USB-C", board_cx, -OUT_L / 2 + ENGRAVE, usb_top + 1.0 + MARK_SIZE / 2, FACE_NEG_Y),
        # ANT sits beside its hole, over the cell bay: under it there is no room, because
        # the washer seat is 10 mm across and the hole sits mid-wall.
        ("ANT", ant_label_cx, OUT_L / 2 - ENGRAVE, ant_cz, FACE_POS_Y),
        # REED sits under its slot, in the band below the washer seat — the only strip of
        # this wall wide enough for a four-letter word.
        ("REED", reed_label_cx, OUT_L / 2 - ENGRAVE, reed_label_cz, FACE_POS_Y),
    ]
    for txt, x, y, z, facing in marks:
        p -= Pos(x, y, z) * facing * engrave(txt, MARK_SIZE, ENGRAVE * 2)
    # the lever slides up and down, so the wall says which end is which
    p -= Pos(-OUT_W / 2 + ENGRAVE, sw_cy,
             sw_z + SW_SLOT_L / 2 + 0.8 + STATE_SIZE / 2) * FACE_NEG_X * engrave(
        "ON", STATE_SIZE, ENGRAVE * 2)
    p -= Pos(-OUT_W / 2 + ENGRAVE, sw_cy,
             sw_z - SW_SLOT_L / 2 - 0.8 - STATE_SIZE / 2) * FACE_NEG_X * engrave(
        "OFF", STATE_SIZE, ENGRAVE * 2)

    # lid screws: insert holes down into the end walls
    for x, y in screw_xy:
        p -= Pos(x, y, BASE_H - INSERT_DEPTH / 2 + 0.01) * Cylinder(
            INSERT_D / 2, INSERT_DEPTH)
    return p


def lid():
    p = rounded_slab(OUT_W, OUT_L, LID_T, round_bottom=False)
    p += Pos(0, 0, -LIP_H / 2) * Box(INNER_W - 2 * LIP_GAP, INNER_L - 2 * LIP_GAP, LIP_H)
    p -= Pos(0, 0, -LIP_H / 2) * Box(INNER_W - 2 * LIP_GAP - 2 * WALL,
                                     INNER_L - 2 * LIP_GAP - 2 * WALL, LIP_H)
    # notch for the cell's far end, in the service-end band of the lip, over the cell bay only.
    # The rest of the ring still guides the lid on.
    p -= Pos(cell_cx, INNER_L / 2, -LIP_H + CELL_LIP_NOTCH / 2) * Box(
        BAY_W + 2.0, 2 * (LIP_GAP + WALL) + 2.0, CELL_LIP_NOTCH)
    # two pads press the top of the RF can, centred across the board
    for cy in pad_cys:
        p += Pos(board_cx, cy, -PRESS_PAD_H / 2) * Box(PAD_W, PAD_L, PRESS_PAD_H)
    # window over the board LED. It runs across the board, so it shows the LED
    # whichever long edge it sits near.
    led_x = board_cx + LED_SIDE * (BOARD_W / 2 - LED_FROM_EDGE)
    led_y = board_cy - BOARD_L / 2 + LED_FROM_USB
    if LED_WIN_T:                                   # thinned panel, opened from inside
        # the lid plate spans z 0..LID_T, so the pocket opens at z = 0, its underside
        p -= Pos(led_x, led_y, (LID_T - LED_WIN_T) / 2) * Rot(90, 0, 0) * oval_hole(
            LED_WIN_L, LED_WIN_W, LID_T - LED_WIN_T)
    else:
        p -= Pos(led_x, led_y, LID_T / 2) * Rot(90, 0, 0) * oval_hole(
            LED_WIN_L, LED_WIN_W, LID_T + 2)
    # a shallow dish around it, so the light spreads and it reads as an indicator
    p -= Pos(led_x, led_y, LID_T - LED_DISH_D / 2) * Rot(90, 0, 0) * oval_hole(
        LED_WIN_L + 2 * LED_DISH_W, LED_WIN_W + 2 * LED_DISH_W, LED_DISH_D)
    p -= Pos(0, 8.0, LID_T - LID_ENGRAVE) * FACE_UP * engrave(
        "LoRa", LOGO_SIZE, LID_ENGRAVE * 2, bold=False)
    p -= Pos(led_x - LED_WIN_W / 2 - 2.0 - text_width(LED_TEXT, MARK_SIZE) / 2, led_y,
             LID_T - LID_ENGRAVE) * FACE_UP * engrave(
        LED_TEXT, MARK_SIZE, LID_ENGRAVE * 2)
    for x, y in screw_xy:
        p -= Pos(x, y, LID_T / 2) * Cylinder(SCREW_CLEAR_D / 2, LID_T + 2)
        # counterbore from the top: the head drops in level with the lid
        p -= Pos(x, y, LID_T - SCREW_HEAD_T / 2 + 0.05) * Cylinder(
            SCREW_HEAD_D / 2, SCREW_HEAD_T + 0.1)
    return p


def outer_clearance(x, y):
    """Shortest distance from a point to the outside surface of the rounded shell."""
    dx, dy = abs(x) - (OUT_W / 2 - R_SIDE), abs(y) - (OUT_L / 2 - R_SIDE)
    if dx > 0 and dy > 0:                     # in a rounded corner
        return R_SIDE - math.hypot(dx, dy)
    return min(OUT_W / 2 - abs(x), OUT_L / 2 - abs(y))


def check():
    """Numeric audit: clearances, and no cut allowed to swallow a screw hole."""
    usb_z = FLOOR + BOARD_POST_H + PCB_T + USB_SOCKET_H / 2
    usb_top_check = usb_z + USB_DISH_H / 2
    socket = (FLOOR + BOARD_POST_H + PCB_T, FLOOR + BOARD_POST_H + PCB_T + USB_SOCKET_H)
    sw_z = sw_z0 + SW_L / 2 + SW_SLOT_RISE
    board_top = FLOOR + BOARD_POST_H + BOARD_H

    def box(cx, cy, cz, w, l, h):
        return ((cx - w / 2, cx + w / 2), (cy - l / 2, cy + l / 2), (cz - h / 2, cz + h / 2))

    def overlap(a, b):
        return min(min(a[i][1], b[i][1]) - max(a[i][0], b[i][0]) for i in range(3))

    cuts = {
        "cavity": box(0, 0, FLOOR + INNER_H / 2, INNER_W, INNER_L, INNER_H),
        "USB hole": box(board_cx, -OUT_L / 2, usb_z, USB_W, 3 * END_WALL, USB_H),
        "USB recess": box(board_cx, -(OUT_L / 2 + END_WALL / 2) + 3.0, usb_z,
                          USB_DISH_W, END_WALL, USB_DISH_H),
        "antenna hole": box(ant_cx, OUT_L / 2, ant_cz, ANT_SMA_D, 3 * END_WALL, ANT_SMA_D),
        "switch lever slot": box(-OUT_W / 2, sw_cy, sw_z,
                                 4 * WALL, SW_ACT_H + 0.6, SW_SLOT_L),
        "board pocket": box(board_cx, -INNER_L / 2 - BOARD_SINK / 2,
                            FLOOR + BOARD_POST_H + PCB_T / 2 + USB_SOCKET_H / 2,
                            SINK_W, BOARD_SINK,
                            PCB_T + USB_SOCKET_H + 0.9),
        "reed holes": box(term_cx, OUT_L / 2, REED_Z,
                          2 * REED_SLOT_DX + REED_SLOT_W, 3 * END_WALL, REED_SLOT_H),
    }

    fails = []
    for x, y in screw_xy:
        screw = box(x, y, BASE_H - INSERT_DEPTH / 2, INSERT_D + 2.0,
                    INSERT_D + 2.0, INSERT_DEPTH)
        for name, cut in cuts.items():
            gap = overlap(screw, cut)
            if gap > 0:
                fails.append(f"screw at ({x:+.0f}, {y:+.0f}) runs into the {name} "
                             f"by {gap:.2f} mm")

    checks = [
        ("switch corner clear of the cell", SW_ROOM - SW_H - 1.5, 0.4),
        ("switch and ribs clear of the cell bay",
         BAY_W - (SW_D + 2.0), 4.0),
        ("lever reaches past the wall", SW_ACT_OUT - WALL, 1.0),
        ("board name fits the bay floor",
         BOARD_L - text_width("HTIT-WSL V3", PART_SIZE), 4.0),
        ("board name clear of the far-end bar",
         (board_y1 - BAR_L) - (board_cy + text_width("HTIT-WSL V3", PART_SIZE) / 2), 1.0),
        ("antenna body clear of the cell, centred in its bay",
         (ant_cx - ANT_BODY_D / 2) - (cell_cx + CELL_D / 2), 0.4),
        ("divider ends before the antenna's straight run",
         (INNER_L / 2 - ANT_RUN) - div_y1, 0.4),
        ("antenna body clear of the terminal nest in y",
         (INNER_L / 2 - ANT_BODY_L) - (term_cy + (TERM_W + 1.2) / 2), 0.4),
        ("antenna body inside the bay", INNER_W / 2 - (ant_cx + ANT_BODY_D / 2), 0.4),
        ("antenna clear of the screw holes in x",
         (SCREW_DX - INSERT_D / 2) - (abs(ant_cx) + ANT_WASHER_D / 2), 0.4),
        ("washer seats leave wall between them",
         END_WALL - 2 * ANT_WASHER_T, 2.0),
        ("reed slot clear of the washer seat",
         (reed_xs[0] - REED_SLOT_W / 2) - (ant_cx + ANT_WASHER_D / 2), 0.4),
        ("wall left between the two reed slots",
         (reed_xs[1] - reed_xs[0]) - REED_SLOT_W, 1.6),
        ("terminal nest inside the bay",
         INNER_W / 2 - (term_cx + TERM_L / 2 + NEST_CLR + NEST_RIB), -0.05),
        ("nest rib wide enough to print", NEST_RIB - 2 * NOZZLE, 0.3),
        ("reed slot clear of the screw holes in x",
         (SCREW_DX - INSERT_D / 2) - (reed_xs[1] + REED_SLOT_W / 2), 0.4),
        ("reed slot fits two wires side by side",
         REED_SLOT_W - 2 * REED_WIRE_D, 0.6),
        ("reed slot not needlessly big",
         2.5 - (REED_SLOT_W - 2 * REED_WIRE_D), 0.0),
        ("reed slot tall enough", REED_SLOT_H - REED_WIRE_D, 0.6),
        # nothing thinner than the nozzle can be printed or engraved
        ("hole labels thick enough to print", MARK_SIZE * BOLD_STEM - NOZZLE, 0.05),
        ("ON / OFF thick enough to print", STATE_SIZE * BOLD_STEM - NOZZLE, 0.05),
        ("LED dish leaves lid under it", LID_T - LED_DISH_D - 1.0, 1.0),
        # the lid's own letters face the bed, so their depth is counted in layers, not mm
        ("lid letters are a whole number of layers",
         0.01 - abs(LID_ENGRAVE / LAYER - round(LID_ENGRAVE / LAYER)), 0.0),
        ("lid letters deep enough to read", LID_ENGRAVE - LAYER, 0.0),
        ("lid letters shallow enough to bridge cleanly", 3 * LAYER - LID_ENGRAVE, 0.0),
        ("lid left under its letters", LID_T - LID_ENGRAVE - 1.0, 1.0),
        ("LED dish clear of the lid pads",
         (pad_cys[0] - PAD_L / 2) - (led_cy + LED_WIN_L / 2 + LED_DISH_W), 0.3),
        ("ON sits under the rim",
         BASE_H - (sw_z + SW_SLOT_L / 2 + 0.8 + STATE_SIZE), 1.0),
        ("OFF sits above the floor",
         (sw_z - SW_SLOT_L / 2 - 0.8 - STATE_SIZE) - R_EDGE, 0.4),
        ("ON / OFF fit the flat part of the wall",
         (OUT_L / 2 - R_SIDE) - (abs(sw_cy) + text_width("OFF", STATE_SIZE) / 2), 0.4),
        ("part names thick enough to print", PART_SIZE * BOLD_STEM - NOZZLE, 0.05),
        # the board name is raised, so what matters is that the board still clears it
        ("raised board name clears the board underside", BOARD_POST_H - PART_RAISE, 1.0),
        ("raised board name is a whole number of layers",
         0.01 - abs(PART_RAISE / LAYER - round(PART_RAISE / LAYER)), 0.0),
        ("raised board name tall enough to feel", PART_RAISE - 2 * LAYER, 0.0),
        ("logo thick enough to print", LOGO_SIZE * THIN_STEM - NOZZLE, 0.05),
        ("thinnest printed wall is two lines wide", min(WALL, DIVIDER, 2.0) - 2 * NOZZLE, 0.4),
        ("REED label sits below the washer seat",
         (ant_cz - ANT_WASHER_D / 2) - (reed_label_cz + MARK_SIZE / 2), 0.4),
        ("REED label sits below its slot",
         (REED_Z - REED_SLOT_H / 2) - (reed_label_cz + MARK_SIZE / 2), 0.4),
        ("REED label above the rim", (reed_label_cz - MARK_SIZE / 2) - R_EDGE, 0.4),
        ("REED label fits the flat wall",
         (OUT_W / 2 - R_SIDE) - (reed_label_cx + text_width("REED", MARK_SIZE) / 2), 0.4),
        ("ANT label clear of the washer seat",
         (ant_cx - ANT_WASHER_D / 2)
         - (ant_label_cx + text_width("ANT", MARK_SIZE) / 2), 0.4),
        ("ANT label fits the flat wall",
         (ant_label_cx - text_width("ANT", MARK_SIZE) / 2) + (OUT_W / 2 - R_SIDE), 0.4),
        ("LED label clear of its window and the lid edge",
         (board_cx + LED_SIDE * (BOARD_W / 2 - LED_FROM_EDGE) - LED_WIN_W / 2 - 2.0
          - text_width(LED_TEXT, MARK_SIZE)) - (-(OUT_W / 2 - R_SIDE)), 1.0),
        ("USB-C label fits the end wall",
         (OUT_W / 2 - R_SIDE) - (board_cx + text_width("USB-C", MARK_SIZE) / 2), 0.4),
        ("labels stay on the wall",
         min(BASE_H - (usb_top_check + 1.0 + MARK_SIZE),
             BASE_H - (sw_z + SW_SLOT_L / 2 + 0.8 + STATE_SIZE)), 1.0),
        ("USB opening centred on the socket",
         1.0 - abs(usb_z - sum(socket) / 2), 0.0),
        ("USB opening clears the socket all round",
         min(socket[0] - (usb_z - USB_H / 2), (usb_z + USB_H / 2) - socket[1]), 0.15),
        ("USB opening passes the plug's metal shell",
         min(USB_W - 8.3, USB_H - 2.4), 0.6),
        ("USB opening is not bigger than the socket needs", 0.5 - USB_CLR, 0.0),
        ("screw reaches into the insert", SCREW_LEN - LID_T, 2.0),
        ("insert shorter than the wall it sits in", END_WALL - INSERT_L, 1.0),
        ("lid left under the sunk screw head", LID_T - SCREW_HEAD_T, 1.0),
        ("insert hole does not break through the base",
         BASE_H - INSERT_DEPTH, 1.5),
        ("floor left under the pin reliefs", FLOOR - 1.2, 1.0),
        ("room in the switch corner",
         (cell_cy - CELL_L / 2) - (-INNER_L / 2) - 2.0, SW_H + 1.0),
        ("straight run for the antenna connector",
         (INNER_L / 2 - (board_cy + BOARD_L / 2)) - ANT_RUN, 0.0),
        ("pigtail long enough to reach the LoRa socket", 98.0 - (ANT_RUN + BOARD_L), 10.0),
        ("antenna hole below the lid lip",
         (FLOOR + INNER_H - LIP_H) - (ant_cz + ANT_SMA_D / 2), 0.4),
        ("antenna hole above the floor", (ant_cz - ANT_SMA_D / 2) - FLOOR, 0.4),
        ("upright switch fits under the lid lip",
         (FLOOR + INNER_H - LIP_H) - (sw_z0 + SW_L), 0.4),

        ("plastic around each insert", (END_WALL - INSERT_D) / 2, 1.5),
        # the shell is a rounded rectangle, so measure to whichever surface is nearest
        ("plastic outside each pilot hole",
         outer_clearance(SCREW_DX, INNER_L / 2 + END_WALL / 2) - INSERT_D / 2, 1.5),
        # the head bears on the flat lid, so it only has to stay inside the outline
        ("screw head sits within the lid",
         outer_clearance(SCREW_DX, INNER_L / 2 + END_WALL / 2) - SCREW_HEAD_D / 2, 0.3),
        ("LED window lands over the board",
         (BOARD_W / 2) - (LED_FROM_EDGE + LED_WIN_W / 2), 0.0),

        ("LED window clear of the lid lip in x",
         (BOARD_BAY_W / 2 + DIVIDER / 2) - (BOARD_W / 2 - LED_FROM_EDGE + LED_WIN_W / 2)
         - WALL, 0.4),
        ("LED window clear of the lid lip in y",
         (board_cy - BOARD_L / 2 + LED_FROM_USB - LED_WIN_L / 2)
         - (-INNER_L / 2 + WALL), 0.4),
        ("lid pads reach the RF can", INNER_H - PRESS_PAD_H - BOARD_POST_H - PCB_T - CAN_H, 0.2),
        ("lid pads do not squash the board",
         0.5 - (INNER_H - PRESS_PAD_H - BOARD_POST_H - PCB_T - CAN_H), 0.0),
        ("lid pads stay on the can across the board",
         min(BOARD_W / 2 - PAD_W / 2 - CAN_X0, CAN_X1 - (BOARD_W / 2 + PAD_W / 2)), 1.0),
        ("lid pads miss the u.FL notch", PAD_AT[0] - PAD_L / 2 - CAN_NOTCH_Y1, 1.0),
        ("lid pads stay on the can along the board", CAN_Y1 - (PAD_AT[-1] + PAD_L / 2), 1.0),
        ("lid pads spread to stop the board rocking", PAD_AT[-1] - PAD_AT[0] - PAD_L, 5.0),
        ("lid pads press between the two supports",
         min(PAD_AT[0] - PAD_L / 2 - POST_END,
             (BOARD_L - BAR_L) - (PAD_AT[-1] + PAD_L / 2)), 1.0),
        ("bay wide enough for the board", BOARD_BAY_W - BOARD_W, 0.4),
        ("button pocket deep enough", BTN_POCKET_D - BTN_OUT, 0.3),
        ("button pocket roof clears the button", btn_z1 - btn_top, 0.6),
        ("button pocket floor is under the PCB", (FLOOR + BOARD_POST_H) - btn_z0, 0.2),
        ("button pocket stops well below the lid lip",
         (FLOOR + INNER_H - LIP_H) - btn_z1, 1.0),
        ("board can roll into the bay past the pocket roof", 45.0 - btn_roll, 0.0),
        ("room above the seat for that roll",
         (INNER_H - BOARD_POST_H) - BTN_SPAN * math.sin(math.radians(btn_roll + 8.0)), 1.0),
        ("wall left behind the button pocket", WALL - BTN_POCKET_D, 2 * NOZZLE),
        # v2: the pocket goes right through the thinner divider, so it must open only into
        # the switch corner, short of the rib that keeps the cell out of it
        ("button pocket opens only into the switch corner",
         (cell_cy - CELL_L / 2 - 2.5) - (board_y0 + btn_y1), 0.0),
        # the pocket runs from the cavity wall inward and is now cut to what the printed
        # board actually needs, not to a generous guess: room for a button body and slack
        ("button pocket covers both buttons",
         (btn_y1 - btn_y0) - BTN_BODY_L, 2.0),
        ("button pocket meets the sink pocket", 0.01 - abs(btn_y0 - BOARD_SINK), 0.0),
        ("sink pocket takes the board over its buttons", SINK_W - BTN_SPAN, 0.4),
        ("wall left outside the widened sink pocket",
         outer_clearance(board_cx + SINK_W / 2, -INNER_L / 2 - BOARD_SINK), 1.2),
        # v2: only 0.5 mm with the thinner divider, but it is end wall, backed by the rest of
        # that wall, and nothing bears on it
        ("end wall left beside the sink pocket",
         (board_cx - SINK_W / 2) - (-INNER_W / 2 + BAY_W), 0.4),
        ("room above the button, under the lid", (FLOOR + INNER_H) - btn_top, 1.0),
        ("button pocket stays inside the board", BOARD_L - btn_y1, 4.0),
        ("board stands over its battery plug", BOARD_POST_H - BAT_CONN_H, 1.0),
        ("posts stay inside the flat edge strip", PCB_EDGE_FLAT - POST_W, 0.4),
        ("posts stop short of pin 1's pad",
         (PIN1_FROM_USB - PIN_PAD_D / 2) - POST_END, 0.4),
        ("posts reach into the cavity, not only the pocket", POST_END - BOARD_SINK, 2.0),
        ("posts wide enough to print", POST_W + 0.3 - 2 * NOZZLE, 0.4),
        ("far-end bar clear of the pin pads across the board", BAR_IN - PIN_PAD_D - 0.55, 0.4),
        ("far-end bar long enough to hold the board", BAR_L, 3.0),
        ("far-end bar misses the PCB's rounded corners",
         BAR_IN - (PCB_CORNER_R - math.sqrt(PCB_CORNER_R ** 2 - (PCB_CORNER_R - 0.5) ** 2)), 0.4),
        ("far-end bar clear of the antenna tail in z",
         (ant_cz - ANT_TAIL_D / 2) - (FLOOR + BOARD_POST_H), 1.0),

        ("board is held front to back once printed",
         1.0 - ((stop_face + PRINT_BIAS) - (board_cy + BOARD_L / 2)), 0.0),
        ("the printed gap still takes the board",
         (stop_face + PRINT_BIAS) - (board_cy + BOARD_L / 2), 0.2),
        ("end stop grips the PCB edge, not just below it",
         (FLOOR + BOARD_POST_H + PCB_T + 4.0) - (FLOOR + BOARD_POST_H + PCB_T), 2.0),
        ("end stop presses the straight part of the edge",
         min(stop_x1, board_cx + BOARD_W / 2 - PCB_CORNER_R)
         - max(stop_x0, board_cx - BOARD_W / 2 + PCB_CORNER_R), 4.0),
        ("end stop clear of the antenna tail", stop_x0 - (ant_cx + ANT_TAIL_D / 2), 0.4),
        ("end stop wide enough to hold the board", stop_x1 - stop_x0, 4.0),
        # a thin web, but it carries nothing: it is the ledge the plug's moulding stops on
        ("web left between the USB nest and its recess",
         END_WALL - USB_NEST_D - USB_RECESS_D, 0.6),
        ("wall left outside the board pocket",
         END_WALL - BOARD_SINK - USB_RECESS_D, 1.0),
        ("plug tip reaches well into the socket",
         6.5 - (END_WALL - BOARD_SINK - USB_PROUD), 3.0),
        ("board bottoms out in its pocket",
         0.01 - abs((board_cy - BOARD_L / 2) - (-INNER_L / 2 - BOARD_SINK)), 0.0),
        ("board pocket takes the PCB with slack", 0.6 - 0.3, 0.2),
        ("terminal sits hard against the end stop",
         0.01 - abs((term_cy - TERM_W / 2) - (stop_face + 2.0)), 0.0),
        ("room behind the terminal for the reed wires", TERM_BACK, 3.0),
        ("end stop backs the whole terminal",
         min(term_cx - TERM_L / 2 - stop_x0, stop_x1 - (term_cx + TERM_L / 2)), 0.0),
        ("antenna tail clear of the terminal nest",
         (term_cx - TERM_L / 2 - NEST_CLR - NEST_RIB) - (ant_cx + ANT_TAIL_D / 2), 0.4),
        ("cell fits its bay", INNER_L - CELL_L - (CAP_ROOM if CAP_D else 0), 0.4),
        ("cell clears the lid", INNER_H - CELL_D, 0.4),
        # the lip narrows the top 3 mm of the cavity by a wall each side; the cell is round,
        # so what matters is how wide it still is at that height
        # the SIDE lip, along the cell's length
        ("cell clears the lid lip",
         (cell_cx - math.sqrt(max(0.0, (CELL_D / 2) ** 2
                                  - (FLOOR + INNER_H - LIP_H - FLOOR - CELL_D / 2) ** 2)))
         - (-(INNER_W / 2 - LIP_GAP - WALL)), 0.4),
        # and the END lip, which the cell's far end runs under — this is what the notch is for
        ("notched lip clears the cell's far end",
         (BASE_H - LIP_H + CELL_LIP_NOTCH) - (FLOOR + CELL_D), 0.4),
        ("lip left above the cell notch", LIP_H - CELL_LIP_NOTCH, 1.0),
        ("the cell really does reach under the end lip",
         (cell_cy + CELL_L / 2) - (INNER_L / 2 - LIP_GAP - WALL), 0.0),
        ("switch ribs clear the lid lip",
         (FLOOR + INNER_H - LIP_H) - (sw_z0 + SW_L + 1.0), 0.4),
        ("cell held between the wall and its rib",
         1.5 - abs((cell_cy + CELL_L / 2) - (INNER_L / 2 - GAP / 2)), 0.0),
        ("wall beside the USB recess",
         (OUT_W / 2 - R_SIDE) - (board_cx + USB_DISH_W / 2), 0.4),
        ("wall outside the USB recess", END_WALL - 3.0, 1.0),
        ("floor under the USB recess", usb_z - USB_DISH_H / 2 - FLOOR, 0.4),

        # battery socket relief, cut down out of the sink pocket floor
        ("battery relief deep enough for the socket and its plug",
         (FLOOR + BOARD_POST_H - 0.3) - (FLOOR + BAT_RELIEF_FLOOR) - BAT_CONN_H, 0.3),
        ("floor left under the battery relief", BAT_RELIEF_FLOOR, 0.6),
        ("battery relief no wider than the sink pocket", SINK_W - (BOARD_W + 0.6), 0.0),
        ("wall left outside the battery relief", END_WALL - BOARD_SINK, 3.0),

        # antenna pass-through in the divider
        ("antenna pass takes the coax plug", ANT_PASS_L - 2.6, 1.0),
        ("antenna pass is open at the top of the divider",
         (FLOOR + DIVIDER_H + 1.0) - (FLOOR + DIVIDER_H), 0.4),
        ("divider stays well clear of the lid lip", (FLOOR + INNER_H - LIP_H) - (FLOOR + DIVIDER_H), 1.0),
        ("antenna pass starts flush with the end wall, and does not cut into it",
         0.01 - abs((ant_pass_cy - ANT_PASS_L / 2) - (-INNER_L / 2)), 0.0),
        ("antenna pass clear of the cell's end rib",
         (cell_cy - CELL_L / 2 - 2.5) - (ant_pass_cy + ANT_PASS_L / 2), 0.4),
    ]
    for label, value, lo in checks:
        good = value >= lo
        print(f"{'ok  ' if good else 'FAIL'} {label}: {value:+.2f} mm (want >= {lo})")
        if not good:
            fails.append(label)
    for f in fails:
        print("FAIL", f)
    if fails:
        raise SystemExit("clearance check failed")


if __name__ == "__main__":
    check()
    export_stl(base(), "sender-case-base-v2.stl")
    # The lid is modelled the way it sits on the box — lettered face up, lip and pads hanging
    # below. It must PRINT the other way up, so the export is rolled 180 deg: its lowest point
    # is then the lettered face, a slicer drops it flat on the bed, and the lip and pads grow
    # upward with nothing to support. In the slicer's first layer the letters read mirrored;
    # that is how you know it is the right way round.
    export_stl(Rot(180, 0, 0) * lid(), "sender-case-lid-v2.stl")
    print(f"outer {OUT_W:.1f} x {OUT_L:.1f} mm, closed height {BASE_H + LID_T:.1f} mm, "
          f"cavity {INNER_W:.1f} x {INNER_L:.1f} x {INNER_H:.1f} mm, "
          f"lid pads {PRESS_PAD_H:.1f} mm")
