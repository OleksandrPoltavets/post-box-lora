# Heltec board reference

Source: https://resource.heltec.cn/download/ (downloaded 2026-09-17).

- Sender — `Wireless_Stick_Lite_V3/`: `HTIT-WSL_V3(Rev1.1).pdf` (datasheet), `HTIT-WSL_V3_Schematic_Diagram.pdf`, `HTIT-WSL_V3.png` (pinmap).
- Receiver — `WiFi_LoRa_32_V3/`: `HTIT-WB32LA_V3(Rev1.1).pdf` and `HTIT-WB32LA_V3.2.pdf` (datasheets), schematics for V3, V3.1 and V3.2, `Wi-Fi_LoRa32_V3.2_Pinmap.png`.

Local copies live in `vendor/` (gitignored — Heltec's copyright notice forbids redistribution). Re-download from the URLs above on a fresh clone.

Everything below was read off the schematics, not copied from forum posts.

**Our boards (photos 2026-09-17): both are V3.2.** Sender silkscreen `HTIT-WSL_V3` + `V3.2`, HF (868) jumper. Receiver silkscreen `HTIT-WB32LAF` + `V3.2`, ESP32-S3FN8, test pads 17/18 beside the OLED. Close-ups confirm ESP32-S3FN8 (8 MB flash, **no PSRAM** — no `psram:` block in ESPHome) and a CP2102 USB-UART on both boards. The receiver has an `A19T` SOT-23 (AO3401 P-MOSFET marking), matching the V3.2 schematic. Sender power-part markings (read by eye): 2× `A19T` (AO3401), 1× `9A2A` (not identified), 1× `LTH7R` — `LTH7` is the LTC4054 marking that TP4054 clones reuse.

## Shared by both boards (ESP32-S3FN8 + SX1262)

| Signal | GPIO | Notes |
|---|---|---|
| LoRa NSS / SCK / MOSI / MISO | 8 / 9 / 10 / 11 | |
| LoRa RST / BUSY / DIO1 | 12 / 13 / 14 | |
| SX1262 DIO2 | — | Drives the UPG2179 antenna switch (`ANT_SW_CTRL`) → ESPHome `rf_switch: true`. |
| SX1262 DIO3 | — | Powers the 32 MHz TCXO (X2) → `tcxo_voltage: 1.8V`. |
| 32.768 kHz crystal | 15 / 16 | Not free for I/O. |
| USB D− / D+ | 19 / 20 | |
| PRG button | 0 | Also a strapping pin. |
| LED (white) | 35 | |
| `Vext_Ctrl` | 36 | **LOW = Vext on** (P-MOSFET high side). Vext feeds the OLED on the receiver and the `Ve` header pins. |
| `ADC_Ctrl` | 37 | Switches the battery divider on. Polarity depends on revision — see below. |
| Battery sense (`ADC_IN`) | 1 (ADC1_CH0) | Divider 390 k / 100 k: **VBAT = V_ADC × 4.9**. |
| Free RTC/ADC1 GPIOs | 2–7 | Candidates for the reed wake pin. |

LoRa: 863–928 MHz, max TX 21 ± 1 dBm. Datasheet deep sleep on battery: 15 µA (vendor figure — still measure it, AXP-192).

Power rule from the datasheet: USB and the battery may be connected together. Otherwise use **one** supply only — never the 3V3 or 5V header pin together with the battery.

## Sender — Wireless Stick Lite V3.2

**Heltec publishes only one Stick Lite schematic, and it predates V3.2.** Our V3.2 keeps the TP4054-class charger, but it has only **two** AO3401s where the old schematic has three (ADC switch, power path, Vext). So the `ADC_Ctrl` circuit changed in some way, and its polarity stays unknown until the bench check:

- Charger: **TP4054-class, confirmed on our V3.2** by the `LTH7R` marking — same as the old schematic, 1.25 mm 2-pin battery connector (JP1). No separate protection IC on the schematic (no DW01/FS312) — the datasheet's "overcharge protection" is only the charger's termination. Nothing stops over-discharge.
- LDO: CE6260B33M.
- No OLED fitted (the schematic block is empty), so GPIO 17/18/21 are free on this board.
- Two IPEX sockets, not labelled in Heltec's docs. **LoRa is the one at the USB-C end**, beside the RF shield. The one at the far end, next to the metal spring antenna, is the spare 2.4 GHz socket. Confirmed on the bench 2026-09-18: 2 dBm TX, receiver on the same desk, RSSI −31 dBm / SNR +12.8 dB.
- **Bench check result (2026-09-18): GPIO37 LOW = divider on, HIGH = mostly off.** With USB + cell (charging, ~4.14 V), both levels read the same (pin 0.84 V): HIGH does not switch off at that voltage. On the cell alone (4.0 V) with GPIO37 held HIGH, a multimeter on GPIO1 read 0.153 V against ~0.84 V when on, so ~1.5 µA still leaks through the 100 k leg. That is small next to the sleep budget; AXP-192 measures the real total.
- **Battery reading checked against the schematics (2026-09-23).** Every Heltec schematic we have (Stick Lite V3, WiFi LoRa 32 V3.1 and V3.2) uses the same divider, 390 k / 100 k, both **1 %**, so ×4.9 with at most ±1.6 % from the resistors. No filter capacitor on `ADC_IN` (C57 is `NC` on the V3.2 receiver), so the ADC sees the divider's ~80 kΩ source directly. The divider itself measured right: 0.84 V on GPIO1 at ~4.14 V on 2026-09-18 is ×4.93. So the 3.2 % low reading (3964 mV against 4096 mV at the cell tabs, USB off) is the ESP32-S3 ADC reading about 27 mV low at the pin, not a wiring or pin mistake. Calibrated in `sender.yaml` to ×5.063; **checked after the flash, cell only: meter 4.169 V, board 4.161 V.** With USB on, the board reads ~40 mV above the cell tabs (4.237 against 4.195): the charge current drops that across the leads, switch and connector, so the board is right about its own node. Compare with USB off. If the error is a fixed 27 mV offset rather than a ratio, the one-point factor is still within ~25 mV across 3.3–4.2 V.
- The WiFi LoRa 32 **V3.2** schematic drives the divider switch through an S9013 NPN (`ADC_Ctrl` HIGH = on). Our Stick Lite V3.2 does not behave like that: it measured LOW = on, the old topology. Trust the bench, not the receiver's schematic, for the sender.
- Old-schematic `ADC_Ctrl` (GPIO37): **LOW = divider on.** The gate of the P-MOSFET is pulled up to 3V3 while the source sits at VBAT. With a full cell (4.2 V) that leaves V_GS ≈ −0.9 V, close to the AO3401 threshold. The divider may leak a few µA while "off". Suspect this first if the measured sleep current is high.

## Deep-sleep measurement (AXP-192) — done 2026-09-22

**Measured: ≤ 10 µA.** `sender-sleep-test.yaml` on the Stick Lite V3.2, cell only at 3.985 V, USB disconnected, after a full wake/send/sleep cycle. `RM113D` in series in the battery + lead read `-0.01 mA` (sign only means the probes were reversed).

Read it as **under ~20 µA**: the `RM113D` has no µA range, so 0.01 mA is one count and the true figure is somewhere under 15 µA. That is ~10× inside the 150 µA budget, so no sharper number was chased. If one is ever wanted, put a 1 kΩ resistor in the + lead and measure the millivolts across it — 10 µA reads as 10 mV, and the mV range resolves 0.1 mV ≈ 0.1 µA.

Notes from the bench:
- **The gotchas below were applied before the first reading**, so this number does not prove which of them mattered. The SX1262 cold-sleep setting is the one worth keeping regardless: warm sleep alone is ~600 µA, which matches the 870 µA a forum user measured.
- **The meter does not need bypassing.** On the mA range the board boots and transmits straight through it. The first attempt looked like "it did not boot" only because the firmware had no visible sign of life on battery.
- **The board needs a boot signal on battery.** There is no serial log without USB, so `sender-sleep-test.yaml` blinks the white LED (GPIO35) twice at boot. The red LED near the USB socket is the charger indicator, not ours.
- **Deep sleep cuts the serial log mid-line**, because the firmware releases GPIO43/44 before sleeping. That is expected, not a crash.

This unblocks **AXP-194**: the ESPHome stack meets the power budget, so there is no power argument for Arduino + RadioLib.

## Deep-sleep gotchas — applied before the measurement above

Collected from Heltec's forum, the ESPHome docs and Espressif's sleep guide, 2026-09-21. **Applied together before the measurement above, so none is individually verified on our board** — they are the list of suspects, in rough order of how much current they cost.

| Suspect | Cost | What to do |
|---|---|---|
| **SX1262 left in warm sleep** | **~600 µA** | ESPHome's `sx126x.set_mode_sleep` defaults to `cold: false` = warm sleep, ~600 µA; `cold: true` is ~0.6 µA. Cold sleep drops the radio config, which is free for us: deep sleep reboots the ESP32 and the component re-initialises the radio on wake. **Set `cold: true` before `deep_sleep.enter`.** On RadioLib the equivalent is `radio.sleep(false)`. This one figure spans most of the 24 µA … 870 µA range in the published reports. |
| **UART TX pin left driving** | **~3 mA** | GPIO43 (TXD) and GPIO44 (RXD) leak into the CP2102. Heltec's own answer is `pinMode(43, ANALOG); pinMode(44, ANALOG);` before sleeping ([forum thread](http://community.heltec.cn/t/what-is-using-so-much-power-in-light-sleep-mode-wsl-v3/11866): 7.5 mA → 2.0 mA baseline). Measured in **light** sleep, so it may not apply to deep sleep — check it only if the number is bad. |
| **LoRa SPI pins left driven** | unquantified | Heltec's factory sketch does `SPI.end()` then sets CS 8, CLK 9, MOSI 10, MISO 11, RST 12, BUSY 13, DIO1 14 to `ANALOG` (high-Z) after `Radio.Sleep()`. |
| **Vext left on** | depends on load | GPIO36 LOW = Vext on. Drive it HIGH before sleeping. We hang nothing off Vext on the sender, so this should be nil — but it is one line. |
| **Battery divider left on** | ~1.5 µA even when off | GPIO37 HIGH before sleep. Already measured, see the bullet above. Not worth chasing. |
| **`ext0` keeps the RTC IO domain powered** | claimed "~2 mA", **doubt it** | Repeated on blogs; the Espressif figures are far lower and `ext1` also keeps a domain up. Our reed wake is `ext0` by decision. Do not change the design on a blog number — measure `ext0` against `ext1` only if the total is bad. |
| **Internal pull-ups die with the RTC domain** | wrong readings, not current | If `RTC_PERIPH` is powered down, internal pull-ups stop. The reed pull-up must survive sleep: either keep the domain on, use `hold_during_sleep` (ESPHome `gpio`), or fit an external resistor. |

Sequence to enter sleep, in this order: radio to **cold** sleep → Vext off (GPIO36 HIGH) → divider off (GPIO37 HIGH) → SPI released and its pins high-Z → UART pins high-Z → `deep_sleep`.

Sanity check for the measured number: Heltec's own sales figure is "sleep current ≤ 800 µA", while the Stick Lite datasheet claims 15 µA. Treat both as marketing. The target that matters is ours: **under ~150 µA ≈ 2.3 years** on the 3350 mAh cell.

Sources: [WSL V3 deep sleep current](http://community.heltec.cn/t/wireless-stick-lite-v3-deep-sleep-current/14179) · [light-sleep power thread](http://community.heltec.cn/t/what-is-using-so-much-power-in-light-sleep-mode-wsl-v3/11866) · [ESPHome `sx126x`](https://esphome.io/components/sx126x/) · [ESPHome `deep_sleep`](https://esphome.io/components/deep_sleep/) · [ESP-IDF sleep modes](https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/system/sleep_modes.html)

## Receiver — Wi-Fi LoRa 32 V3.2

Ours is V3.2 — use the right-hand column. Use `WiFi_LoRa_32_V3.2_Schematic_Diagram.pdf`. The revisions differ like this:

| | V3 / V3.1 | V3.2 |
|---|---|---|
| Charger | TP4054 | LGS4056HDA |
| `ADC_Ctrl` (GPIO37) | P-MOSFET direct — LOW = divider on | NPN (S9013) in front — **HIGH = divider on** |
| Vext | from 3V3 through a P-MOSFET | own CE6260B33M LDO, enable pulled low by `Vext_Ctrl` |

OLED (SSD1306-class, 128×64, powered from Vext on every revision):

| Signal | GPIO |
|---|---|
| SDA | 17 |
| SCL | 18 |
| RST | 21 |

Set GPIO36 LOW before `display:` initialises, or the panel has no power. The receiver runs on USB, so the battery divider does not matter there.

ESPHome findings (bench, 2026-09-18):
- Set GPIO36 LOW **before the I2C bus starts** (`on_boot` priority 1001), not just before `display:`. Otherwise the unpowered panel holds SCL low, bus recovery fails, and the display is marked failed.
- Set `logger: hardware_uart: UART0`. The ESP32-S3 default is its native USB, but the USB socket on these boards goes through the CP2102 to UART0. Without it the serial log stops after the ROM bootloader.
