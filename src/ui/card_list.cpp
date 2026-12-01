// cardGrid (3x2 tiles) and cardEntities (4 rows).
#include <string>
#include <vector>

#include "core/protocol.h"
#include "ui/ui_internal.h"

namespace ui {

namespace {

constexpr int kBodyY = kTitleH + 4;
constexpr int kBodyH = kEuHeight - kBodyY - 4;

bool drawable(const std::string& type) {
  static const char* kTypes[] = {"light", "switch", "fan", "shutter", "button", "text", "number", "input_sel", "timer"};
  for (const char* t : kTypes) {
    if (type == t) return true;
  }
  return false;  // "delete", unknown types (media_pl, ...): a blank slot
}

const char* popup_for(const std::string& type) {
  if (type == "light") return "popupLight";
  if (type == "shutter") return "popupShutter";
  return nullptr;
}

struct Ref {
  const char* entity;
  const char* type;
};

const Ref* ref(const Item& it) {
  auto* r = static_cast<Ref*>(lv_malloc(sizeof(Ref)));
  r->entity = keep(it.entity);
  r->type = keep(it.type);
  return r;
}

void free_ref_cb(lv_event_t* e) { lv_free(lv_event_get_user_data(e)); }

void attach(lv_obj_t* obj, const Ref* r, lv_event_cb_t cb, lv_event_code_t code) {
  lv_obj_add_event_cb(obj, cb, code, const_cast<Ref*>(r));
}

void open_detail(const Ref* r) {
  const char* page = popup_for(r->type);
  if (page == nullptr) return;
  state().open_detail(page, r->entity);
  send(ev_open_detail(page, r->entity));
}

void press_cb(lv_event_t* e) {
  const Ref* r = static_cast<const Ref*>(lv_event_get_user_data(e));
  send(ev_button(r->entity, "button"));
}

void long_press_cb(lv_event_t* e) {
  const Ref* r = static_cast<const Ref*>(lv_event_get_user_data(e));
  if (popup_for(r->type) == nullptr) return;
  lv_indev_t* indev = lv_indev_active();
  if (indev != nullptr) lv_indev_wait_release(indev);
  open_detail(r);
}

void detail_cb(lv_event_t* e) { open_detail(static_cast<const Ref*>(lv_event_get_user_data(e))); }

void toggle_cb(lv_event_t* e) {
  const Ref* r = static_cast<const Ref*>(lv_event_get_user_data(e));
  lv_obj_t* sw = lv_event_get_target_obj(e);
  send(ev_button(r->entity, "OnOff", lv_obj_has_state(sw, LV_STATE_CHECKED) ? "1" : "0"));
}

void action_cb(lv_event_t* e) {
  // user data is "<entity>\n<action>"
  const std::string s = static_cast<const char*>(lv_event_get_user_data(e));
  const size_t nl = s.find('\n');
  send(ev_button(s.substr(0, nl), s.substr(nl + 1)));
}

lv_color_t icon_color(const Item& it) { return rgb565_to_lv(it.color); }

// ---- grid ----

void build_tile(lv_obj_t* scr, const Item& it, int col, int row) {
  const int cw = kEuWidth / 3, rh = kBodyH / 2, pad = 5;
  lv_obj_t* b = make_button(scr, X(col * cw + pad), S(kBodyY + row * rh + pad), S(cw - 2 * pad), S(rh - 2 * pad),
                            nullptr, nullptr);
  const Ref* r = ref(it);
  attach(b, r, press_cb, LV_EVENT_SHORT_CLICKED);
  attach(b, r, long_press_cb, LV_EVENT_LONG_PRESSED);
  attach(b, r, free_ref_cb, LV_EVENT_DELETE);
  lv_obj_set_flex_flow(b, LV_FLEX_FLOW_COLUMN);
  lv_obj_set_flex_align(b, LV_FLEX_ALIGN_CENTER, LV_FLEX_ALIGN_CENTER, LV_FLEX_ALIGN_CENTER);
  lv_obj_set_style_pad_row(b, S(2), 0);
  if (it.icon != 0) {
    ui_icon(b, S(52), it.icon, icon_color(it));
  } else {
    ui_label(b, ui_font_medium(S(30)), icon_color(it), it.icon_text.c_str());
  }
  lv_obj_t* n = ui_label(b, ui_font(S(18)), theme_text(), it.name.c_str());
  lv_obj_set_width(n, S(cw - 2 * pad - 8));
  lv_label_set_long_mode(n, LV_LABEL_LONG_MODE_DOTS);
  lv_obj_set_style_text_align(n, LV_TEXT_ALIGN_CENTER, 0);
}

void build_grid(lv_obj_t* scr, const CardList& l) {
  size_t slot = 0;
  for (const auto& it : l.items) {
    if (slot >= 6) break;
    if (drawable(it.type)) {
      build_tile(scr, it, static_cast<int>(slot % 3), static_cast<int>(slot / 3));
    }
    ++slot;
  }
}

// ---- entities ----

lv_obj_t* small_button(lv_obj_t* parent, int x, int y, int w, int h, const std::string& entity,
                       const char* action) {
  return make_button(parent, x, y, w, h, action_cb, keep(entity + "\n" + action));
}

void build_shutter_controls(lv_obj_t* row, const Item& it, int row_h) {
  // value: up|stop|down icons, then enable/disable for each
  std::vector<std::string> f;
  size_t start = 0;
  while (true) {
    const size_t bar = it.value.find('|', start);
    f.push_back(it.value.substr(start, bar == std::string::npos ? std::string::npos : bar - start));
    if (bar == std::string::npos) break;
    start = bar + 1;
  }
  if (f.size() < 6) return;
  static const char* kActions[3] = {"up", "stop", "down"};
  const int bw = S(50), gap = S(6);
  int x = S(kEuWidth - 20) - 3 * bw - 2 * gap;
  for (int k = 0; k < 3; ++k, x += bw + gap) {
    const uint32_t icon = parse_glyph(f[k]).mdi;
    if (icon == 0) continue;
    const bool enabled = f[3 + k] == "enable";
    lv_obj_t* b = small_button(row, x, (row_h - S(44)) / 2, bw, S(44), it.entity, kActions[k]);
    lv_obj_t* i = ui_icon(b, S(28), icon, enabled ? theme_text() : lv_color_make(0x60, 0x60, 0x60));
    lv_obj_center(i);
    if (!enabled) lv_obj_remove_flag(b, LV_OBJ_FLAG_CLICKABLE);
  }
}

void build_row(lv_obj_t* scr, const Item& it, int index) {
  const int rh = kBodyH / 4;
  const int row_h = S(rh);
  lv_obj_t* row = ui_box(scr, X(10), S(kBodyY + index * rh), S(kEuWidth - 20), row_h);
  const Ref* r = ref(it);
  attach(row, r, free_ref_cb, LV_EVENT_DELETE);

  // Icon and name; for lights and shades they open the detail popup.
  lv_obj_t* label_area = ui_box(row, 0, 0, S(270), row_h);
  if (popup_for(it.type) != nullptr) {
    lv_obj_add_flag(label_area, LV_OBJ_FLAG_CLICKABLE);
    attach(label_area, r, detail_cb, LV_EVENT_SHORT_CLICKED);
  }
  lv_obj_t* icon = ui_icon(label_area, S(32), it.icon, icon_color(it));
  lv_obj_align(icon, LV_ALIGN_LEFT_MID, 0, 0);
  if (it.icon == 0 && !it.icon_text.empty()) lv_label_set_text(icon, "");
  lv_obj_t* name = ui_label(label_area, ui_font(S(20)), theme_text(), it.name.c_str());
  lv_obj_set_width(name, S(220));
  lv_label_set_long_mode(name, LV_LABEL_LONG_MODE_DOTS);
  lv_obj_align(name, LV_ALIGN_LEFT_MID, S(46), 0);

  const int right = S(kEuWidth - 20);
  if (it.type == "light" || it.type == "switch" || it.type == "fan") {
    lv_obj_t* sw = lv_switch_create(row);
    lv_obj_set_size(sw, S(62), S(32));
    lv_obj_align(sw, LV_ALIGN_RIGHT_MID, -S(4), 0);
    lv_obj_set_style_bg_color(sw, theme_surface(), LV_PART_MAIN);
    lv_obj_set_style_bg_color(sw, theme_accent(), LV_PART_INDICATOR | LV_STATE_CHECKED);
    if (it.value == "1") lv_obj_add_state(sw, LV_STATE_CHECKED);
    attach(sw, r, toggle_cb, LV_EVENT_VALUE_CHANGED);
  } else if (it.type == "shutter") {
    build_shutter_controls(row, it, row_h);
  } else if (it.type == "button" || it.type == "input_sel") {
    lv_obj_t* b = small_button(row, right - S(110), (row_h - S(40)) / 2, S(110), S(40), it.entity, "button");
    lv_obj_t* t = ui_label(b, ui_font_medium(S(17)), theme_accent(), it.value.c_str());
    lv_obj_center(t);
  } else if (it.type == "text" || it.type == "number" || it.type == "timer") {
    std::string v = it.value;
    if (it.type == "number") v = v.substr(0, v.find('|'));
    lv_obj_t* t = ui_label(row, ui_font(S(20)), theme_text(), v.c_str());
    lv_obj_align(t, LV_ALIGN_RIGHT_MID, -S(4), 0);
  }
}

void build_entities(lv_obj_t* scr, const CardList& l) {
  int index = 0;
  for (const auto& it : l.items) {
    if (index >= 4) break;
    if (drawable(it.type)) build_row(scr, it, index);
    ++index;
  }
}

}  // namespace

void build_card_list(lv_obj_t* scr) {
  const CardList& l = state().list();
  build_title_bar(scr, l.title, l.prev, l.next);
  if (state().page() == "cardEntities") {
    build_entities(scr, l);
  } else {
    build_grid(scr, l);
  }
}

}  // namespace ui
