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

## Security

- First setup runs a WPA2 SoftAP portal (`nightstand-XXXX`) whose random passphrase is new every boot and
  shown only on the screen (with a Wi-Fi QR code), so joining it proves you are at the device. The setup
  form never shows or reuses stored passwords; every password is entered again. It asks for an admin
  password (8+ characters), kept in NVS.
- On the LAN, the settings page (`/`, `/config`, `/save`), firmware upload (`/update`) and `/screenshot`
  require HTTP digest auth as user `admin`. POSTs with an `Origin`/`Referer` from another host are refused.
- On the authenticated LAN form, a blank password field keeps the stored value only while the Wi-Fi SSID / MQTT host is unchanged, so a
  stored password is never sent to a new network or broker.
- OTA: a new image must boot and reach MQTT within 3 minutes or the previous image boots again.
- **Out of scope:** signed OTA images, secure boot and flash encryption. Anyone with the admin password, or
  USB access to the board, can install any firmware; the MQTT and Wi-Fi passwords in NVS are readable over
  USB. Plain MQTT (no TLS) is used.
