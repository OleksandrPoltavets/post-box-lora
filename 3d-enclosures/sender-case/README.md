# sender-case — our own enclosure

Two printed parts for the sender: Heltec Wireless Stick Lite V3 (no headers) and one 18650
with solder tabs. No bought hardware except four M3 self-tapping screws.

## Ceiling holder — snap-fit version, printed and working (2026-09-24)

`holder.py` → `sender-case-holder.stl`. A **snap-fit cradle** under the letterbox roof, on two
3.5 mm countersunk wood screws. The case hangs **lid down**, so the LED and the lettering face
the floor. **Push it straight up:** the lid's long edges ride the 45° lead-ins of a hook along
each wall, the walls spring apart, and the hooks snap under the lid. To take it out, pull the
walls apart. **Both ends are open**, so the USB port, the antenna and the reed jack stay free.
Four blocks just past the case's ends reach 3.9 mm in from the walls, past the case's 4 mm
corner rounds, so it cannot slide along (0.3 mm play at most). The switch lever stands
1.3 mm proud of the case's cell-side wall, so that holder wall has a **slot at the lever, open
at the bottom**: the lever rises through it, and a finger reaches it there.

It is as light as a 111.7 g case allows: 1.2 mm walls (three lines), a 2.0 mm ladder plate that
just takes the countersinks, a middle rib that keeps the plate's window bridges near 20 mm, and
four windows per wall. 9.6 cm³ of plastic, against 22.1 for the first slide-in version, whose
side wall blocked the lever (the operator cut a hole in it). 53.5 × 91.8 mm on the ceiling,
and it hangs 31.9 mm. **Sized to the printed case**, measured closed on rev 2: 50.6 × 87.6 ×
25.9 mm (model 50.7 × 87.7 × 25.9), with 0.25 mm a side. Fits v1 and v2. **Print it lying on
the ceiling plate, with no supports** (sliced 2026-09-24: 11.7 g, about 1 h). The hooks' 3 mm
catch faces then overhang and may sag a little, and the walls bend across the layers when the
case snaps in, at about 0.55 % strain, which PETG takes. Standing on the USB end with a brim
also works; the STL is exported that way.

```bash
uv run --with build123d python holder.py
```

## v2 — not printed yet

`sender_case_v2.py` → `sender-case-base-v2.stl`, `sender-case-lid-v2.stl`. The v1 files stay
as they are, because the v1 base is built and glued. v2 is v1 plus what the first full
assembly (2026-09-23) asked for:

- **No divider past the board's far end.** The wires and the antenna tail cross there. The
  SMA moves towards the cell into the space this frees.
- **The divider is low and thin.** It is 8.1 mm tall (1 mm above the PCB's top face), not
  12 mm, and 1.4 mm thick, not 2.4. Its board-side face stays where it was. Its cell-side
  face moves 1 mm towards the board, and the cell bay gets that 1 mm. The cell-side button
  pocket now goes right through the divider, into the empty switch corner. At the service
  end, **glue the cell in the middle of its bay**, not against the board side: the SMA body
  clears a centred cell by only 0.5 mm.
- **No long shelves under the board.** They sat under the header pins, and soldered pins
  lifted the board. The board now rests on **two 1 mm posts** under its edges at the USB
  end, which stop 0.6 mm short of pin 1, and on a **4 mm bar across its far end, between the
  two pin rows**. Nothing touches either pin row. **Check before printing:** the bottom
  of the board must be bare along the last 4 mm, 2.8 mm or more in from each edge. The bar
  presses there.
- **USB hole cut to the socket.** The 15 × 8.2 mm dish for the plug's moulding stays. The hole
  behind it is now the socket plus 0.2 mm (9.4 × 3.6 mm), so you cannot see into the box. The
  plug's metal shell is 8.3 × 2.4 mm and still passes.
- **The reeds plug into a 3.5 mm panel jack**, in one 8 mm hole where the reed wire slot
  was, at the same height. There is no screw terminal and no nest for one. The operator drilled
  the same 8 mm hole into the built v1 case on 2026-09-24. `REED` moves above the hole.
  The wall has room for a second jack, but v2 has one.
- The lid is the v1 lid with its cell notch 1 mm wider, for the wider cell bay. Print the v2
  lid with the v2 base.

```bash
uv run --with build123d python sender_case_v2.py
uv run --with build123d --with trimesh --with rtree --with manifold3d python verify_stl_v2.py
```

## Build

```bash
cd 3d-enclosures/sender-case
uv run --with build123d python sender_case.py   # writes both STLs
```

Every fit is a constant at the top of `sender_case.py`. After a test fit, change the number and
re-run — do not edit the STLs.

## Sizes

- Outer 50.7 × 87.7 mm, 25.9 mm closed. Side walls and floor 2.4 mm, lid **3.0 mm**, end walls
  5.5 mm. The lid is thick so the 1.0 mm screw heads sink flush with 1.9 mm of plastic under
  them; the end walls carry the inserts. Vertical corners rounded 4 mm, rims softened 1.2 mm.
- Cell bay on one side, board bay on the other, split by a 12 mm divider the wires pass over.
  The divider is **2.4 mm**, not 2.0: the cell-side button pocket is cut into it and has to
  leave two printed lines behind.
- **The board bay is only as wide as the PCB** (`BOARD_W + GAP`). The RST and USER buttons
  stand 1.4 mm past both long edges, and they get a **12 mm pocket in each bay wall** instead
  of 2.8 mm of extra bay running the whole length. That cost 2.4 mm of box width. The pocket
  is 1.6 mm deep and **5 mm tall**, starting just under the PCB, so 0.8 mm of wall is left
  behind it — two printed lines — and it stops 7 mm below the lid lip, leaving the rim whole
  for the lid to sit on. **It is not aimed at the buttons**: it runs from the cavity wall to `BTN_POCKET_END` = 16 mm along the board, so
  wherever the two buttons sit in that stretch they are covered. It was 16 mm; the print showed
  both buttons sit well inside the first 9 mm, so 7 mm of bay wall and divider went back in.
  The stretch nearer than 2 mm is inside the sink pocket, which is widened to `BTN_SPAN + 0.6`
  for exactly that reason.
- Board is trapped: the USB end wall at one end, the **end stop** at the other, two side ribs,
  two shelves under it and two lid pads over it. The stop starts clear of the antenna's
  straight run and runs out to the bay wall. It presses 11 mm of the board's straight end edge;
  past the PCB's 3 mm rounded corner it presses nothing, but it braces the wall and it is what
  the screw terminal butts against.
- **`PRINT_BIAS` is back to 0 and the slack is real.** The first print measured 59.3 mm from
  the USB wall to the stop where the model said 58.7, so rev 2 took that 0.6 mm off the gap.
  The second print did not repeat the bias: the modelled gap was 57.9 mm for a 58.0 mm board
  and **the board would not go in at all**. So `PRINT_BIAS = 0.0` — trust the model — and
  `BOARD_FIT = 0.8` mm, which is the slack the board really gets. It has to drop in past the
  stop, not slide under it, so 0.5 mm was too mean. Measure the printed gap and, if this
  printer starts biasing again, change `PRINT_BIAS`; change nothing else.
- **The USB-C wall is cut away under the board for the battery socket.** That socket is on the
  **underside**, close enough to the USB end that it reaches into the sink pocket. The pocket
  floor is therefore taken down to `BAT_RELIEF_FLOOR` = 0.8 mm above the case floor, over the
  width of the PCB. Nothing bears on it, and the outer 3.5 mm of end wall is untouched.
- **A 6 mm notch is cut through the divider beside the switch**, starting at the USB end wall
  and running the divider's whole 12 mm height. The antenna pigtail comes off the SMA at the service end, runs
  down the cell bay, through this notch and under the board to the board's own antenna socket,
  which is at the USB end. Open at the top, so the wire drops in instead of being threaded —
  nothing bears on the divider there, and the lid lip clears its top by 5.5 mm.
- Board sits on **two 5.5 mm shelves**, one each side, running from under its flat pad strip out
  to the bay wall. They are one piece joined to the wall, not a thin rail with a separate rib beside it: the slicer then prints a shelf instead
  of four islands split by 0.4 mm slots. They touch the board only over the outer 1.9 mm — the
  2 mm strip where the pin headers solder — and **start 9 mm in from the USB end**, clear of the
  battery socket (4 mm thick, on the **underside**) and the SMD parts flanking it, which leave
  only 1.5–3 mm of clear board beside the connector. The bay walls locate the PCB sideways — with the bay cut down to the
  PCB there is 0.6 mm a side and nothing else is needed. The USB end wall stops it one way,
  the end stop the other.
- **The lid holds the board down with two pads on its RF can**, not on the PCB edges. The
  first assembled lid had two long rails on the header strips, and the wires soldered to
  those pads from above broke both rails off (2026-09-23). The pins run the whole length of
  both edges, so short edge legs would hit pins too. The can is flat, strong and carries no
  pins. Each pad is `PAD_W` × `PAD_L` = 6 × 5 mm, centred across the board, at `PAD_AT` =
  21 and 35 mm from the USB end, with 0.3 mm of air over the 2.0 mm can (`CAN_H`). **Both
  pads are on the can's USB half**: the reed wire crosses its far half, and the first pad
  stays 1.5 mm past the LoRa u.FL notch in the can's corner. Keep the reed wire off the
  USB half of the can when you close the lid.

- **Service end (+Y), left to right:** the **SMA bulkhead** hard against the divider, then the
  **screw terminal** out at the side wall with a **4 × 2.2 mm oval** reed cable slot behind it —
  the reed's two 1.4 mm wires go in side by side, with 0.6 mm a side. Behind the SMA is a 19 mm
  straight run: 4 mm of rigid connector plus the pigtail's first 15 mm, which will not bend. The
  rest of its 98 mm reaches the LoRa socket at the far end of the board. The antenna is as near
  the cell as it can be: the divider is 12 mm tall, so the connector body stops 0.5 mm short of
  it. It cannot go over the cell bay itself — the cell fills that bay for its whole length.
- The terminal sits **hard against the back of the end stop**, with no gap. All the spare
  length then falls behind it — `TERM_BACK` is 10.7 mm — which is where the reed wires come
  through the wall and turn into the clamp. The first print left them 0.6 mm and nowhere to
  bend. The stop is the nest's fourth wall, so the nest itself is only two side ribs.
- **Cell-side wall (−X), by the cell's end:** the slide switch, **upright**, in the corner the
  cell is ribbed out of — next to the battery it switches. That wall is 2.4 mm, so the lever
  stands 1.6 mm proud through its vertical slot, with no thinned panel and no finger recess.
  The slot is **9.3 mm tall for a 6.7 mm sweep** and sits `SW_SLOT_RISE` = 2 mm higher than the
  first print's. The switch is glued, not clamped in height, so the loose slot is what lets you
  line the lever up by eye.
- **USB end (−Y):** the board's end does not stop at the wall — it slides **`BOARD_SINK` =
  2 mm into a pocket cut in the wall's inner face**. The first print buried the socket 5 mm
  down a hole and left the plug only 1.5 mm of its tip in the receptacle. With the pocket the
  socket face is 3.0 mm from the outside and the plug goes 3.5 mm in. **Fitting the board is two moves.** Over its buttons it is 25.0 mm wide and the bay is 23.8,
  so it cannot drop in flat: **roll it about 20° sideways**, lower it until the buttons are
  below the pocket roof, push sideways so one button enters its pocket, then roll flat and the
  other drops into its own. Then **slide the USB end into the sink pocket, tilted** — lift the
  far end, push 2 mm, and drop the far end past the end stop. 17.8° is the least roll that
  works; the bay has room for 26°.
  A **12 × 6.2 mm stadium** opening for the USB-C plug — round ends, like the
  socket and like any commercial port cut-out. It is derived from the receptacle (9 × 3.2 mm on
  top of the 1.6 mm PCB) plus 1.5 mm all round, centred on the socket rather than guessed.
  Outside, the wall is dished 2 mm to a 15 × 8.2 mm stadium so the plug's moulding can seat.
  Inside, the nest goes 2.7 mm deep — 0.7 mm past the board pocket — for the part of the socket
  that overhangs the board's edge by 0.5 mm. That leaves a 0.8 mm web between the nest and the
  outer dish: thin, but it carries nothing, it is just the ledge the plug's moulding stops on.
  The pocket floor is also the board's end stop at this end.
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
  in with a soldering iron. The lid has 2.2 mm clearance holes and a flat 3.2 × 1.1 mm pocket for each head (measured
  1.0 × 2.7 mm). Rev 2 had 1.9 mm holes the screws would not pass easily, and 1.6 mm pockets
  that left the heads sunk in a pit.

## Parts these pockets assume — measure yours before printing

| Part | Assumed | Change in `sender_case.py` |
|---|---|---|
| RST / USER buttons (measured 2026-09-21) | 25.0 mm tip to tip across the board, body 4.5 × 3.5 × 2.0 mm | `BTN_SPAN`, `BTN_BODY_L`, `BTN_BODY_H` |
| Slide switch (measured 2026-09-20) | body 15 × 5.7 × 5.5 mm, 19.5 mm over the lugs, lever 3 × 3 mm standing 4 mm proud and sweeping 6.7 mm | `SW_L`, `SW_H`, `SW_D`, `SW_LUG_L`, `SW_ACT_*`, `SW_SLOT_L` |
| Screw terminal, KF301 2-pin, 5 mm pitch | 10.0 × 7.6 × 10.0 mm, measured 2026-09-20 | `TERM_L`, `TERM_W`, `TERM_H` |

The switch is too big for a wall pocket, so it sits **inside** the case against the end wall,
upright between two printed ribs, with a drop of hot glue. **Wire it so that pushing the lever
up is on** — that is what the wall says. There is no finger recess and no thinned panel: that
wall is 2.4 mm, and the lever passes through a vertical 9.3 mm slot in it and stands 1.6 mm
proud, enough to flick. Because the switch is glued rather than clamped, the slot is
deliberately loose — set the height by eye against the slot before the glue goes off. Upright beats flat: flat left only 0.8 mm over the terminal. The terminal sits in its nest with the wire entry facing the cable hole; its screws face up and
are reachable with the lid off. **Snip its two PCB pins off first** — the block is a
through-hole part, and 10 mm of block plus 3.5 mm of pin does not clear the switch above it. Two
1.2 mm reliefs in the nest floor forgive a rough snip. Solder the two wires to the pin stubs and
run them to the board.

Its clamp takes 22–14 AWG, far thicker than a reed lead. Tin the reed wire ends or fold them
double, or the clamp will not hold them.

## The lid lip is notched over the cell

The cell's far end reaches y 37.75; the lip's inner face at that end is at y 35.70. So the
cell's **last 2 mm lie under the service-end band of the lip**, and its top (z 20.90) is
1.00 mm above the lip's bottom (z 19.90). The lip bit into the battery, and nothing caught it:
the old clearance check tested the **side** lip, along the cell's length, and never the **end**
lip. `CELL_LIP_NOTCH` = 1.5 mm now comes off the lip's bottom over the cell bay there, leaving
1.5 mm of lip and 0.5 mm of air over the cell. The rest of the ring still guides the lid on.

`verify_stl.py` now intersects the cell with the closed lid as **solids**, not as point probes.
Point probes missed this for three prints, because the cell only reaches under the lip over
2 mm of its 66.5 mm.

## Lettering

Depth depends on which way the face prints.

**The board name in its bay is RAISED, not cut.** Cut into the bay floor it is a groove in the
top of the first layers, and the first two prints showed it barely reads. Raised `PART_RAISE`
= 0.6 mm (three layers) the nozzle draws the letters themselves, which is legible. The board
lies on the seats 5.5 mm above, so the letters touch nothing. The cell-bay name is still cut.

**Standing faces — every wall — are cut 1.0 mm.** The perimeters simply notch inward, so depth
costs nothing and buys a real shadow. 0.6 mm on the first print was barely readable.

**The lid is cut `LID_ENGRAVE` = 0.4 mm, two layers, and no more.** Its lettered face lies on
the bed, so a cut letter is a hole in the first layer and the plastic above it has to bridge
across. The first print used 0.6 mm and the bridge came out rough, with a squished halo round
each letter. Two layers is a clean shadow and barely a bridge at all. `verify_stl.py` measures
that depth off the exported lid and refuses any other level on that face.

None of it needs supports or a second colour. The
labels are **bold**, because at a 0.4 mm nozzle an Arial regular stroke needs a 5 mm letter to
reach one nozzle width — the first version at 3.5 mm regular (0.33 mm strokes) would not have
shown up at all. `check()` now holds every stroke above the nozzle.

| Where | Text |
|---|---|
| Lid, outer face (0.4 mm) | `LoRa`, and `CHG / TX` beside the window (spaced: in rev 2 the slash ran into the T) |
| USB end wall, outside | `USB-C` |
| Service end wall, outside | `ANT` (left of its hole, over the cell bay), `REED` (under its slot) |
| Cell-side wall, outside | `ON` above the lever slot, `OFF` below it |
| Cell bay floor | `NCR18650B  18650` |
| Board bay floor | `HTIT-WSL V3`, along the bay under the board, between the two seats |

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
closed, two pads on the can and nothing over the header strips, no posts under the board, the LED window open at every level, the USB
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
face lies on the plate with the lip and pads growing upward. In the slicer's first layer the
lid's letters read **mirrored** — that is the sign it is the right way round. If they read
normally, the lid is upside down and its plate is floating 13 mm in the air on two thin fins. A 0.2 mm nozzle buys nothing here and
would triple the time: the thinnest feature is a 0.58 mm letter stroke and the thinnest wall is
2 mm — 1.4 and 5 nozzle widths.

The only bridge is the ceiling of the USB recess: 16 mm across a 3 mm deep ledge, which PETG
spans fine at this wall count.
