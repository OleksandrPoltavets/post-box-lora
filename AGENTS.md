# Repository Guidelines

## Scope & Precedence
- This file is the source of truth for `post-box-lora`. `CLAUDE.md` only points here.
- The parent `../AGENTS.md` (homeassistant staging workspace) still applies for live-host safety, MQTT, secrets, and Home Assistant deployment. This file adds the post-box specifics.
- Explicit user instructions in the chat override this file.

## What this is
A LoRa point-to-point "post arrived" sensor for the wooden letterbox behind the first-floor front door. Zigbee and Wi-Fi do not reach out of the box (range test 2026-09-09); mmWave was ruled out 2026-09-08. It is also the first LoRa build, so it doubles as a research vehicle.

- Linear: project **Post box LoRa**, team AXP — https://linear.app/axpinsoft/project/post-box-lora-c2d96169c550. Five milestones in order: **0 Bench → 1 Link → 2 Node → 3 Home Assistant → 4 Install**. Issues AXP-191…AXP-200, write-up AXP-167.
- Wiki (design notes, measurements, parts): `~/axp-wiki/Resources/Zigbee-Devices.md` § post-box (2026-09-08 … 2026-09-16), `~/axp-wiki/Resources/Electronics-Inventory.md`, `~/axp-wiki/Daily/2026-09-15..17.md`. At project close these move to a new `Resources/LoRa` page (AXP-167).
- **Out of scope:** LoRaWAN, a gateway, ChirpStack, Meshtastic, a second node.

## Hardware
| Role | Part | Notes |
|------|------|-------|
| Sender (in the box) | Heltec Wireless Stick Lite V3, 868 MHz (ESP32-S3 + SX1262) | IPEX antenna. PicoBlade 1.25 mm battery connector. Board rev **V3.2**. TP4054-class charger (`LTH7R`), **no protection circuit**. No display. |
| Receiver (at home) | Heltec Wi-Fi LoRa 32 V3, 868 MHz, 0.96" OLED | Board rev **V3.2**. SMA antenna + IPEX→SMA pigtail. USB powered. Joins Wi-Fi, reports to HA. |
| Receiver enclosure | MakerWorld 1745423, "Heltec V3 Desktop Case", remixed by DJMOJO (CC BY-SA): https://makerworld.com/en/models/1745423 | Printing 2026-09-24. SMA through the top, OLED window on the front. Its top carries the Meshtastic logo, which is decoration only: the receiver runs ESPHome. Fit not yet recorded. |
| Flap sensor | MC-38 reed + magnet (NO: closes when the magnet is near, 18 ± 6 mm) | Two bought, one spare. |
| Battery | 1× Panasonic NCR18650B 3350 mAh with solder tabs (66.5 mm tab to tab), taped into the printed case's cell bay, through a slide switch | No holder: the leaf-spring holder TinyTronics 002633 is 77.5 mm long and the cradle is 75 mm (2026-09-19). Verify polarity of the Heltec pigtail against the silkscreen at first connection. |
| Enclosure | Printed, our own design: `3d-enclosures/sender-case/` | **rev 2**, 50.7 × 87.7 × 25.9 mm, PETG, A1 mini at 0.4 mm. Holds the cell, the board, the reed connector (a KF301 screw terminal, replaced by a 3.5 mm jack on 2026-09-24), a slide switch in the battery lead, and an SMA bulkhead. Rev 1 was printed 2026-09-21 and its faults are listed in the case README. |
| Case fasteners | 4× M1.6 × 6 into M1.6 brass heat-set inserts (4 mm long, 2.5 mm OD) | Base holes 2.25 mm × 4.6 deep, melted in with a soldering iron; lid holes 2.2 mm, heads (1.0 × 2.7 mm) sink flush in 3.2 × 1.1 mm pockets in the 3.0 mm lid. Rev 2's 1.9 mm holes were too tight and its 1.6 mm pockets too deep. Rev 1 specified M2 × 12 self-tapping into 1.7 mm pilots and **no screw would go in**. |
| Reed connector | 3.5 mm panel jack in an 8 mm hole in the service end wall (2026-09-24) | Replaces the KF301 2-pin screw terminal. The operator drilled the hole into the built v1 case where the reed wire slot was; `sender_case_v2.py` has the same hole and no terminal nest. |
| Power switch | Slide switch, body 15 × 5.7 × 5.5 mm, 19.5 mm over the lugs, lever sweeps 6.7 mm | In the battery + lead, upright on the cell-side wall. **Wire it so up = ON**, which is what the case says. Charging needs it ON: the Heltec hangs its charger and its ESP32 off the same node. |

Parts came from TinyTronics order #696058 (delivered 2026-09-17, unboxed in AXP-191).

Pinouts, power paths, and revision differences, read off Heltec's schematics: **`docs/hardware/README.md`**. Check it before choosing a GPIO. Receiver OLED is SDA 17 / SCL 18 / RST 21, powered by Vext (GPIO36 LOW).

## Decided — do not re-derive
- **Never power either board without its antenna fitted.** It destroys the SX1262 output stage. u.FL is rated ~30 mating cycles: fix the antenna to the enclosure, not the connector.
- **The case is printed lid-down.** Both STLs export print-side-down, so a slicer that drops them on the bed is already right. In the first layer the lid's lettering reads **mirrored** — if it reads normally the lid is upside down and its plate is floating 13 mm on two fins.
- **SX1262 on Heltec V3:** `tcxo_voltage: 1.8V`, `rf_switch: true` (DIO2), SPI pins CS 8, CLK 9, MOSI 10, MISO 11, RST 12, BUSY 13, DIO1 14. 868 MHz EU band.
- **Reed geometry is rest-open:** magnet on the flap, reed on the fixed wall where the flap arrives when pushed. A closed contact at rest costs ~70 µA through the pull-up — half the sleep budget.
- **Wake pin: GPIO4** (`sender.yaml`, 2026-09-22). GPIO 2–7 are the RTC-capable, ADC1, free pins; **not GPIO3**, a strapping pin on the S3. Reed wired GPIO4 to GND, internal pull-up, contact open at rest. Taken: 0 PRG, 1 battery ADC, 8–14 LoRa, 15/16 32 kHz crystal, 19/20 USB, 35 LED, 36 Vext, 37 ADC_Ctrl, and 17/18/21 OLED on the receiver.
- **Battery reading on the sender:** GPIO1, VBAT = V_ADC × 4.9 nominal, **calibrated to × 5.063** (2026-09-23): ×4.9 read 3964 mV against 4096 mV on a multimeter at the cell tabs, USB off, steady across wakes. **Checked the same day, cell only: meter 4.169 V, HA 4.161 V** (−8 mV, inside the meter's accuracy). On USB the board reads ~40 mV above the cell tabs — charge current through the leads and switch — so compare only with USB off. One-point calibration; take a second point near 3.7 V and move to `calibrate_linear` if the error is not a pure ratio. GPIO37 (`ADC_Ctrl`) switches the divider on only while sampling: **LOW = on, HIGH = off** on our Stick Lite V3.2 (bench 2026-09-18). "Off" still leaks ~1.5 µA at 4.0 V — see `docs/hardware/README.md`.
- **`ext0` wake is level-triggered.** Before sleeping, wait for the pin to return to its inactive level, with a timeout, so a letter jamming the flap cannot loop the node flat.
- **Send `flap` only when `wakeup_cause == ext`.** A slammed door can brown out the ESP32; a plain boot must stay silent. The tabbed cell removes the spring-contact bounce, so the ~1000 µF reservoir capacitor is **dropped** (2026-09-20) — add it only if a slam ever produces a false `flap`.
- **Heartbeat every 12 h** with `vbat_mV`, so a dead node is visible and the real battery curve gets logged. A `flap` restarts that clock, which is wanted: traffic is proof of life.
- **Deep-sleep current is measured: ≤ 10 µA** (AXP-192, 2026-09-22, cell only, `sender-sleep-test.yaml`). Read it as "under ~20 µA" — the `RM113D` has no µA range and that is one count. Against 3350 mAh and a 147 µA ≈ 2.3 years budget, that is ~10× of headroom. The gotchas were applied together, chiefly the SX1262 **cold** sleep (~0.6 µA versus ~600 µA warm): `docs/hardware/README.md` § "Deep-sleep measurement".

## Open decisions
- **AXP-194 is closed: ESPHome.** `sender.yaml` is the node firmware, bench-validated 2026-09-22 (see Validation). RadioLib had one argument, power, and ≤ 10 µA removed it.
- **Radio parameters — AXP-195.** First run done 2026-09-18 (`docs/range-test.md`): SF7 / 125 kHz at 14 dBm, closed box on floor 0 to the shelf on floor 2, 87/87 packets, RSSI avg −60 dBm, SNR +12 dB — ~55 dB of margin. SF7 / 125 kHz stays. Still open: the lowest TX power that keeps a safe margin.
- **Protected cell or not — AXP-200**, from the 30-day heartbeat curve, logged in `docs/battery-log.md`. First day on the cell (2026-09-24): flat at 3.97–4.02 V, no drain visible above the ~±35 mV noise.
- **"Collected" is manual for now — AXP-212 adds it for real.** Only the flap has a reed, so HA cannot see the post being taken out: the latch clears only when someone taps **Collected** or the dashboard switch. Forget, and the next letter makes no notification (one per latch). AXP-212: the spare MC-38 on the collection door, `ext1` wake on GPIO4 + GPIO5, `event: "collected"`, a third wire into the case. Best done before the install (AXP-199).

## Packet contract
Shared by sender and receiver — change both together. **The sender half is implemented and bench-tested** (`sender.yaml`, 2026-09-22); the receiver half is too (`receiver.yaml`, AXP-193).
- Node: `{node_id, seq, event: "flap", vbat_mV}` on reed wake; `{node_id, seq, event: "heartbeat", vbat_mV, wakes}` on timer wake. The receiver adds `rssi`/`snr`.
- Bench test: `{node_id, seq, event: "test", vbat_mV}` every 10 s, USB powered — `sender-sleep-test.yaml` sends one of these per wake.
- `seq` survives deep sleep (ESPHome `restore_value`), so a gap at the receiver means a lost packet, not a reboot.
- **`uptime_s` was replaced by `wakes`** (2026-09-23). Uptime was always 0 — deep sleep makes every wake a fresh boot. `wakes` counts every wake including the silent ones, so `wakes` climbing much faster than `seq` between two heartbeats means something is waking the node without producing a packet: a bouncing flap, or one jammed and released. Both counters survive deep sleep and reset only on power loss.
- **The receiver half is done (AXP-193; an earlier note here called it AXP-197, which in Linear is the sender node), confirmed in Home Assistant 2026-09-23.** A reed touch produced `Last event: flap`, `Last packet: {"node_id":"postbox","seq":108,"event":"flap","vbat_mV":4013}`, `Packet seq 108`, `Post battery 4013 mV`, RSSI −23 dBm, SNR 13.0 dB, and a `Post box` event of type `flap`. `Node wakes` stays `Unknown` until the first heartbeat, which is correct — `wakes` rides only on that packet.
- **Template sensors are blank after a receiver reboot** until the next packet, which with a 12 h heartbeat can be most of a day. Harmless as long as automations trigger on the `Post box` event rather than on a sensor; HA's history keeps the earlier battery readings either way.
- **The receiver decodes the JSON; it does not interpret it.** `receiver.yaml` splits a packet into `Last event`, `Post battery`, `Packet seq`, `Node wakes`, `Last RSSI`, `Last SNR`, keeps the raw text in `Last packet`, and drops anything whose `node_id` is not `postbox`. Latching, notification and alerting stay in HA (AXP-196), so behaviour changes still cost no reflash.
- **The receiver works without HA; HA only listens.** (2026-09-23, after a first version read the latch back from HA — rejected: the sender/receiver pair must not depend on HA.) The receiver computes battery % (4.2 V = 100 %, 3.3 V = 0 %, linear) and a signal word (link margin = RSSI + 124 dBm, the SX1262 sensitivity at SF7 / 125 kHz: Excellent ≥ 40 dB / Good ≥ 25 / Fair ≥ 10 / Poor) and publishes them as `Post battery level` and `Signal`. **Those thresholds live only in `receiver.yaml`**; HA's `postbox_battery_level` and `postbox_signal` just copy them. Time comes from SNTP, not HA. The OLED: **letters today** (`3 letters` / `No post today`, one per flap, 10 s bounce window like HA's counter, day-stamped so it zeroes at midnight and survives a reboot), battery % and volts, the signal word, and `Last post HH:MM` (or the last event with time and seq when there is no post today). The latch and the delivery count stay HA-only, because only HA sees the Collected tap.
- **HA automates on the `Post box` event entity, not on `Last event`.** Two flaps in a row publish the same string, so a text sensor produces no state change and the second letter is invisible. The event entity fires every time.
- `receiver.yaml` needs a bare `json:` block. Nothing else in it pulls ArduinoJson in, and without it `json::parse_json` does not compile.

## Home Assistant side (AXP-196)
- The receiver only reports raw packets. Latching, notification, and alerts live in HA, so logic changes need no reflash.
- **All of it is one package:** `../configs/packages/post_box.yaml` (parent repo), live as `/opt/homeassistant/config/packages/post_box.yaml`. That folder is owned by `axp`, so no `sudo install`. Reload input booleans, template entities and automations after a change; no restart.
- Entities: `input_boolean.post_in_box` (latched by a flap, cleared by hand), `sensor.postbox_battery` (V), `sensor.postbox_battery_level` (%, copied from the receiver), `sensor.postbox_last_seen`, `sensor.postbox_rssi`, `sensor.postbox_snr`, `binary_sensor.postbox_online` (a packet within 25 h). `sensor.postbox_signal` (the receiver's word, copied), `counter.post_deliveries`. The `postbox_` prefix is deliberate: `sensor.post_box_battery` and `sensor.post_box_last_seen` already exist from the abandoned Zigbee sensor.
- The sensors are trigger-based templates on the receiver's entities, so they keep the last good value through a receiver reboot and an HA restart.
- Automations: `Postbox: post arrived` (every flap: latch, `counter.post_deliveries` +1, notify with the count and a "Collected" action button; a flap within 10 s of the last counted one is a bounce), `Postbox: collected` (the button clears the latch; clearing the latch anywhere zeroes the counter and removes the notification), `Postbox: heartbeat missed` (online goes off), `Postbox: low battery` (3.5 V, 3.4 V). Notifications go to `notify.mobile_app_sancho_iphone`; "post arrived" also to `notify.mobile_app_iphone_iot`.
- Automations that react to receiver entities use `not_from`/`not_to: [unknown, unavailable]` so a receiver reconnect is not a phantom delivery.
- **`not_from` does not cover an HA restart.** HA restores the `Post box` event entity with its last flap from *no* previous state, and that passes `not_from`: the 2026-09-23 restart produced a phantom "post arrived". So `Postbox: post arrived` also requires the event to be under a minute old, and `postbox_last_seen` takes the event's own timestamp, not `now()`. The same restart confirmed the rest: `Post in box` stayed on, and the `counter:` block needed that restart to exist at all — a YAML reload cannot start an integration that was not loaded.
- Dashboard: the **Post** view of the Mobile Dashboard (`/mobile-dashboard/post`), tracked as `../configs/post_box_dashboard_view.yaml`. The dashboard is UI-managed, so HA does not read that file: paste it via the view's *Edit in YAML*. Backup of the dashboard before it was added: `.storage/lovelace.mobile_dashboard.bak-20260923-postview` on the host.
- **Deployed 2026-09-23** (md5 `899c8a4d`): `check_config` clean, the three reloads returned 200, all eleven entities exist, no log errors. The sensors read `unknown` until the next packet. **Reed touch end to end: latch on + notification on both phones** (2026-09-23). The first try seemed silent only because the latch was already on from an earlier flap: "one notification per latch" makes a second flap silent by design, so clear the latch before every test. (Superseded: every flap now notifies, see below.) The RSSI/SNR sensors first pointed at `floor_2_…` IDs that do not exist; the receiver's `last_rssi`/`last_snr` are the older `sensor.post_box_receiver_*`. Still to test: the **Collected** button, and the latch through an HA restart. The old Zigbee `New Post Arrived` automation is deleted.
- **Notify per letter, not per latch** (2026-09-23, changed from the ticket's "one per latch"): with post collected once a day, a per-latch rule hid every letter after the first. Each notification carries tag `postbox`, so the phone shows one message that updates, not a stack. **The count is letters, one per flap** (operator's choice): a flap within 10 s of the last counted one is taken as the flap bouncing. Two letters pushed in together are one flap and count once. The window went 2 min → 30 s (visits) → 10 s (letters) on the same day; `counter.post_deliveries` kept its ID, its name is now `Post letters`.

## Layout & build
`receiver.yaml` works on the bench (2026-09-18). Layout:
- `receiver.yaml` — ESPHome receiver. `sender.yaml` — **the node firmware**: reed wake on GPIO4 sends `flap`, a 12 h timer sends `heartbeat`, a plain boot sends nothing; then cold-sleeps the radio and deep-sleeps.
- **The white GPIO35 LED is the node's only status output.** Three slow blinks = powered on, alive, sleeping. One quick blink = a packet just went out. Nothing on switch-on means no power. The red LED beside the USB socket is the charger, not ours.
- `sender-sleep-test.yaml` — AXP-192 only: boot, one packet, radio **cold** sleep, deep sleep 10 min. Not the node firmware. Compiles (2026-09-22).
- **`receiver.yaml` is also deployed** as `/opt/esphome/config/post-box-receiver.yaml` on `axp-server` (ESPHome Device Builder), with `post_box_receiver_api_key` in that folder's `secrets.yaml`. Edit here first, then copy it there; the two copies can drift. **In sync as of 2026-09-23** (md5 `f1cffc77`, OLED small font 12 px — at 10 px a 0 read as an 8, flashed over OTA from the Mac with `esphome upload receiver.yaml --device post-box-receiver.local`), backup on the host as `post-box-receiver.yaml.bak-20260923`. The deploy is two commands the operator runs — Claude Code's auto mode blocks remote writes:

  ```bash
  scp receiver.yaml axp-server:/home/axp/post-box-receiver.yaml
  ssh axp-server 'sudo install -o root -g root -m 644 /home/axp/post-box-receiver.yaml /opt/esphome/config/post-box-receiver.yaml'
  ```
- `secrets.yaml` — gitignored. Reference Wi-Fi and API keys with `!secret`, like the ESPHome configs in the parent repo (`../th16-rf/th16-rf.yaml`).
- `build/` — gitignored. All compile output, captures, and scratch go here, never `/tmp`.
- `3d-enclosures/sender-case/` — **the sender case we print**: `sender_case.py` is the model, every fit a named constant; it runs a numeric audit and refuses to export if a clearance fails. `verify_stl.py` reads the exported STLs back and checks the shapes, because the numbers agreeing with each other is not the same as the model matching them. `layout.py` draws the labelled top view. Details and the measured part sizes in its `README.md`.
- `3d-enclosures/` also keeps the first attempt (Thingiverse `7144010`, CC BY-SA, printed and rejected 2026-09-19: it is built around a panel USB-C socket, an SMA bulkhead and a 12 mm button we neither have nor need).
- `docs/` — measurements and bench notes worth keeping in the repo; long-form learning goes to the wiki. `docs/hardware/vendor/` holds Heltec's PDFs locally and is gitignored (their copyright notice forbids redistribution).

## Validation
- Compile before claiming a config works. Flash only with the antenna fitted.
- Bench link: packets received with sequence numbers contiguous, RSSI/SNR logged.
- Node: reed wake sends exactly one `flap`; a held-open flap does not loop; a power-bounce reboot sends nothing; heartbeat arrives on schedule; sleep current measured and recorded.
- **Node validation passed on the bench, 2026-09-22**, reed on GPIO4 to GND, `sender.yaml`, serial log on USB:
  - quick magnet touch → one `flap`, and the release wake 1.3 s later was silent;
  - magnet held 29 s → one `flap` when it closed, nothing during the hold, nothing on release;
  - RST button → silent, as is the boot after flashing;
  - heartbeat on schedule (run with `-s heartbeat_interval 30s`), `vbat_mV` steady and tracking the charger.
- **Link validated end to end, 2026-09-23.** Both boards on USB on the bench, reed touched twice: the receiver logged `seq 106` and `seq 107`, `event: flap`, `vbat_mV 4116`, RSSI −34 and −53 dBm, SNR 13.2 and 12.5 dB, with no "not ours" warning — so the JSON parsed. **Recent ESPHome logs sensor publishes below DEBUG**, so the entity states do not appear on the serial log; check the OLED or Home Assistant instead.
- **Identify the board by MAC before flashing.** Sender `ac:a7:04:06:1c:38`, receiver `e8:3d:c1:e2:b7:ec`; read with `python -m esptool --port <dev> read-mac`. The `/dev/cu.usbserial-*` names are assigned in plug order and **swapped between two sessions on 2026-09-23** — flashing the wrong config onto a board is one careless assumption away.
- **Bench tip:** override the heartbeat rather than editing the file — `esphome -s heartbeat_interval 30s compile sender.yaml`. **`esphome upload` does not rebuild**, so compile with the same `-s` first or you will flash the previous binary. An hour went into that on 2026-09-22.
- HA: entity appears, latch survives an HA restart, heartbeat-missed alert fires.
- **HA validated 2026-09-23 (AXP-196 closed):** flap → latch on, count +1, notification on both phones; a second flap after 10 s → "2 letters waiting"; Collected (phone or dashboard) → latch off, count 0, notification cleared; latch held through an HA restart. Not yet seen live: the heartbeat-missed and low-battery alerts, and the restart phantom-flap fix (next restart). If Collected stops resetting the count, check that `Postbox: collected` is enabled — it was found switched off once, cause unknown.

## Git
- Own repo: `OleksandrPoltavets/post-box-lora` (private). It sits inside the `homeassistant` workspace but is gitignored there — commit here, not at the root.
- Keep commits focused. Mention the board, pins, radio parameters, or packet-format changes a commit touches.
