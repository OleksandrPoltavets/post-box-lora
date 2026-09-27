# Sender battery log (AXP-200)

The curve that decides AXP-200: protected cell or not. Source: `sensor.post_box_receiver_last_packet` history in the HA recorder (`/opt/homeassistant/config/home-assistant_v2.db` on `axp-server`, read-only). `vbat_mV` is calibrated ×5.063 (see `docs/hardware/README.md`).

## 2026-09-23 … 09-24 — first day on the cell

- Sender: `sender.yaml`, NCR18650B only, USB off after the charge on 09-23 12:05–~12:50.
- Before that charge: 3959–3973 mV (09-23 11:24–12:01).

| Time | Event | seq | vbat_mV |
|---|---|---|---|
| 09-23 12:05 | flap, USB on | 128 | 4237 |
| 09-23 12:55 | flap | 149 | 4075 |
| 09-23 17:20 | flap | 150 | 4020 |
| 09-23 19:37 | flap | 151 | 3989 |
| 09-24 07:33 | heartbeat, `wakes` 88 | 152 | 3974 |
| 09-24 11:21–11:35 | 5 flaps | 153–157 | 3954–4014 |
| 09-24 14:31 | 6 flaps | 158–163 | 3984–4020 |
| 09-24 16:43–16:52 | 3 flaps | 164–166 | 3989 |

- **No drain is visible yet.** The cell sits at 3.97–4.02 V for 24 h. The 09-23 fall from 4075 to ~3990 mV is the cell settling after the charge, not use.
- **Noise is ~±35 mV between wakes seconds apart.** Only a trend over days means anything.
- **The first wake after a long sleep reads ~30 mV low** (3954, then 3989 four seconds later; 3984, then 4009). Probably the ADC or divider settling on the first sample; harmless for a 12 h trend.
- The heartbeat arrived 12 h after the last flap, as designed.
- Expected use, estimated not measured: ~0.24 mAh/day sleep (≤ 10 µA) plus ~20 wakes. About 1 mAh/day, 0.03 % of 3350 mAh — below what the voltage can show in a day.

Next: add a row per heartbeat, USB off, for 30 days.

## 2026-09-27 — "92 % to 75 %" is settling, not drain

- The operator saw `Post battery level` at 92 % after installing the node, and about 75 % the next day, before USB went on for the firmware flash.
- On the receiver's linear scale (4.2 V = 100 %, 3.3 V = 0 %) that is about 4.13 V → 3.98 V. 3.98 V is the resting level the cell held for a whole day on 09-23/24 (3.97–4.02 V). A 17 % fall would be ~570 mAh against ~1 mAh/day of expected use.
- **Decision (operator): no change for 30 days.** Collect the heartbeats, USB off, then fit a non-linear % curve in `receiver.yaml` to this cell and decide AXP-200. Look earlier only on a heartbeat-missed alert or a steady fall of ≥ 30 mV/day, which would point at the node not sleeping or the flaky battery switch (`AGENTS.md`, Power switch).
- Review due around 2026-10-27.
