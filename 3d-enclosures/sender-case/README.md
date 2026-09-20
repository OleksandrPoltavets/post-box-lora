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

- Outer 50.3 × 72.5 mm, base 22.9 mm high, lid 2.4 mm plus a 3 mm lip.
- Cell bay on one side, board bay on the other, split by a 12 mm divider the wires pass over.
- Board sits on four 2 mm posts between two end stops; two lid rails press its bare long edges.
  The rails clear the USB-C socket and the 2.4 GHz spring antenna in the middle.
- 5 mm hole in the cell-end wall for the reed cable.
- Four screw ears outside the walls: M3 self-tapping, 3.2 mm clearance in the lid, 2.6 mm pilot
  in the base.

## Decisions

- **Antenna inside.** The IPEX whip lies in the space above the board. The range test left
  ~55 dB of margin and PETG is near-transparent at 868 MHz. For an external SMA bulkhead, set
  `ANTENNA_HOLE_D = 6.5` and re-run.
- **No outside USB.** The cell charges through the board's own USB-C with the lid off.
- **Not waterproof.** The letterbox is indoors.

## Print

Same profile as the first attempt: A1 mini, 0.4 mm nozzle, PETG, 0.2 mm layers, 4 walls, 15%
infill. Base open side up, lid flat face down. No supports needed.
