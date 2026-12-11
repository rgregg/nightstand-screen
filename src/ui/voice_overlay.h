#pragma once
// The voice overlay (nightstand-voice): drawn on LVGL's top layer above whatever add-on page is
// showing, from a VoiceState. The add-on doesn't know it exists. Inert until voice_ui_init().
#include <cstdint>
#include <string>

#include "core/voice_state.h"

using VoiceSend = void (*)(const std::string& msg);

void voice_ui_init(VoiceState* state, VoiceSend send);
// Call from the main loop while the panel isn't blanked. Cheap when nothing changed.
void voice_ui_render(uint32_t now_ms);
// Whether the turn overlay is up (the backlight keeps the panel at its readable floor meanwhile).
bool voice_ui_wants_screen(uint32_t now_ms);
