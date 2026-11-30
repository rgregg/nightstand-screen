#include "core/panel_config.h"

namespace {
bool valid_panel_char(char ch) {
  return (ch >= 'a' && ch <= 'z') || (ch >= 'A' && ch <= 'Z') || (ch >= '0' && ch <= '9') || ch == '_' ||
         ch == '-';
}
}  // namespace

std::optional<std::string> validate(const PanelConfig& c) {
  if (c.wifi_ssid.empty()) return "Wi-Fi network name is required";
  if (c.wifi_ssid.size() > 32) return "Wi-Fi network name is longer than 32 characters";
  if (c.wifi_pass.size() > 63) return "Wi-Fi password is longer than 63 characters";
  if (c.mqtt_host.empty()) return "MQTT host is required";
  if (c.mqtt_port == 0) return "MQTT port must be 1-65535";
  if (c.panel.empty()) return "Panel name is required";
  if (c.panel.size() > 32) return "Panel name is longer than 32 characters";
  for (char ch : c.panel) {
    if (!valid_panel_char(ch)) return "Panel name may only use letters, digits, '_' and '-'";
  }
  return std::nullopt;
}

std::string send_topic(const PanelConfig& c) { return "cmnd/" + c.panel + "/CustomSend"; }
std::string recv_topic(const PanelConfig& c) { return "tele/" + c.panel + "/RESULT"; }
std::string lwt_topic(const PanelConfig& c) { return "tele/" + c.panel + "/LWT"; }

PanelConfig merge_form(const PanelConfig& stored, const PanelConfig& form) {
  PanelConfig out = form;
  if (out.wifi_pass.empty()) out.wifi_pass = stored.wifi_pass;
  if (out.mqtt_pass.empty()) out.mqtt_pass = stored.mqtt_pass;
  return out;
}
