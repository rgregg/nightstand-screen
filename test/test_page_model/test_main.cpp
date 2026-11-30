#include <unity.h>

#include <fstream>
#include <string>
#include <vector>

#include "core/page_model.h"
#include "core/protocol.h"

void setUp() {}
void tearDown() {}

namespace {

// One payload per line. The capture tool escaped embedded newlines as a literal "\n".
std::vector<std::string> fixture(const char* name) {
  std::vector<std::string> out;
  std::ifstream f(std::string(NS_FIXTURE_DIR) + "/" + name);
  std::string line;
  while (std::getline(f, line)) {
    if (line.empty()) continue;
    std::string s;
    for (size_t i = 0; i < line.size(); ++i) {
      if (line[i] == '\\' && i + 1 < line.size() && line[i + 1] == 'n') {
        s.push_back('\n');
        ++i;
      } else {
        s.push_back(line[i]);
      }
    }
    out.push_back(s);
  }
  return out;
}

void feed(PanelState& st, const char* name) {
  auto lines = fixture(name);
  TEST_ASSERT_FALSE_MESSAGE(lines.empty(), name);
  for (const auto& l : lines) st.apply(parse_command(l));
}

size_t real_items(const CardList& l) {
  size_t n = 0;
  for (const auto& it : l.items) n += it.type != "delete";
  return n;
}

}  // namespace

static void test_glyph_maps_pua_and_strips_font_suffix() {
  Glyph g = parse_glyph("\xEE\x9A\xB4");  // U+E6B4 (lamp)
  TEST_ASSERT_EQUAL_HEX32(0xF06B5, g.mdi);
  Glyph f = parse_glyph("\xEE\x9A\xB4\xC2\xAC" "2");  // grid font suffix "¬2"
  TEST_ASSERT_EQUAL_HEX32(0xF06B5, f.mdi);
  Glyph t = parse_glyph("21.5");
  TEST_ASSERT_EQUAL_HEX32(0, t.mdi);
  TEST_ASSERT_EQUAL_STRING("21.5", t.text.c_str());
  TEST_ASSERT_EQUAL_HEX32(0, parse_glyph("").mdi);
}

static void test_grid_bedroom() {
  PanelState st;
  feed(st, "grid_bedroom.txt");
  TEST_ASSERT_EQUAL_STRING("cardGrid", st.page().c_str());
  TEST_ASSERT_TRUE(st.ready());
  const CardList& l = st.list();
  TEST_ASSERT_EQUAL_STRING("Bedroom", l.title.c_str());
  TEST_ASSERT_EQUAL(4, real_items(l));
  TEST_ASSERT_EQUAL_STRING("Ryan's Light", l.items[0].name.c_str());
  TEST_ASSERT_EQUAL_STRING("light", l.items[0].type.c_str());
  TEST_ASSERT_EQUAL_STRING("iid.sg8XG2AMR2", l.items[0].entity.c_str());
  TEST_ASSERT_EQUAL_HEX32(0xF06B5, l.items[0].icon);
  TEST_ASSERT_EQUAL(17299, l.items[0].color);
  TEST_ASSERT_EQUAL_STRING("switch", l.items[3].type.c_str());
  TEST_ASSERT_EQUAL_STRING("1", l.items[3].value.c_str());
  TEST_ASSERT_EQUAL_STRING("navigate.nPQokqJ1pm", l.prev.entity.c_str());
  TEST_ASSERT_EQUAL_STRING("navigate.MGKP0KUpnl", l.next.entity.c_str());
  TEST_ASSERT_NOT_EQUAL(0, l.prev.icon);
}

static void test_grid_bathroom() {
  PanelState st;
  feed(st, "grid_bathroom.txt");
  TEST_ASSERT_EQUAL(5, real_items(st.list()));
  TEST_ASSERT_EQUAL_STRING("Towel Warmer", st.list().items[4].name.c_str());
  TEST_ASSERT_NOT_EQUAL(0, st.list().items[4].icon);
}

static void test_entities_shades() {
  PanelState st;
  feed(st, "entities_shades.txt");
  TEST_ASSERT_EQUAL_STRING("cardEntities", st.page().c_str());
  TEST_ASSERT_EQUAL_STRING("Windows", st.list().title.c_str());
  int shutters = 0;
  for (const auto& it : st.list().items) {
    if (it.type != "shutter") continue;
    ++shutters;
    size_t bars = 0;
    for (char ch : it.value) bars += ch == '|';
    TEST_ASSERT_EQUAL(5, bars);  // 6 fields: 3 icons + 3 enable/disable
  }
  TEST_ASSERT_EQUAL(2, shutters);
  TEST_ASSERT_EQUAL(2, st.list().items.size());
  TEST_ASSERT_EQUAL_STRING("East", st.list().items[0].name.c_str());
  TEST_ASSERT_EQUAL_STRING("navigate.MGKP0KUpnl", st.list().prev.entity.c_str());
}

static void test_thermo_ac() {
  PanelState st;
  feed(st, "thermo_ac.txt");
  TEST_ASSERT_EQUAL_STRING("cardThermo", st.page().c_str());
  TEST_ASSERT_TRUE(st.ready());
  const Thermo& t = st.thermo();
  TEST_ASSERT_EQUAL_STRING("Bedroom AC", t.title.c_str());
  TEST_ASSERT_EQUAL_STRING("iid.Sd6XlTc6C5", t.entity.c_str());
  TEST_ASSERT_EQUAL_STRING("66 °F", t.current.c_str());
  TEST_ASSERT_TRUE(t.target >= t.min && t.target <= t.max);
  TEST_ASSERT_EQUAL(610, t.min);
  TEST_ASSERT_EQUAL(880, t.max);
  TEST_ASSERT_EQUAL(10, t.step);
  TEST_ASSERT_EQUAL(-1, t.target2);
  TEST_ASSERT_EQUAL_STRING("Off\n(Off)", t.state.c_str());
  TEST_ASSERT_EQUAL(6, t.modes.size());
  TEST_ASSERT_EQUAL_STRING("heat_cool", t.modes[0].mode.c_str());
  TEST_ASSERT_EQUAL_STRING("off", t.modes[5].mode.c_str());
  TEST_ASSERT_TRUE(t.modes[5].active);
  TEST_ASSERT_FALSE(t.modes[0].active);
  TEST_ASSERT_NOT_EQUAL(0, t.modes[0].icon);
  TEST_ASSERT_EQUAL_STRING("Currently", t.lbl_current.c_str());
  TEST_ASSERT_TRUE(t.has_detail);
  TEST_ASSERT_EQUAL_STRING("navigate.B78D3CsJQ0", t.prev.entity.c_str());
}

static void test_thermo_floor() {
  PanelState st;
  feed(st, "thermo_floor.txt");
  const Thermo& t = st.thermo();
  TEST_ASSERT_EQUAL_STRING("Heated Floors", t.title.c_str());
  TEST_ASSERT_EQUAL(2, t.modes.size());
  TEST_ASSERT_EQUAL_STRING("off", t.modes[0].mode.c_str());
  TEST_ASSERT_EQUAL_STRING("heat", t.modes[1].mode.c_str());
  TEST_ASSERT_EQUAL(5, t.step);
  TEST_ASSERT_FALSE(t.has_detail);
}

static void test_popup_light() {
  PanelState st;
  feed(st, "grid_bedroom.txt");
  st.open_detail("popupLight", "iid.sg8XG2AMR2");
  TEST_ASSERT_EQUAL_STRING("popupLight", st.page().c_str());
  TEST_ASSERT_FALSE(st.ready());
  feed(st, "popup_light_ryan.txt");
  TEST_ASSERT_TRUE(st.ready());
  const PopupLight& p = st.light();
  TEST_ASSERT_EQUAL_STRING("iid.sg8XG2AMR2", p.entity.c_str());
  TEST_ASSERT_FALSE(p.on);
  TEST_ASSERT_TRUE(p.brightness >= -1 && p.brightness <= 100);
  TEST_ASSERT_EQUAL(0, p.brightness);
  TEST_ASSERT_EQUAL(-1, p.color_temp);
  TEST_ASSERT_FALSE(p.color_enabled);
  TEST_ASSERT_EQUAL_STRING("Brightness", p.lbl_brightness.c_str());
  st.close_detail();
  TEST_ASSERT_EQUAL_STRING("cardGrid", st.page().c_str());
  TEST_ASSERT_TRUE(st.ready());
}

static void test_detail_for_other_entity_ignored() {
  PanelState st;
  feed(st, "grid_bedroom.txt");
  st.open_detail("popupLight", "iid.other");
  feed(st, "popup_light_ryan.txt");
  TEST_ASSERT_FALSE(st.ready());
}

static void test_popup_shutter() {
  PanelState st;
  feed(st, "entities_shades.txt");
  st.open_detail("popupShutter", "iid.h7CYyS3b5w");
  feed(st, "popup_shutter_east.txt");
  TEST_ASSERT_TRUE(st.ready());
  const PopupShutter& s = st.shutter();
  TEST_ASSERT_TRUE(s.position >= 0 && s.position <= 100);
  TEST_ASSERT_EQUAL(100, s.position);
  TEST_ASSERT_EQUAL_STRING("Position", s.pos_label.c_str());
  TEST_ASSERT_EQUAL_STRING("Position: 100", s.pos_text.c_str());
  TEST_ASSERT_FALSE(s.up_en);
  TEST_ASSERT_TRUE(s.stop_en);
  TEST_ASSERT_TRUE(s.down_en);
  TEST_ASSERT_NOT_EQUAL(0, s.icon_down);
  TEST_ASSERT_FALSE(s.tilt);
}

static void test_screensaver_time_date() {
  PanelState st;
  feed(st, "startup.txt");
  feed(st, "screensaver.txt");
  TEST_ASSERT_EQUAL_STRING("screensaver", st.page().c_str());
  TEST_ASSERT_TRUE(st.ready());
  const Screensaver& s = st.screensaver();
  TEST_ASSERT_EQUAL_STRING("15:07", s.time.c_str());
  TEST_ASSERT_EQUAL_STRING("Monday, Nov 30", s.date.c_str());
  TEST_ASSERT_EQUAL(5, s.weather.size());
  TEST_ASSERT_EQUAL_STRING("PirateWeather", s.weather[0].name.c_str());
  TEST_ASSERT_EQUAL_STRING("51°C", s.weather[0].value.c_str());  // shown as the add-on sends it
  TEST_ASSERT_EQUAL_STRING("Fri", s.weather[4].name.c_str());
  TEST_ASSERT_NOT_EQUAL(0, s.weather[1].icon);
  TEST_ASSERT_EQUAL(60, st.timeout_s());
}

static void test_clock_revision_only_for_time() {
  PanelState st;
  feed(st, "screensaver.txt");
  const uint32_t rev = st.revision(), crev = st.clock_revision();
  st.apply(parse_command("time~15:08~"));
  TEST_ASSERT_EQUAL(rev, st.revision());
  TEST_ASSERT_NOT_EQUAL(crev, st.clock_revision());
  TEST_ASSERT_EQUAL_STRING("15:08", st.screensaver().time.c_str());
}

static void test_dimmode() {
  PanelState st;
  st.apply(parse_command("dimmode~10~100~6371"));
  TEST_ASSERT_EQUAL(10, st.dimmode().dim_pct);
  TEST_ASSERT_EQUAL(100, st.dimmode().active_pct);
  TEST_ASSERT_EQUAL(6371, st.dimmode().bg);
  st.apply(parse_command("dimmode~x"));  // malformed: keep the previous values
  TEST_ASSERT_EQUAL(10, st.dimmode().dim_pct);
  st.apply(parse_command("dimmode~150~-3~0"));
  TEST_ASSERT_EQUAL(100, st.dimmode().dim_pct);
  TEST_ASSERT_EQUAL(0, st.dimmode().active_pct);
}

static void test_truncated_entityupd_keeps_previous() {
  PanelState st;
  feed(st, "grid_bedroom.txt");
  const uint32_t rev = st.revision();
  st.apply(parse_command("entityUpd~X~"));
  TEST_ASSERT_EQUAL_STRING("Bedroom", st.list().title.c_str());
  TEST_ASSERT_EQUAL(4, real_items(st.list()));
  TEST_ASSERT_EQUAL(rev, st.revision());
  // A partial trailing item is dropped, the whole ones are kept.
  st.apply(parse_command(
      "entityUpd~T~delete~~~~~~delete~~~~~~light~iid.a~~17299~A~0~light~iid.b~~17299"));
  TEST_ASSERT_EQUAL_STRING("T", st.list().title.c_str());
  TEST_ASSERT_EQUAL(1, real_items(st.list()));
}

static void test_thermo_truncated_keeps_previous() {
  PanelState st;
  feed(st, "thermo_ac.txt");
  st.apply(parse_command("entityUpd~Bedroom AC~button~navigate.x~~65535~W~Press"));
  TEST_ASSERT_EQUAL_STRING("iid.Sd6XlTc6C5", st.thermo().entity.c_str());
  TEST_ASSERT_EQUAL(6, st.thermo().modes.size());
}

static void test_unknown_item_type_kept_as_opaque() {
  PanelState st;
  st.apply(parse_command("pageType~cardEntities"));
  st.apply(parse_command(
      "entityUpd~M~delete~~~~~~delete~~~~~~media_pl~iid.m~~17299~Speaker~playing~text~iid.t~~17299~Temp~20"));
  TEST_ASSERT_TRUE(st.ready());
  TEST_ASSERT_EQUAL(2, st.list().items.size());
  TEST_ASSERT_EQUAL_STRING("media_pl", st.list().items[0].type.c_str());
  TEST_ASSERT_EQUAL_STRING("text", st.list().items[1].type.c_str());
}

static void test_unknown_page_and_command_ignored() {
  PanelState st;
  feed(st, "grid_bedroom.txt");
  st.apply(parse_command("bogus~1~2"));
  TEST_ASSERT_EQUAL_STRING("cardGrid", st.page().c_str());
  st.apply(parse_command("pageType~"));
  TEST_ASSERT_EQUAL_STRING("cardGrid", st.page().c_str());
  // An unsupported card still gets its title and arrows parsed.
  st.apply(parse_command("pageType~cardMedia"));
  st.apply(parse_command("entityUpd~Music~delete~~~~~~button~navigate.n~~65535~Next~Press~media_player.x~t"));
  TEST_ASSERT_EQUAL_STRING("cardMedia", st.page().c_str());
  TEST_ASSERT_TRUE(st.ready());
  TEST_ASSERT_EQUAL_STRING("Music", st.list().title.c_str());
  TEST_ASSERT_EQUAL_STRING("navigate.n", st.list().next.entity.c_str());
}

static void test_page_switch_waits_for_content() {
  PanelState st;
  feed(st, "grid_bedroom.txt");
  st.apply(parse_command("pageType~cardEntities"));
  TEST_ASSERT_FALSE(st.ready());
  feed(st, "entities_shades.txt");
  TEST_ASSERT_TRUE(st.ready());
}

static void test_page_startup() {
  PanelState st;
  feed(st, "grid_bedroom.txt");
  st.apply(parse_command("pageType~pageStartup"));
  TEST_ASSERT_EQUAL_STRING("pageStartup", st.page().c_str());
  TEST_ASSERT_TRUE(st.ready());
}

static void test_notify() {
  PanelState st;
  feed(st, "grid_bedroom.txt");
  st.apply(parse_command("pageType~popupNotify"));
  TEST_ASSERT_TRUE(st.is_popup());
  TEST_ASSERT_FALSE(st.ready());
  st.apply(parse_command("entityUpdateDetail~n1~Door~65535~No~65535~Yes~63488~Front door open~65535~30"));
  TEST_ASSERT_TRUE(st.ready());
  const Notify& n = st.notify();
  TEST_ASSERT_EQUAL_STRING("n1", n.id.c_str());
  TEST_ASSERT_EQUAL_STRING("Door", n.heading.c_str());
  TEST_ASSERT_EQUAL_STRING("No", n.b1.c_str());
  TEST_ASSERT_EQUAL_STRING("Yes", n.b2.c_str());
  TEST_ASSERT_EQUAL_STRING("Front door open", n.text.c_str());
  TEST_ASSERT_EQUAL(30, n.timeout_s);
  TEST_ASSERT_EQUAL_STRING("cardGrid", st.card_page().c_str());
}

static void test_entityupd_under_popup_updates_card() {
  PanelState st;
  feed(st, "grid_bedroom.txt");
  st.open_detail("popupLight", "iid.sg8XG2AMR2");
  st.apply(parse_command(
      "entityUpd~Bedroom~delete~~~~~~delete~~~~~~light~iid.sg8XG2AMR2~~65222~Ryan's Light~1"));
  TEST_ASSERT_EQUAL_STRING("popupLight", st.page().c_str());
  TEST_ASSERT_EQUAL_STRING("1", st.list().items[0].value.c_str());
}

int main(int, char**) {
  UNITY_BEGIN();
  RUN_TEST(test_glyph_maps_pua_and_strips_font_suffix);
  RUN_TEST(test_grid_bedroom);
  RUN_TEST(test_grid_bathroom);
  RUN_TEST(test_entities_shades);
  RUN_TEST(test_thermo_ac);
  RUN_TEST(test_thermo_floor);
  RUN_TEST(test_popup_light);
  RUN_TEST(test_detail_for_other_entity_ignored);
  RUN_TEST(test_popup_shutter);
  RUN_TEST(test_screensaver_time_date);
  RUN_TEST(test_clock_revision_only_for_time);
  RUN_TEST(test_dimmode);
  RUN_TEST(test_truncated_entityupd_keeps_previous);
  RUN_TEST(test_thermo_truncated_keeps_previous);
  RUN_TEST(test_unknown_item_type_kept_as_opaque);
  RUN_TEST(test_unknown_page_and_command_ignored);
  RUN_TEST(test_page_switch_waits_for_content);
  RUN_TEST(test_page_startup);
  RUN_TEST(test_notify);
  RUN_TEST(test_entityupd_under_popup_updates_card);
  return UNITY_END();
}
