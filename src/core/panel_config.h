#pragma once
#include <cstdint>
#include <optional>
#include <string>

// Everything per-device. Nothing here is compiled in; it is set through the portal.
struct PanelConfig {
  std::string wifi_ssid, wifi_pass, mqtt_host;
  uint16_t mqtt_port = 1883;
  std::string mqtt_user, mqtt_pass, panel;
  std::string tz = "PST8PDT,M3.2.0,M11.1.0";
  std::string admin_pass;  // digest-auth password for the LAN settings, OTA and screenshot pages
};

// Returns an error message, or nullopt when the config is usable.
std::optional<std::string> validate(const PanelConfig& c);

std::string send_topic(const PanelConfig& c);  // cmnd/<panel>/CustomSend
std::string recv_topic(const PanelConfig& c);  // tele/<panel>/RESULT
std::string lwt_topic(const PanelConfig& c);   // tele/<panel>/LWT

// A blank password in the settings form keeps the stored one, except that the
// Wi-Fi password is dropped when the SSID changes and the MQTT password when the
// host changes.
PanelConfig merge_form(const PanelConfig& stored, const PanelConfig& form);
