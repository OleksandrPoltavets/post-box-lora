# post-box-lora

A battery-powered "post arrived" sensor for a letterbox. It sends one LoRa packet when the flap opens; a receiver indoors passes it to Home Assistant.

Built with ESPHome on two Heltec V3 boards (868 MHz, point to point: no LoRaWAN, no gateway).

![Sender case layout](3d-enclosures/sender-case/layout.png)

## How it works

- **Sender** (`sender.yaml`): Heltec Wireless Stick Lite V3 in the letterbox, on one 18650 cell. A reed switch wakes it when the flap moves; it sends a packet and goes back to deep sleep.
- **Receiver** (`receiver.yaml`): Heltec Wi-Fi LoRa 32 V3 indoors, on USB power. It joins Wi-Fi and reports to Home Assistant over the ESPHome API.
- **Case**: printed PETG, generated from Python in `3d-enclosures/sender-case/`.

## Setup

1. Install [ESPHome](https://esphome.io) (`pip install esphome`).
2. Create `secrets.yaml` next to the device files. It is gitignored. It needs:

   ```yaml
   wifi_ssid: "..."
   wifi_password: "..."
   digi_wifi_ssid: "..."
   digi_wifi_password: "..."
   ap_password: "..."          # fallback hotspot, 8+ characters
   post_box_receiver_api_key: "..."  # openssl rand -base64 32
   ```

3. Flash both boards over USB:

   ```bash
   esphome run sender.yaml
   esphome run receiver.yaml
   ```

4. Add the receiver in Home Assistant (Settings → Devices → ESPHome).

Range and battery measurements: `docs/range-test.md`, `docs/battery-log.md`.

## License

MIT for the code and our own case (`3d-enclosures/sender-case/`). See [LICENSE](LICENSE).

Not covered by MIT: `3d-enclosures/WPMesh2_*.stl` are "Waterproof case for Meshtastic" by Marcus_13 ([Thingiverse 7144010](https://www.thingiverse.com/thing:7144010)), CC BY-SA.
