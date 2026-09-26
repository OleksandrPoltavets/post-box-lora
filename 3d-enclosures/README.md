# Sender enclosure

Case for the sender: Heltec Wireless Stick Lite V3 plus one tabbed 18650 cell.

**Current design: `sender-case/` — our own, see its README.**
`heltec-wireless-stick-light.3mf` is the Bambu Studio project it is sliced from, and it now
holds the **rev 2** parts.
`WPMesh2_*.stl` are the first attempt, printed 2026-09-19 and **rejected**: the
model is built around three bought parts we do not have and do not need — a round waterproof
USB-C panel socket, an SMA bulkhead with pigtail, and a 12 mm waterproof button. Without them
the print has three open holes and nothing to mount in them. Kept for reference.

`letterbox/` is not a part to print: it is a 3D view of the letterbox with the sensor as
installed (2026-09-26). See its README.

## Source

"Waterproof case for Meshtastic" by Marcus_13 — https://www.thingiverse.com/thing:7144010
License: Creative Commons Attribution-ShareAlike. `WPMesh2_1.stl` and `WPMesh2_2.stl` are the unmodified originals.

## Files

- `heltec-wireless-stick-light.3mf` — Bambu Studio project for the **current** case: `sender-case/sender-case-base.stl` and `-lid.stl` on one plate, Bambu Lab A1 mini, 0.4 mm nozzle, eSUN PETG, "0.20mm Watertight PETG" profile (0.2 mm layers, 4 walls, 5 bottom / 6 top layers, 15% gyroid infill, **no supports**). Both parts sit with no rotation, because both STLs are exported print-side-down — do not flip the lid. Re-import the STLs after any change to `sender_case.py`.
- `WPMesh2_1.stl` — base (47 × 89 × 21 mm). Holds the cell.
- `WPMesh2_2.stl` — lid. Holds the board on clips.

## Fit (measured from the STL, 2026-09-19)

- The base floor has a cradle for a bare 18650, **75 mm long**. A block behind the USB-C port closes one end.
- The leaf-spring holder (BeilaMoo BH18650-PC2 / TinyTronics 002633, 77.5 × 21.5 × 21 mm) does **not** fit without cutting the base.
- The tabbed NCR18650B is 66.5 mm tab to tab, wire included. It fits. Fold the tabs flat, route the wires out sideways, and tape the cell into the cradle.
- The board sits in the lid, over the half of the base without the cell.
- The case has holes for an SMA bulkhead, a 12 mm button, and a panel USB-C port. We need none of them as designed. Use one for the reed-switch wires and seal the rest with hot glue. Charge through the board's own USB-C with the lid open.
