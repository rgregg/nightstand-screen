#pragma once
// Shared between the page builders. Not part of the UI's public interface.
#include <lvgl.h>

#include <cstdint>
#include <string>

#include "core/page_model.h"
#include "ui/theme.h"
#include "ui/ui.h"

namespace ui {

PanelState& state();
void send(const std::string& ev);
// Keeps a string alive until the page is rebuilt; for event user data.
const char* keep(const std::string& s);
// Asks for a rebuild on the next ui_render (after a local change such as closing a popup).
void request_rebuild();

// Title bar with the card's prev/next arrows (EU height kTitleH).
constexpr int kTitleH = 40;
void build_title_bar(lv_obj_t* scr, const std::string& title, const NavButton& prev, const NavButton& next);
// Title bar for a popup: a back button that closes it, and the entity's name.
void build_popup_bar(lv_obj_t* scr, const std::string& title, const char* exit_entity);
// Name of the card item with this entity id (for popup titles), or "".
std::string item_name(const std::string& entity);

// A rounded, clickable button. `user` is passed to cb as event user data.
lv_obj_t* make_button(lv_obj_t* parent, int x, int y, int w, int h, lv_event_cb_t cb, const void* user);

// Page builders. `scr` is a fresh, empty screen.
void build_screensaver(lv_obj_t* scr);
void update_screensaver_clock();
void build_card_list(lv_obj_t* scr);
void build_thermo(lv_obj_t* scr);
void thermo_loop(uint32_t now_ms);
void build_popup_light(lv_obj_t* scr);
void build_popup_shutter(lv_obj_t* scr);
void build_notify(lv_obj_t* scr);
void notify_loop(uint32_t now_ms);

}  // namespace ui
