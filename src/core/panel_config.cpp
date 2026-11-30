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
  if (!c.mqtt_user.empty() && c.mqtt_pass.empty()) return "MQTT password is required with an MQTT user";
  if (c.admin_pass.size() < 8) return "Admin password must be at least 8 characters";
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
  // A stored password is only kept for the same network/broker it was entered
  // for; otherwise changing the host would send it somewhere new.
  if (out.wifi_pass.empty() && out.wifi_ssid == stored.wifi_ssid) out.wifi_pass = stored.wifi_pass;
  if (out.mqtt_pass.empty() && out.mqtt_host == stored.mqtt_host) out.mqtt_pass = stored.mqtt_pass;
  if (out.admin_pass.empty()) out.admin_pass = stored.admin_pass;
  return out;
}
