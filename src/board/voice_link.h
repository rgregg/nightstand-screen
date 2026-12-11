#pragma once
// WebSocket link to the voice server (nightstand-voice), on its own task like MQTT, so the UI loop
// never waits on the network. Optional: without a voice URL in the settings nothing starts.
#include <string>
#include <string_view>

#include "core/panel_config.h"

// Starts the link task if cfg.voice_url is set. Connects as ws://host:port/v1/screen?name=<panel>
// with the voice token as a Bearer token, and reconnects every 5 s while down.
void voice_begin(const PanelConfig& cfg);
bool voice_enabled();
bool voice_link_up();
// Main task: delivers received messages to on_message, and link up/down changes to on_link.
void voice_loop(void (*on_message)(std::string_view), void (*on_link)(bool up));
// Queues a message for the server; dropped while the link is down (a tap must not fire after an outage).
void voice_send(const std::string& msg);
