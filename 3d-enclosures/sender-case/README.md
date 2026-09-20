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

- Outer 53.4 × 91.7 mm, 25.3 mm closed. Vertical corners rounded 4 mm, rims softened 1.2 mm.
- Cell bay on one side, board bay on the other, split by a 12 mm divider the wires pass over.
- Board sits on four **5.5 mm** posts — its battery socket is on the **underside**, 4 mm thick,
  with the leads running along it. Two ribs locate the PCB sideways, because the bay is 4 mm
  wider than the PCB: the RST and USER buttons stand 1.4 mm past both long edges. The USB end
  wall stops it one way, the terminal nest the other. Two lid rails press its bare long edges,
  clear of the USB socket and the spring antenna in the middle.
- **Antenna:** a 6.5 mm SMA bulkhead hole in the **cell-side long wall**, in the corner the cell
  is ribbed out of. The connector lies across the cell bay with a **22 mm clear run** (`ANT_RUN`)
  — the divider stops short there — and the wall is 2.4 mm, which is what a bulkhead nut expects.
- **Service end (+Y), side by side:** the screw terminal with the 5 mm reed cable hole behind it,
  and the slide switch **standing upright** next to it, its 15 mm length running up the wall.
  Nothing is stacked on anything.
- **USB end (−Y):** a 13 × 7.5 mm opening for a USB-C plug, with the outside of the wall recessed
  so the plug's moulding can seat. The board sits hard against this wall — that is what makes the
  plug reach the socket — so the wall is also the board's end stop.
- **LED window in the lid**, 4 × 6 mm, over the two LEDs: 11.3 mm in from the USB end and 5 mm in
  from the nearest long edge. It is **not a hole**: 0.6 mm of PETG is left, which the LEDs glow
  through, so nothing gets in. `LED_WIN_T = 0` makes it an open hole instead. `LED_SIDE` picks
  which long edge — if the print lands it over plain PCB, set `-1` and re-print the lid only.
- **The mating rims are square.** Only the vertical corners and the two outer faces are rounded,
  so base and lid close flat on each other.
- **Screws are inside the walls, not on ears.** Both end walls are 6.5 mm thick and take four
  **M1.6 × 6 screws into M1.6 brass heat-set inserts** (4 mm long, 2.5 mm OD). The base has
  2.25 mm holes, 4.6 mm deep — under the insert's outside diameter, because the brass is melted
  in with a soldering iron. The lid has 1.9 mm clearance holes, countersunk to 3.4 mm.

## Parts these pockets assume — measure yours before printing

| Part | Assumed | Change in `sender_case.py` |
|---|---|---|
| Slide switch (measured 2026-09-20) | body 15 × 5.7 × 5.5 mm, 19.5 mm over the lugs, lever 3 × 3 mm standing 4 mm proud and sweeping 6.7 mm | `SW_L`, `SW_H`, `SW_D`, `SW_LUG_L`, `SW_ACT_*`, `SW_SLOT_L` |
| Screw terminal, KF301 2-pin, 5 mm pitch | 10.0 × 7.6 × 10.0 mm, measured 2026-09-20 | `TERM_L`, `TERM_W`, `TERM_H` |

The switch is too big for a wall pocket, so it sits **inside** the case against the end wall,
upright between two printed ribs, with a drop of hot glue. The wall is thinned to 2 mm behind a
finger recess, and the lever passes through a vertical 7.3 mm slot in that panel — it then
stands 2 mm proud, enough to flick. Upright beats flat: flat left only 0.8 mm over the terminal. The terminal sits in its nest with the wire entry facing the cable hole; its screws face up and
are reachable with the lid off. **Snip its two PCB pins off first** — the block is a
through-hole part, and 10 mm of block plus 3.5 mm of pin does not clear the switch above it. Two
1.2 mm reliefs in the nest floor forgive a rough snip. Solder the two wires to the pin stubs and
run them to the board.

Its clamp takes 22–14 AWG, far thicker than a reed lead. Tin the reed wire ends or fold them
double, or the clamp will not hold them.

## Checks

`sender_case.py` runs a numeric audit before it exports. It asserts the clearances below and
refuses to write an STL if one fails — including whether any screw hole runs into a cut, which
is how the USB recess was caught swallowing a screw.

```
uv run --with build123d python sender_case.py
```

## Decisions

- **Slide switch in the battery + lead.** It is for storage and service, not for charging: the
  Heltec hangs its charger and its ESP32 off the same battery node, so a switch that cuts the
  cell also cuts charging. To charge, switch on and plug USB in — the board then idles at
  ~150 µA while the charger pushes ~500 mA.
- **No reservoir capacitor.** Dropped 2026-09-20 with the leaf-spring holder gone. `CAP_D` in the
  script adds a socket for one at the cell-bay end if a door slam ever causes a false `flap`.
- **Antenna screws onto the case, through a side wall.** The connector needs 22 mm of straight
  room behind the nut. Out of an end wall that meant a 102 mm box; across the cell bay it costs
  only 0.3 mm of width, because the cell bay plus the divider already measure 21.7 mm. The cell
  is pushed to the service end and ribbed out of an 11 mm corner, which is the box's extra
  length. `ANT_SMA_D = 0` with `ANT_ROOM = 0` goes back to a bare whip inside and a 81.9 mm box.
- **The switch stays at the service end, not the cell side.** It is 15 mm long and needs 5.5 mm
  behind the wall. The cell leaves 0.6 mm along its whole bay; the only cell-side gap is the
  antenna corner, where the connector body would sit 0.15 mm away.
- **The lid already has a full-perimeter tongue** — a 3 mm lip, 0.25 mm clearance a side, that
  drops inside the base all the way round, the same joint as WPMesh2. A groove cut into the base
  rim instead would leave 0.6 mm walls either side of it, so the tongue stays on the lid.
- **No outside USB.** The cell charges through the board's own USB-C with the lid off.
- **Not waterproof.** The letterbox is indoors.

## Print

Same profile as the first attempt: A1 mini, 0.4 mm nozzle, PETG, 0.2 mm layers, 4 walls, 15%
infill. Base open side up, lid flat face down. No supports needed.
