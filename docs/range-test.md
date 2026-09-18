# Range test (AXP-195)

## 2026-09-18 — first run, SF7

- Sender: Stick Lite V3.2 in the closed letterbox, floor 0, on the NCR18650B alone. `sender.yaml` at 14 dBm.
- Receiver: Wi-Fi LoRa 32 V3.2 on the network shelf, floor 2 (router, Zigbee and Thread dongles on the same shelf), antenna upright. Logs read over the ESPHome API.
- Radio: 868.1 MHz, SF7, 125 kHz, CR 4/5, sync 0x1424, CRC on.

| | Value |
|---|---|
| Packets | seq 43–129, 87 of 87, none missing (17:17–17:31) |
| RSSI | −77 / −60 dBm (min / avg); −64 avg over the first 27 |
| SNR | +11.5 / +12.1 / +12.5 dB (first 27) |
| VBAT | 4032 → 4018 mV (first 27) |

SF7 sensitivity is about −122 dBm (Heltec datasheet), so the link has roughly 55–60 dB of margin. SNR sits at the top of what the SX1262 reports. SF7 is enough; a lower TX power is worth testing before the parameters are fixed.

For comparison, the same boards on one desk: −31 dBm at 2 dBm TX, −11 dBm at 14 dBm TX.
