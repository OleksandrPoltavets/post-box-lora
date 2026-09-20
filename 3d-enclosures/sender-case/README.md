# sender-case — our own enclosure

Two printed parts for the sender: Heltec Wireless Stick Lite V3 (no headers) and one 18650
with solder tabs. No bought hardware except four M3 self-tapping screws.

## Build

```bash
cd 3d-enclosures/sender-case
uv run --with build123d python sender_case.py   # writes both STLs
```

Every fit is a constant at the top of `sender_case.py`. After a test fit, change the number and
re-run — do not edit the STLs.

## Sizes

- Outer 53.1 × 88.3 mm, 26.4 mm closed. Side walls and floor 2.4 mm, lid **3.5 mm**, end walls
  5.0 mm. The lid is thick so the 2.2 mm screw heads sink flush with 1.3 mm of plastic under
  them; the end walls carry the threads. Vertical corners rounded 4 mm, rims softened 1.2 mm.
- Cell bay on one side, board bay on the other, split by a 12 mm divider the wires pass over.
- Board is trapped: the USB end wall at one end, a **6.8 mm end stop** at the other (0.6 mm of
  slack, so pushing a plug in cannot shove it inward), two side ribs, four posts under it and two
  lid rails over it. The end stop sits inside the PCB's 3 mm rounded corners and to the cell side
  of the antenna run.
- Board sits on **two 5.5 mm shelves**, one each side, running from under its flat pad strip out
  to the bay wall, each with a 10 mm locating lip on the outer end. They are one piece joined to
  the wall, not a thin rail with a separate rib beside it: the slicer then prints a shelf instead
  of four islands split by 0.4 mm slots. They touch the board only over the outer 1.9 mm — the
  2 mm strip where the pin headers solder — and **start 9 mm in from the USB end**, clear of the
  battery socket (4 mm thick, on the **underside**) and the SMD parts flanking it, which leave
  only 1.5–3 mm of clear board beside the connector. The lid rails press the same strip from
  above, so nothing touches the middle. Two ribs locate the PCB sideways, because the bay is 4 mm
  wider than the PCB: the RST and USER buttons stand 1.4 mm past both long edges. The USB end
  wall stops it one way, the terminal nest the other. Two lid rails press its bare long edges,
  clear of the USB socket and the spring antenna in the middle. They sit 3 mm in from the PCB
  edge, which keeps them off the lid lip (0.85 mm) and off the LED window.

- **Service end (+Y), side by side:** the screw terminal with a **4 × 2.2 mm oval** reed cable slot
  behind it — the reed's two 1.4 mm wires go in side by side, with 0.6 mm a side —
  and the **SMA bulkhead**. Behind the SMA is a 19 mm straight run: 4 mm of rigid connector plus
  the pigtail's first 15 mm, which will not bend. The rest of its 98 mm reaches the LoRa socket
  at the far end of the board.
- **Cell-side wall (−X), by the cell's end:** the slide switch, **upright**, in the corner the
  cell is ribbed out of — next to the battery it switches. That wall is 2.4 mm, so the lever
  stands 1.6 mm proud through its vertical slot, with no thinned panel and no finger recess.
- **USB end (−Y):** a **12 × 6.2 mm stadium** opening for the USB-C plug — round ends, like the
  socket and like any commercial port cut-out. It is derived from the receptacle (9 × 3.2 mm on
  top of the 1.6 mm PCB) plus 1.5 mm all round, centred on the socket rather than guessed.
  Outside, the wall is dished 2 mm to a 15 × 8.2 mm stadium so the plug's moulding can seat.
  Inside, it is hollowed 1.2 mm for the part of the socket that overhangs the board's edge by
  0.5 mm, leaving 1.8 mm of wall between the two. The board sits hard against this wall — that is what makes the
  plug reach the socket — so the wall is also the board's end stop.
- **LED window in the lid**, a 4 × 6 mm **stadium** cut right through, over the two LEDs —
  the charger's own indicator, which lights only on USB, and the white one on GPIO35, which the
  firmware blinks — hence `CHG/TX`. Not `PWR`: on battery both LEDs are dark while the node is
  perfectly alive, and a lamp marked PWR that never lights would read as a dead node. It is
  11.3 mm in from the USB end and 5 mm in from the nearest long edge, and its outer face is
  dished 0.6 mm wider and 0.8 mm deep, which spreads the light and makes it read as an
  indicator rather than a hole. `LED_WIN_T = 0.6` leaves a skin of PETG
  instead, which the LEDs glow through. `LED_SIDE` picks which long edge — if the print lands it
  over plain PCB, set `-1` and re-print the lid only.
- **The SMA hole is a D, not a circle**: 6.5 mm across, 5.9 mm from the flat to the opposite
  edge. The flat is what stops the connector turning when the antenna is screwed on. Check
  `ANT_FLAT_W` against your connector. Both faces of the wall are counterbored **10 mm wide and
  1 mm deep** to seat the washers, leaving 3 mm of wall between them.
- **The mating rims are square.** Only the vertical corners and the two outer faces are rounded,
  so base and lid close flat on each other.
- **Screws are inside the walls, not on ears**, and sit hard against the sides: `SCREW_EDGE`
  puts each insert 4.5 mm in from the outside face, which is as close as the 4 mm corner
  rounding allows with 1.5 mm of plastic left around the brass. Both end walls are 5.5 mm thick
  and take four **M1.6 × 6 screws into M1.6 brass heat-set inserts** (4 mm long, 2.5 mm OD). The base has
  2.25 mm holes, 4.6 mm deep — under the insert's outside diameter, because the brass is melted
  in with a soldering iron. The lid has 1.9 mm clearance holes, countersunk to 3.4 mm.

## Parts these pockets assume — measure yours before printing

| Part | Assumed | Change in `sender_case.py` |
|---|---|---|
| Slide switch (measured 2026-09-20) | body 15 × 5.7 × 5.5 mm, 19.5 mm over the lugs, lever 3 × 3 mm standing 4 mm proud and sweeping 6.7 mm | `SW_L`, `SW_H`, `SW_D`, `SW_LUG_L`, `SW_ACT_*`, `SW_SLOT_L` |
| Screw terminal, KF301 2-pin, 5 mm pitch | 10.0 × 7.6 × 10.0 mm, measured 2026-09-20 | `TERM_L`, `TERM_W`, `TERM_H` |

The switch is too big for a wall pocket, so it sits **inside** the case against the end wall,
upright between two printed ribs, with a drop of hot glue. **Wire it so that pushing the lever
up is on** — that is what the wall says. The wall is thinned to 2 mm behind a
finger recess, and the lever passes through a vertical 7.3 mm slot in that panel — it then
stands 2 mm proud, enough to flick. Upright beats flat: flat left only 0.8 mm over the terminal. The terminal sits in its nest with the wire entry facing the cable hole; its screws face up and
are reachable with the lid off. **Snip its two PCB pins off first** — the block is a
through-hole part, and 10 mm of block plus 3.5 mm of pin does not clear the switch above it. Two
1.2 mm reliefs in the nest floor forgive a rough snip. Solder the two wires to the pin stubs and
run them to the board.

Its clamp takes 22–14 AWG, far thicker than a reed lead. Tin the reed wire ends or fold them
double, or the clamp will not hold them.

## Lettering

All of it is engraved 0.6 mm, so it prints without supports and needs no second colour. The
labels are **bold**, because at a 0.4 mm nozzle an Arial regular stroke needs a 5 mm letter to
reach one nozzle width — the first version at 3.5 mm regular (0.33 mm strokes) would not have
shown up at all. `check()` now holds every stroke above the nozzle.

| Where | Text |
|---|---|
| Lid, outer face | `LoRa`, and `CHG/TX` beside the window |
| USB end wall, outside | `USB-C` |
| Service end wall, outside | `ANT`, `REED` |
| Cell-side wall, outside | `ON` above the lever slot, `OFF` below it |
| Cell bay floor | `NCR18650B  18650` |
| Board bay floor | `HTIT-WSL V3` |

`FACE_UP`, `FACE_NEG_Y`, `FACE_POS_Y` and `FACE_NEG_X` in the script set which way each block
faces; get one wrong and the text comes out mirrored, so check a render before printing.
`text_width()` measures real lettering, so the fit checks do not guess.

The `V/` mark on the Thingiverse lid is **Meshtastic's** logo, not LoRa's — a different project,
which this node does not run. Semtech's LoRa wordmark is a trademarked raster image with strokes
too fine to engrave at this size, so the lid carries the plain word instead.

## Checks

`sender_case.py` runs a numeric audit before it exports, and refuses to write an STL if a
clearance fails — including a box-overlap test of every screw against every cut, which is how
the USB recess was caught swallowing a screw.

```
uv run --with build123d python sender_case.py
uv run --with build123d --with trimesh python verify_stl.py
```

The second one matters. The numeric audit only proves the constants agree with each other: it
passed happily while the board still sat on four 5 × 5 posts, because an edit meant to replace
them with edge rails never landed. `verify_stl.py` reads the exported shapes back — both parts
closed, two rails and no posts under the board, the LED window open at every level, the USB
opening the size the socket needs.

## Decisions

- **Slide switch in the battery + lead.** It is for storage and service, not for charging: the
  Heltec hangs its charger and its ESP32 off the same battery node, so a switch that cuts the
  cell also cuts charging. To charge, switch on and plug USB in — the board then idles at
  ~150 µA while the charger pushes ~500 mA.
- **No reservoir capacitor.** Dropped 2026-09-20 with the leaf-spring holder gone. `CAP_D` in the
  script adds a socket for one at the cell-bay end if a door slam ever causes a false `flap`.
- **Antenna at the service end, with the terminal.** Measured 2026-09-20: 4 mm of rigid
  connector, then 15 mm of pigtail that will not bend, then 79 mm that will. So the box needs a
  19 mm straight run behind the nut, which is the gap between that wall and the end of the
  board. That is what sets the case length.
- **The switch is on the cell side, upright.** 15 mm fits vertically in the 20.5 mm cavity, and
  5.5 mm deep fits the corner the cell is kept out of. That wall is thin, so it needs no recess,
  and the switch sits beside the battery it switches.
- **The lid already has a full-perimeter tongue** — a 3 mm lip, 0.25 mm clearance a side, that
  drops inside the base all the way round, the same joint as WPMesh2. A groove cut into the base
  rim instead would leave 0.6 mm walls either side of it, so the tongue stays on the lid.
- **No outside USB.** The cell charges through the board's own USB-C with the lid off.
- **Not waterproof.** The letterbox is indoors.

## Print

A1 mini, **0.4 mm nozzle**, PETG, 0.2 mm layers, 4 walls, 15% infill. **No supports.**

**Both STLs export print-side-down**, so a slicer that drops them on the bed gets it right with
no rotating: the base sits open side up, and the lid is rolled 180° at export so its lettered
face lies on the plate with the lip and rails growing upward. In the slicer's first layer the
lid's letters read **mirrored** — that is the sign it is the right way round. If they read
normally, the lid is upside down and its plate is floating 13 mm in the air on two thin fins. A 0.2 mm nozzle buys nothing here and
would triple the time: the thinnest feature is a 0.58 mm letter stroke and the thinnest wall is
2 mm — 1.4 and 5 nozzle widths.

The only bridge is the ceiling of the USB recess: 16 mm across a 3 mm deep ledge, which PETG
spans fine at this wall count.
