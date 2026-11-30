# nightstand-screen

Firmware for a Sunton ESP32-8048S043C (ESP32-S3, 800x480 RGB panel, GT911 touch) that acts as an
[NSPanel Lovelace UI](https://github.com/joBr99/nspanel-lovelace-ui) panel over MQTT, so the add-on and its
editor drive the screen unchanged. A VEML7700 light sensor sets the backlight, fully dark in a dark room.

Status: early bring-up. See [docs/design.md](docs/design.md) and [docs/plan.md](docs/plan.md).

## Build

```sh
pio test -e native-tests   # portable core, unit tests
pio run -e nightstand      # firmware
```
