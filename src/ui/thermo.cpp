// cardThermo: current temperature and state, the setpoint with -/+, and the HVAC modes.
#include <cstdio>

#include "core/interaction.h"
#include "core/protocol.h"
#include "ui/ui_internal.h"

namespace ui {

namespace {

SetpointDebounce g_debounce;
std::string g_entity;  // entity the pending setpoint belongs to
int g_target = 0;      // tenths; the high setpoint when dual
int g_target2 = -1;    // tenths; the low setpoint when dual, else -1
int g_selected = 0;    // dual: 0 = high, 1 = low
lv_obj_t* g_value[2] = {nullptr, nullptr};

std::string fmt_temp(int tenths, int step) {
  const Thermo& t = state().thermo();
  // Off, the add-on sends 0 for a climate entity with no setpoint: show it as unknown.
  if (t.max > t.min && (tenths < t.min || tenths > t.max)) return "--";
  char buf[16];
  if (tenths % 10 == 0 && step % 10 == 0) {
    std::snprintf(buf, sizeof(buf), "%d°", tenths / 10);
  } else {
    std::snprintf(buf, sizeof(buf), "%.1f°", tenths / 10.0);
  }
  return buf;
}

void show_values() {
  const Thermo& t = state().thermo();
  if (g_value[0] != nullptr) lv_label_set_text(g_value[0], fmt_temp(g_target, t.step).c_str());
  if (g_value[1] != nullptr) lv_label_set_text(g_value[1], fmt_temp(g_target2, t.step).c_str());
  for (int k = 0; k < 2; ++k) {
    if (g_value[k] == nullptr || g_target2 < 0) continue;
    lv_obj_set_style_text_color(g_value[k], k == g_selected ? theme_text() : theme_text_dim(), 0);
  }
}

void step_cb(lv_event_t* e) {
  const int dir = static_cast<int>(reinterpret_cast<intptr_t>(lv_event_get_user_data(e)));
  const Thermo& t = state().thermo();
  int& v = (g_target2 >= 0 && g_selected == 1) ? g_target2 : g_target;
  v = step_setpoint(v, t.step, t.min, t.max, dir);
  g_entity = t.entity;
  g_debounce.press(v, lv_tick_get());
  show_values();
}

void select_cb(lv_event_t* e) {
  g_selected = static_cast<int>(reinterpret_cast<intptr_t>(lv_event_get_user_data(e)));
  show_values();
}

void mode_cb(lv_event_t* e) {
  const char* mode = static_cast<const char*>(lv_event_get_user_data(e));
  send(ev_button(state().thermo().entity, "hvac_action", mode));
}

lv_obj_t* text_at(lv_obj_t* scr, const lv_font_t* f, lv_color_t c, const std::string& s, int x, int y) {
  lv_obj_t* l = ui_label(scr, f, c, s.c_str());
  lv_obj_set_pos(l, x, y);
  return l;
}

}  // namespace

void build_thermo(lv_obj_t* scr) {
  const Thermo& t = state().thermo();
  build_title_bar(scr, t.title, t.prev, t.next);

  if (!(g_debounce.pending() && g_entity == t.entity)) {
    g_debounce.cancel();
    g_target = t.target;
    g_target2 = t.target2;
  }
  g_value[0] = g_value[1] = nullptr;

  // Left column: current temperature and state.
  text_at(scr, ui_font(S(16)), theme_text_dim(), t.lbl_current, X(14), S(54));
  text_at(scr, ui_font(S(30)), theme_text(), t.current, X(14), S(74));
  text_at(scr, ui_font(S(16)), theme_text_dim(), t.lbl_state, X(14), S(128));
  lv_obj_t* st = text_at(scr, ui_font(S(18)), theme_text(), t.state, X(14), S(148));
  lv_obj_set_width(st, S(150));

  // Centre: the setpoint(s).
  if (g_target2 < 0) {
    g_value[0] = ui_label(scr, ui_font(S(64)), theme_text(), "");
    lv_obj_align(g_value[0], LV_ALIGN_TOP_MID, -S(20), S(80));
  } else {
    for (int k = 0; k < 2; ++k) {
      lv_obj_t* b = make_button(scr, X(170), S(54 + k * 84), S(150), S(76), select_cb,
                                reinterpret_cast<void*>(static_cast<intptr_t>(k)));
      lv_obj_set_style_bg_opa(b, LV_OPA_TRANSP, 0);
      g_value[k] = ui_label(b, ui_font(S(46)), theme_text(), "");
      lv_obj_center(g_value[k]);
    }
  }
  show_values();

  // Right: + above -.
  const uint32_t icons[2] = {mdi::kPlus, mdi::kMinus};
  for (int k = 0; k < 2; ++k) {
    lv_obj_t* b = make_button(scr, X(352), S(52 + k * 90), S(112), S(80), step_cb,
                              reinterpret_cast<void*>(static_cast<intptr_t>(k == 0 ? 1 : -1)));
    lv_obj_center(ui_icon(b, S(40), icons[k], theme_text()));
  }

  // Bottom: HVAC modes.
  const int n = static_cast<int>(t.modes.size());
  if (n == 0) return;
  const int slot = (kEuWidth - 20) / (n < 4 ? 4 : n);
  const int x0 = 10 + ((kEuWidth - 20) - slot * n) / 2;
  for (int k = 0; k < n; ++k) {
    const ThermoMode& m = t.modes[static_cast<size_t>(k)];
    lv_obj_t* b = make_button(scr, X(x0 + k * slot + 3), S(244), S(slot - 6), S(66), mode_cb, keep(m.mode));
    if (!m.active) lv_obj_set_style_bg_opa(b, LV_OPA_TRANSP, 0);
    lv_obj_center(ui_icon(b, S(36), m.icon, m.active ? rgb565_to_lv(m.color) : theme_text_dim()));
  }
}

void thermo_loop(uint32_t now_ms) {
  (void)now_ms;
  int v = 0;
  if (!g_debounce.due(lv_tick_get(), &v)) return;
  if (g_target2 >= 0) {
    send(ev_button(g_entity, "tempUpdHighLow", std::to_string(g_target) + "|" + std::to_string(g_target2)));
  } else {
    send(ev_button(g_entity, "tempUpd", std::to_string(v)));
  }
}

}  // namespace ui
