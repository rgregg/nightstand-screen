#pragma once
// LVGL pages drawn from PanelState. Taps become add-on events through `send`.
#include <cstdint>
#include <string>

#include "core/page_model.h"

using UiSend = void (*)(const std::string& ev);

void ui_init(PanelState* state, UiSend send);
// Call from the main loop. Rebuilds the page when the state changed. A change to the
// same page waits while a finger is down, so a drag is not cut off.
void ui_render(uint32_t now_ms);
void ui_set_offline(bool offline);
// Shown on the startup page while the add-on has not answered.
void ui_set_status_line(const std::string& text);
