#pragma once
#include <WebServer.h>

// Web firmware upload at /update (from esp32-wireless-thermostat's ota_web_updater),
// plus /screenshot (BMP of the last frame). The server is serviced from the main
// loop, so Update.write runs on the loop task's internal-RAM stack.
void ota_web_setup(WebServer& server);
bool ota_in_progress();
// Uploads need the admin digest auth and are refused while the running image is
// still unconfirmed. Rollback guard: an unconfirmed image (first boot after OTA) is marked valid once
// healthy within 3 minutes (MQTT connected; Wi-Fi up when MQTT is not
// configured yet, see ota_image_healthy), else the previous image boots.
void ota_rollback_begin();
void ota_rollback_check(bool healthy);
