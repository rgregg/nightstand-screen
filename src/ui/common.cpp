// Title bars and buttons shared by the pages.
#include "core/protocol.h"
#include "ui/ui_internal.h"

namespace ui {

namespace {

void nav_cb(lv_event_t* e) {
  const char* entity = static_cast<const char*>(lv_event_get_user_data(e));
  send(ev_button(entity, "button"));
}

void popup_exit_cb(lv_event_t* e) {
  const std::string exit_entity = static_cast<const char*>(lv_event_get_user_data(e));
  if (exit_entity == "popupNotify") {
    send(ev_button(exit_entity, "bExit"));
  } else {
    // The Nextion sends "<popup>,bExit", but the add-on answers bExit by popping its
    // card history, so closing a popup would jump to the previously visited card.
    // renderCurrentPage keeps the card and ends the add-on's popup updates.
    send(ev_render_current_page());
  }
  // Show the card again at once; the add-on answers with the page to show.
  state().close_detail();
  request_rebuild();
}

void nav_button(lv_obj_t* scr, const NavButton& n, bool left) {
  if (n.entity.empty()) return;
  const int w = S(56), h = S(kTitleH);
  lv_obj_t* b = make_button(scr, left ? X(0) : X(kEuWidth) - w, 0, w, h, nav_cb, keep(n.entity));
  lv_obj_set_style_bg_opa(b, LV_OPA_TRANSP, 0);
  lv_obj_t* i = ui_icon(b, S(28), n.icon, rgb565_to_lv(n.color));
  lv_obj_center(i);
}

}  // namespace

lv_obj_t* make_button(lv_obj_t* parent, int x, int y, int w, int h, lv_event_cb_t cb, const void* user) {
  lv_obj_t* b = lv_obj_create(parent);
  lv_obj_remove_style_all(b);
  lv_obj_set_pos(b, x, y);
  lv_obj_set_size(b, w, h);
  lv_obj_remove_flag(b, LV_OBJ_FLAG_SCROLLABLE);
  lv_obj_add_flag(b, LV_OBJ_FLAG_CLICKABLE);
  lv_obj_set_style_radius(b, S(10), 0);
  lv_obj_set_style_bg_color(b, theme_surface(), 0);
  lv_obj_set_style_bg_opa(b, LV_OPA_COVER, 0);
  lv_obj_set_style_bg_color(b, lv_color_make(0x50, 0x55, 0x5A), LV_STATE_PRESSED);
  lv_obj_set_style_bg_opa(b, LV_OPA_COVER, LV_STATE_PRESSED);
  if (cb != nullptr) lv_obj_add_event_cb(b, cb, LV_EVENT_SHORT_CLICKED, const_cast<void*>(user));
  return b;
}

void build_title_bar(lv_obj_t* scr, const std::string& title, const NavButton& prev, const NavButton& next) {
  lv_obj_t* t = ui_label(scr, ui_font_medium(S(22)), theme_text(), title.c_str());
  lv_obj_set_width(t, S(320));
  lv_label_set_long_mode(t, LV_LABEL_LONG_MODE_DOTS);
  lv_obj_set_style_text_align(t, LV_TEXT_ALIGN_CENTER, 0);
  lv_obj_align(t, LV_ALIGN_TOP_MID, 0, S(8));
  nav_button(scr, prev, true);
  nav_button(scr, next, false);
}

void build_popup_bar(lv_obj_t* scr, const std::string& title, const char* exit_entity) {
  lv_obj_t* b = make_button(scr, X(0), 0, S(56), S(kTitleH), popup_exit_cb, exit_entity);
  lv_obj_set_style_bg_opa(b, LV_OPA_TRANSP, 0);
  lv_obj_t* i = ui_icon(b, S(30), mdi::kChevronLeft, theme_text());
  lv_obj_center(i);
  lv_obj_t* t = ui_label(scr, ui_font_medium(S(22)), theme_text(), title.c_str());
  lv_obj_set_width(t, S(320));
  lv_label_set_long_mode(t, LV_LABEL_LONG_MODE_DOTS);
  lv_obj_set_style_text_align(t, LV_TEXT_ALIGN_CENTER, 0);
  lv_obj_align(t, LV_ALIGN_TOP_MID, 0, S(8));
}

}  // namespace ui
