#pragma once
#include <string>
#include <string_view>

#include "core/panel_config.h"

// Wi-Fi + MQTT + SNTP on its own task, so the UI loop never waits on the network.
// net_loop() (main task) delivers received CustomSend payloads to on_payload.
void net_begin(const PanelConfig& cfg, void (*on_payload)(std::string_view));
void net_loop();
bool net_mqtt_connected();
bool net_wifi_connected();
// Increments every time a new MQTT session comes up.
uint32_t net_session();
void net_publish_event(const std::string& ev);  // wraps as {"CustomRecv":...}
void net_publish_lux(float lux);
std::string net_ip();
