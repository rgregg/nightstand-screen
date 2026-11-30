#include <unity.h>

#include "core/interaction.h"

void setUp() {}
void tearDown() {}

static void test_gate_delivers_on_lit_page() {
  TouchGate g;
  TouchAction a;
  TEST_ASSERT_TRUE(g.sample(true, 255, 20, false, &a));
  TEST_ASSERT_TRUE(a == TouchAction::Deliver);
  TEST_ASSERT_TRUE(g.sample(true, 255, 20, false, &a));
  TEST_ASSERT_TRUE(a == TouchAction::None);
  TEST_ASSERT_FALSE(g.sample(false, 255, 20, false, &a));
}

static void test_gate_dark_tap_only_wakes() {
  TouchGate g;
  TouchAction a;
  TEST_ASSERT_FALSE(g.sample(true, 0, 20, false, &a));
  TEST_ASSERT_TRUE(a == TouchAction::Wake);
  // The screen is bright now, but the same finger stays swallowed until it lifts.
  TEST_ASSERT_FALSE(g.sample(true, 255, 20, false, &a));
  TEST_ASSERT_TRUE(a == TouchAction::None);
  TEST_ASSERT_FALSE(g.sample(false, 255, 20, false, &a));
  TEST_ASSERT_TRUE(g.sample(true, 255, 20, false, &a));
  TEST_ASSERT_TRUE(a == TouchAction::Deliver);
}

static void test_gate_screensaver_tap_exits_and_is_swallowed() {
  TouchGate g;
  TouchAction a;
  TEST_ASSERT_FALSE(g.sample(true, 25, 20, true, &a));
  TEST_ASSERT_TRUE(a == TouchAction::ExitScreensaver);
  // The card appears under the finger: still swallowed.
  TEST_ASSERT_FALSE(g.sample(true, 255, 20, false, &a));
  TEST_ASSERT_FALSE(g.sample(false, 255, 20, false, &a));
}

static void test_gate_dark_screensaver_wakes_first() {
  TouchGate g;
  TouchAction a;
  g.sample(true, 0, 20, true, &a);
  TEST_ASSERT_TRUE(a == TouchAction::Wake);
  g.sample(false, 25, 20, true, &a);
  g.sample(true, 25, 20, true, &a);
  TEST_ASSERT_TRUE(a == TouchAction::ExitScreensaver);
}

static void test_sleep_timer() {
  SleepTimer t;
  t.set_timeout_s(60);
  t.on_page("cardGrid", 1000);
  TEST_ASSERT_FALSE(t.due(30000));
  t.on_touch(30000);
  TEST_ASSERT_FALSE(t.due(80000));
  TEST_ASSERT_TRUE(t.due(90000));
  TEST_ASSERT_FALSE(t.due(95000));  // once
  t.on_touch(96000);
  TEST_ASSERT_TRUE(t.due(156000));
}

static void test_sleep_timer_not_on_screensaver_or_disabled() {
  SleepTimer t;
  t.set_timeout_s(10);
  t.on_page("screensaver", 0);
  TEST_ASSERT_FALSE(t.due(60000));
  t.on_page("pageStartup", 0);
  TEST_ASSERT_FALSE(t.due(60000));
  t.set_timeout_s(0);
  t.on_page("cardGrid", 0);
  TEST_ASSERT_FALSE(t.due(600000));
}

static void test_sleep_timer_page_change_restarts() {
  SleepTimer t;
  t.set_timeout_s(10);
  t.on_page("cardGrid", 0);
  t.on_page("cardEntities", 9000);
  TEST_ASSERT_FALSE(t.due(12000));
  TEST_ASSERT_TRUE(t.due(19000));
}

static void test_setpoint_debounce() {
  SetpointDebounce d;
  int v = 0;
  d.press(700, 0);
  d.press(710, 1000);
  TEST_ASSERT_FALSE(d.due(2000, &v));
  TEST_ASSERT_TRUE(d.due(2500, &v));
  TEST_ASSERT_EQUAL(710, v);
  TEST_ASSERT_FALSE(d.due(5000, &v));
  TEST_ASSERT_FALSE(d.pending());
}

static void test_step_setpoint_clamps() {
  TEST_ASSERT_EQUAL(620, step_setpoint(610, 10, 610, 880, +1));
  TEST_ASSERT_EQUAL(610, step_setpoint(610, 10, 610, 880, -1));
  TEST_ASSERT_EQUAL(880, step_setpoint(875, 10, 610, 880, +1));
  TEST_ASSERT_EQUAL(455, step_setpoint(450, 5, 450, 950, +1));
}

int main(int, char**) {
  UNITY_BEGIN();
  RUN_TEST(test_gate_delivers_on_lit_page);
  RUN_TEST(test_gate_dark_tap_only_wakes);
  RUN_TEST(test_gate_screensaver_tap_exits_and_is_swallowed);
  RUN_TEST(test_gate_dark_screensaver_wakes_first);
  RUN_TEST(test_sleep_timer);
  RUN_TEST(test_sleep_timer_not_on_screensaver_or_disabled);
  RUN_TEST(test_sleep_timer_page_change_restarts);
  RUN_TEST(test_setpoint_debounce);
  RUN_TEST(test_step_setpoint_clamps);
  return UNITY_END();
}
