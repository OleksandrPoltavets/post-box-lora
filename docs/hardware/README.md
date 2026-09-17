# Heltec board reference

Source: https://resource.heltec.cn/download/ (downloaded 2026-09-17).

- Sender — `Wireless_Stick_Lite_V3/`: `HTIT-WSL_V3(Rev1.1).pdf` (datasheet), `HTIT-WSL_V3_Schematic_Diagram.pdf`, `HTIT-WSL_V3.png` (pinmap).
- Receiver — `WiFi_LoRa_32_V3/`: `HTIT-WB32LA_V3(Rev1.1).pdf` and `HTIT-WB32LA_V3.2.pdf` (datasheets), schematics for V3, V3.1 and V3.2, `Wi-Fi_LoRa32_V3.2_Pinmap.png`.

Local copies live in `vendor/` (gitignored — Heltec's copyright notice forbids redistribution). Re-download from the URLs above on a fresh clone.

Everything below was read off the schematics, not copied from forum posts.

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

## Sender — Wireless Stick Lite V3 (one schematic revision)

- Charger: **TP4054**, 1.25 mm 2-pin battery connector (JP1). No separate protection IC on the schematic (no DW01/FS312) — the datasheet's "overcharge protection" is only the charger's termination. Nothing stops over-discharge.
- LDO: CE6260B33M.
- No OLED fitted (the schematic block is empty), so GPIO 17/18/21 are free on this board.
- `ADC_Ctrl` (GPIO37): **LOW = divider on.** The gate of the P-MOSFET is pulled up to 3V3 while the source sits at VBAT. With a full cell (4.2 V) that leaves V_GS ≈ −0.9 V, close to the AO3401 threshold. The divider may leak a few µA while "off". Suspect this first if the measured sleep current is high.

## Receiver — Wi-Fi LoRa 32 V3 / V3.1 / V3.2

Check the silkscreen for the revision. The schematics differ in two places:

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
