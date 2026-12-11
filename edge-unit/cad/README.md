# Edge Unit CAD: parts from GrabCAD, assembled in Fusion

Owner: Mithil. Started 11 Dec 2026. Purpose: a 3D assembly of the Tier 1 (and Tier 2) Edge Unit to check fit inside the box, cable routes, and heat, and to render Figure 1 for the paper and the February demo.

GrabCAD files are free but need a (free) GrabCAD sign-in to download. Each model is made by a community member: check its dimensions against the real part's datasheet before you rely on it. Prefer **STEP** files; Fusion imports them as solid bodies. Links were found on 11 Dec 2026 and not opened one by one, so open each "Files" tab and pick the STEP version.

## Parts to download

| # | Part (from `docs/edge-unit-plan-for-tatiana.md`) | Tier | GrabCAD model | Fallback |
|---|---|---|---|---|
| 1 | Raspberry Pi 4 Model B | 1 | https://grabcad.com/library/raspberry-pi-4-model-b-1 (2,400+ likes) | Official STEP from raspberrypi.com (Product information portal) |
| 1b | Raspberry Pi Zero 2 W (cheaper option) | 1 | https://grabcad.com/library/raspberry-pi-zero-2-w-1 | Official STEP from raspberrypi.com |
| 2 | Isolated USB-to-RS485 adapter | 1 | https://grabcad.com/library/converter-usb-to-rs232-485-ttl-1 (isolated industrial type) or https://grabcad.com/library/usb-to-rs485-converter-adapter-modbus-1 (dongle type) | Model a box from the seller's dimensions |
| 3 | DS3231 real-time clock module | 1 | https://grabcad.com/library/ds3231-rtc-module-1 | https://grabcad.com/library/ds3231-real-time-clock-module-1 |
| 4 | IP54/IP65 ABS box with cable glands | 1 | https://grabcad.com/library/ip65-waterproof-electronic-junction-box-enclosure-case-outdoor-terminal-cable-ip65-4n45799-1 or https://grabcad.com/library/electrical-box-ip65 | Sketch the box in Fusion to the size you buy |
| 5 | Cable gland PG7 (RS485 and power) | 1 | https://grabcad.com/library/pg7-cable-gland-1 or https://grabcad.com/library/cable-gland-pg7-1 (3.5-8 mm cable) | |
| 6 | 5 V / 3 A power supply | 1 | Not found on GrabCAD | Official Raspberry Pi 15 W USB-C supply STEP from raspberrypi.com, or a simple block |
| 7 | Energy meter, DIN-rail, Modbus (SDM120 class) | 2 | Not found as SDM120. Generic: https://grabcad.com/library/energy-meter-1 (panel type, not DIN) | Model an 18 mm-wide DIN-rail block from the Eastron datasheet; sits in the main board, not in the Edge Unit box |
| 8 | Split-core CT clamp (SCT-013 type) | 2 | https://grabcad.com/library/current-sensor-sct013-sensor-de-corriente-1 | |
| 9 | Relay module (lab rig only) | 3 | https://grabcad.com/library/4-channel-relay-module-5v-no-name-1 | |

Small parts (termination resistor, TVS diodes, terminal block, labels) do not need models. Leave space for a terminal block on the DIN rail or base plate.

## Fusion assembly steps (about 2-3 hours)

1. Make a Fusion project `Edge-Unit`. Upload every STEP file into it.
2. New design `Edge-Unit-Tier1`. Insert the box first and **ground** it.
3. Sketch a base plate (3 mm) inside the box with M2.5 stand-off holes at the Pi's hole spacing (58 x 49 mm for Pi 4).
4. Insert the Pi, RS485 adapter and RTC. Fix each with **As-Built Joints** to the plate. Keep the RTC on the Pi's GPIO pins 1-10 (I2C).
5. Place two PG7 glands on the bottom face: one for the RS485 cable, one for power. Ethernet goes through a third gland or a panel-mount RJ45.
6. Check: **Inspect > Interference** (no clashes), at least 10 mm air above the Pi's processor, the USB-C power plug and microSD reachable without removing the Pi.
7. Tier 2: separate design `Edge-Unit-Tier2-meter` with the meter on a DIN rail and the CT clamp, because these sit in the main board.
8. Optional heat check: **Simulation > Thermal**, Pi load about 4-6 W, box in 40 °C ambient. Record the hottest board temperature.
9. Render one image for the paper (Figure 1 option) and save it to `edge-unit/diagrams/edge-unit-3d.png`. Export the assembly as `edge-unit/cad/edge-unit-tier1.step` (do not commit the downloaded GrabCAD files; their licences vary).

## Done when

- Tier 1 assembly has no interference and all cables leave through glands.
- One render is saved in `edge-unit/diagrams/`.
- Box size bought matches the model.

## Download status (11 Dec 2026)

Downloaded through Chrome (signed in), saved in `parts/` (not committed; see `.gitignore`). STEP files extracted to `parts/step/`.

| # | Part | Status | File for Fusion |
|---|---|---|---|
| 1 | Raspberry Pi 4 Model B | Downloaded | `parts/step/01-raspberry-pi-4b__Raspberry Pi 4 Model B.STEP` (33 MB) |
| 1b | Raspberry Pi Zero 2 W | Downloaded | `parts/step/01b-raspberry-pi-zero-2w__Raspberry Pi Zero 2 W.STEP` |
| 2 | Isolated USB-RS485 converter | Downloaded | `parts/step/02-usb-rs485-isolated__Converter_USB_TO_RS232-485_TTL.STEP` |
| 2b | USB-RS485 dongle | Downloaded | `parts/step/02b-usb-rs485-dongle__USB-to-RS485 Modbus.step` |
| 3 | DS3231 RTC | Downloaded (by hand) | `parts/step/03-ds3231-rtc__DS3231 RTC.step` |
| 4 | IP65 box | Downloaded (by hand) | `parts/step/04-ip65-box__Junction Box Assembly.STEP` (also lid, base and latches as separate STEP files) |
| 4b | IP65 box (alt) | Downloaded (by hand) | `parts/other/04b-ip65-box-alt/`: STEP is inside `STEP.rar` (open with 7-Zip); `Model.stl` imports as a mesh |
| 5 | PG7 gland | Downloaded (by hand) | `parts/step/05-pg7-gland__PG7 Cable Gland.stp` |
| 8 | SCT-013 CT clamp | Downloaded (by hand, SolidWorks only) | `parts/solidworks/08-sct013-ct-clamp/Ensamblaje1.SLDASM`: Fusion opens it directly |
| 9 | 4-channel relay | Downloaded (SolidWorks only) | `parts/solidworks/09-relay-4ch/` : Fusion opens the `.SLDASM` directly |

All 10 models downloaded. Headless download (`tools/fetch_models.mjs`) does not work: GrabCAD's CDN refuses headless browsers, and automated clicks in Chrome stopped after 5 files, so the last 5 were downloaded by hand.

Not from GrabCAD: the 5 V power supply (official Raspberry Pi STEP) and the SDM120 meter (draw an 18 mm DIN block).

## Fusion assembly, first pass (11 Dec 2026)

Script: `fusion/EdgeUnitAssembly/` (Fusion: Shift+S, then Run). Outputs are in `results/`: `assembly_report.json`, `edge-unit-tier1.png` (also copied to `../diagrams/edge-unit-3d.png`) and `edge-unit-tier1.step` (32 MB, whole assembly).

- Box: 240 x 202 x 165 mm outside, 216 x 146 mm inside floor.
- Pi 4, isolated RS485 converter and DS3231 lie on a 3 mm base plate with a 6 mm gap. All three fit, with about 90 mm of air above them under the lid.
- Clashes: only small overlaps (under 2 mm³) inside the vendor models themselves, plus the two PG7 glands in the wall (no hole cut yet). No board touches another board or the box.
- Saved by hand to the Fusion cloud as `Edge-Unit-Tier1` (the script's own save failed with `InternalValidationError`).
- Not done: holes for the glands, the power supply and the SDM120 meter are still to add.
