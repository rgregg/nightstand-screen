# Nightstand Screen — Firmware Design

Status: draft for Ryan's review (2026-11-29). Enclosure is a separate, later design.

## Intent

Two bedside touchscreens, one on each side of the primary-bedroom bed. Each one controls what the
`dashboard-bedroom` HA dashboard controls today: lights, the shades and HVAC. Each one also works as a clock that
follows the room's light, and is fully dark at night until tapped. The screens are set up and changed with the **existing NSPanel Lovelace UI add-on and its web editor**
(Ryan's fork, `~/github/rgregg/nspanel-lovelace-ui`). Adding a button means editing it in the editor; it never
means reflashing firmware.

The way to get there: the boards run new firmware that **acts like an NSPanel display**. To the add-on, each
screen is just another panel.

## Goals

- Speak the NSPanel Lovelace UI panel protocol over MQTT, so the unmodified add-on drives the screen.
- Render the card types the bedroom needs: screensaver, `cardGrid`, `cardEntities`, `cardThermo`, the light
  detail popup (`popupLight`), the cover/shade popup (`popupShutter`), page navigation, and `popupNotify`
  (the add-on's message/prompt page).
- Adjust the backlight automatically from a room light sensor, so the screen is barely visible in the dark and
  readable in daylight.
- Report the lux reading to Home Assistant.
- OTA updates once flashed. The first flash is over USB-C.

## Non-goals (v1)

- Media, alarm, power, QR and unlock cards. They can be added later, card by card.
- Any change to the add-on or editor. A larger-screen panel model (more rows or tiles per page) is a possible
  later add-on change, done only if the EU layout feels cramped.
- An on-device settings UI beyond what Wi-Fi/MQTT provisioning needs.
- The enclosure (a separate design; see Constraints for what it must provide).

## Anti-goals

These would make it a failure even if it technically works:

- **A screen that lights up the bedroom at night.** In a dark room the backlight is off, with no glow at all.
- **Accidental actions in the dark.** A tap on a sleeping or screensaver screen only wakes it. It must never
  toggle the thing under your finger.
- **Wedging like the furnace display.** No blocking network calls in the UI or main loop: weather comes from
  the add-on, and the firmware fetches nothing itself. A watchdog reboot must not be the normal recovery path.
- **Two code paths to configure the panel.** All page content comes from the add-on. No entities are
  hard-coded in the firmware.

## Hardware

- **Board:** Sunton `ESP32-8048S043C` (DIYmalls `ESP32-8048S043C-I`): ESP32-S3, 16 MB flash, OPI PSRAM,
  800×480 16-bit RGB panel, GT911 capacitive touch, CH340 USB-C. It's the same board as the furnace thermostat
  display. Ryan has two.
- **Light sensor:** VEML7700 breakout (Adafruit #4162, STEMMA QT), one per screen, on the board's 4-pin I2C
  header `P4` (GND / 3.3V / IO17 SCL / IO18 SDA; per the thermostat firmware, `kSensorI2cSda = 18`, `kSensorI2cScl = 17`). That's the same header and pins the thermostat uses for its
  AHT20. Ryan bought a 2-pack of Adafruit-style VEML7700 clones (pin headers: VIN / 3Vo / GND / SCL / SDA,
  address 0x10). Wiring: board 3.3V→VIN, GND→GND, IO18→SDA, IO17→SCL; leave 3Vo unconnected. (Pins are set in software, so a swapped pair is fixable in firmware.)
- **Power:** USB-C from a wall adapter at the nightstand.

## Approaches considered

| | Approach | Trade-off |
|---|---|---|
| **A (chosen)** | Custom PlatformIO/Arduino + LVGL firmware that acts like an NSPanel over MQTT (Tasmota-style topics). Board setup code is copied from `esp32-wireless-thermostat`. | Every card has to be drawn in LVGL. The add-on and editor work unchanged, and the board code is already proven. |
| B | ESPHome + LVGL, using the add-on's `use_ha_api` mode (`esphome.nspanel.data` events). | Wi-Fi, OTA and the HA link come free, but ESPHome LVGL is static YAML. Building pages at runtime from protocol strings would be all C++ lambdas, which fights the framework. |
| C | Add a new larger-screen panel model to the add-on and editor | Not on its own; a possible follow-up on top of A. |

Ryan went with A.

## Decisions made

- **Protocol mode:** MQTT. The panel subscribes to `cmnd/<panel>/CustomSend` and publishes
  `{"CustomRecv":"..."}` to `tele/<panel>/RESULT`, the same as a Tasmota NSPanel. Each screen is configured as
  its own panel in `panels.yaml` / the editor.
- **Panel model:** report and lay out as `eu` (landscape 480×320), scaled to 800×480 (about 1.67×, with a slight
  letterbox or stretch, builder's call). The add-on decides how many entities go on a page from the model, so
  EU page sizes apply: 4 rows on entities, 6 tiles on a grid.
- **Firmware updates:** the add-on tries to push Nextion `.tft` updates. The panel reports display version
  **55** (`DISPLAY_VERSION` in the fork's `firmware.py`) in its `event,startup,<ver>,eu` message, and the panel
  config sets `updateMode: manual`, so the add-on never tries to flash a TFT.
- **Brightness:** the add-on still decides the panel's state. `dimmode~<dim>~<active>~…` gives the sleeping and
  active brightness. Within that, the light sensor sets the actual backlight PWM through a lux→brightness
  curve, and the add-on's value for the current state is the ceiling. **Below a dark-room lux threshold the
  backlight is fully off (Ryan's decision)**, even on the screensaver; there is no faint night clock. A tap
  wakes the screen to a readable level for the add-on's timeout, then it goes dark again. Hysteresis around the
  threshold stops a lamp's fade or a passing headlight from flicking it on and off. Changes are smoothed (no
  visible stepping).
- **Lux to HA:** publish lux as an MQTT-discovery sensor, one per panel.
- **Tap to wake:** the first touch on the screensaver or a dimmed screen only wakes it. That is the standard
  NSPanel behavior; keep it. *(Claude's call)* The rule also covers an active page that the light sensor has
  turned below a readable level: the firmware swallows that tap and brightens to readable, whatever the
  add-on's page state is.
- **Clock during outages** *(Claude's call)*: the firmware keeps local time through SNTP (UDP, non-blocking;
  not HTTP). While the add-on is sending `time~`, the panel shows the add-on's string. If no `time~` arrives for
  more than 2 minutes, the panel renders its own HH:MM so the bedside clock never freezes on a wrong time.
- **Popups render the full protocol** *(Claude's call)*: `popupLight` and `popupShutter` draw whatever
  features the add-on sends for the entity (brightness, color temperature, color; position, tilt), not a
  brightness-only or position-only subset.
- **Two screens, two panels:** identical firmware. Each screen's identity (topic name) comes from runtime
  config, not a build flag.
- **Repo:** a new repo, `rgregg/nightstand-screen`. Board/display/touch/backlight/OTA/provisioning code is
  copied from `esp32-wireless-thermostat` rather than shared as a library.

## What the bedroom pages hold (from `dashboard-bedroom`, 2026-11-29)

- Lights: `light.north_bedroom_lamp` (Ryan's), `light.south_bedroom_lamp` (Krista's),
  `light.master_bedroom_main_lights`, `switch.bedroom_christmas_tree`
- Bathroom: `light.primary_bedroom_bathroom_main_lights`, `light.primary_bedroom_bathroom_shower_lights`,
  `switch.primary_bedroom_closet_main_lights`, `light.primary_bedroom_bathroom_vanity_lights`, `switch.towel_warmer`
- Shades: `cover.east_windows`, `cover.south_shade`. On the dashboard these are open/close/50%/stop buttons; on
  the panel they become cover rows plus `popupShutter`.
- HVAC: `climate.primary_bedroom_ac`, `climate.ditra_heat_e_rs1` (floor heat), one `cardThermo` each.
- Not in v1: the dashboard's alarm panel and the temperature/humidity trend tiles.

## Protocol references

The add-on is the source of truth for what the panel receives and must send back:

- Commands sent to the panel: `nspanel-lovelace-ui/rootfs/usr/bin/mqtt-manager/libs/panel_cmd.py` (`pageType~`,
  `entityUpd~`, `entityUpdateDetail~`, `entityUpdateDetail2~`, `time~`, `date~`, `weatherUpdate~`, `dimmode~`,
  `timeout~`, `color~`, `statusUpdate~`).
- Events from the panel: `panel.py` `customrecv_event_callback` (`startup`, `sleepReached`, `buttonPress2`,
  `pageOpenDetail`, …).
- Page payload layouts: `ha_cards.py`, `panel_cards.py`, and the original Nextion HMI sources in `HMI/` and
  `HMI/code_gen/pages`.
- Icons are sent as MDI glyph characters (`libs/icon_mapping.py`), and colors are RGB565 integers. The firmware
  needs an LVGL font with those MDI glyphs at the same code points.
- `tests/` and `test-msg-gen.py` in the fork can drive a panel with recorded or generated messages.

## Constraints

- No outbound HTTP from the firmware.
- The UI must stay responsive while MQTT or Wi-Fi is down: show the last-known page, mark the panel offline, and
  reconnect in the background.
- Secrets (Wi-Fi, MQTT credentials) stay out of the repo; nothing per-device is compiled in.
- **First-boot setup (Ryan approved):** with no saved settings, the screen shows "Join Wi-Fi
  `nightstand-XXXX`" plus a QR code and runs a SoftAP captive portal. The form collects Wi-Fi SSID/password,
  MQTT host/user/password, and panel name (which sets the `cmnd/<panel>/` and `tele/<panel>/` topics). Saving
  reboots onto Wi-Fi and sends `event,startup`. The same settings page stays available at the device IP. Holding
  BOOT at power-on wipes the settings. It extends the thermostat's `softap_provisioning.cpp`; no BLE provisioning.
- **Board choice (2026-11-29):** stay on the Sunton ESP32-8048S043C. The Waveshare ESP32-S3-Touch-LCD-4.3 that
  was considered switches its backlight through the CH422G IO expander, which is on/off only with no PWM, so it
  can't do lux dimming without a hardware mod.
- Per Ryan's MQTT-auth work, each panel gets its own MQTT login.
- **Enclosure requirements set by this design:** a small aperture for the VEML7700 in the bezel, away from the
  screen edge, with a light-tight pocket so the backlight can't reach the sensor; access to the USB-C port for
  power; and access to (or a pinhole for) the BOOT/RST buttons.

## Left to the builder

- Firmware structure, LVGL version (the thermostat uses LVGL 8.3), and how pages are built from protocol messages.
- Exact scaling and font sizes from EU layout to 800×480, and the visual style, as long as it reads as the
  NSPanel card design.
- The lux→brightness curve and smoothing constants (tune on the real panel in a dark room).
- Whether to include a desktop (SDL) preview build like the thermostat's.
- The test approach: protocol parsing and page-model code should be unit-testable on native.

## Rollout

1. Build and flash one board. Add it as a panel in the add-on (from the bench, then the bedroom), and recreate
   the bedroom pages in the editor.
2. Flash the second board and configure the other side.
3. Enclosure design (separate brainstorm), then print.
