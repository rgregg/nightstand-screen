#include <unity.h>

#include <ctime>
#include <optional>

#include "core/brightness.h"
#include "core/clock_source.h"
#include "core/outbox.h"
#include "core/wake_guard.h"

void setUp() {}
void tearDown() {}

namespace {
constexpr float kDt = 0.25f;
uint8_t settle(Brightness& b, std::optional<float> lux, uint8_t ceiling, bool ss = false, bool awake = false) {
  uint8_t d = 0;
  for (int i = 0; i < 200; ++i) d = b.update(lux, ceiling, ss, awake, kDt);
  return d;
}
uint8_t pct(uint8_t p) { return static_cast<uint8_t>((p * 255 + 50) / 100); }
}  // namespace

static void test_dark_is_zero() {
  Brightness b;
  TEST_ASSERT_EQUAL_UINT8(0, settle(b, 0.1f, 100, true));
  TEST_ASSERT_TRUE(b.is_dark());
}

static void test_awake_override_in_dark() {
  Brightness b;
  BrightnessCfg cfg;
  const uint8_t d = settle(b, 0.1f, 100, true, true);
  TEST_ASSERT_GREATER_OR_EQUAL_UINT8(pct(cfg.min_readable_pct), d);
}

static void test_hysteresis_holds_state() {
  Brightness b;
  for (float lux : {0.4f, 1.0f, 0.8f, 1.0f}) {
    b.update(lux, 100, false, false, kDt);
    TEST_ASSERT_TRUE(b.is_dark());
  }
  b.update(1.6f, 100, false, false, kDt);
  TEST_ASSERT_FALSE(b.is_dark());
  b.update(1.0f, 100, false, false, kDt);
  TEST_ASSERT_FALSE(b.is_dark());
}

static void test_ceiling_caps() {
  Brightness b;
  TEST_ASSERT_LESS_OR_EQUAL_UINT8(pct(40), settle(b, 10000.f, 40));
  TEST_ASSERT_GREATER_OR_EQUAL_UINT8(pct(40) - 2, settle(b, 10000.f, 40));
}

static void test_no_lux_uses_addon_value() {
  Brightness b;
  const uint8_t d = settle(b, std::nullopt, 70);
  TEST_ASSERT_UINT8_WITHIN(2, pct(70), d);
  TEST_ASSERT_FALSE(b.is_dark());
}

// The add-on can set a sleep brightness of 0; a woken screen must still be readable, or
// the next tap would be swallowed again and the screensaver could never be left.
static void test_awake_without_lux_is_readable_under_zero_ceiling() {
  Brightness b;
  TEST_ASSERT_EQUAL_UINT8(0, b.update(std::nullopt, 0, true, false, 0.05f));
  const uint8_t d = b.update(std::nullopt, 0, true, true, 0.05f);
  TEST_ASSERT_TRUE(d >= b.readable_duty());
}

static void test_smoothing_no_jump() {
  Brightness b;
  const uint8_t start = settle(b, std::nullopt, 100);
  TEST_ASSERT_UINT8_WITHIN(2, 255, start);
  const uint8_t next = b.update(std::nullopt, 20, false, false, 0.05f);
  TEST_ASSERT_TRUE(start - next < 26);  // < 10% of 255
}

static void test_curve_monotonic_between_readable_and_ceiling() {
  Brightness b;
  BrightnessCfg cfg;
  const uint8_t lo = settle(b, 2.0f, 100);
  const uint8_t mid = settle(b, 30.f, 100);
  const uint8_t hi = settle(b, 300.f, 100);
  TEST_ASSERT_GREATER_OR_EQUAL_UINT8(pct(cfg.min_readable_pct), lo);
  TEST_ASSERT_TRUE(lo < mid && mid < hi);
  TEST_ASSERT_UINT8_WITHIN(2, 255, hi);
}

static void test_wake_guard() {
  WakeGuard g;
  TEST_ASSERT_FALSE(g.on_touch_down(0, 20));
  TEST_ASSERT_FALSE(g.on_touch_down(10, 20));
  TEST_ASSERT_TRUE(g.on_touch_down(20, 20));
  TEST_ASSERT_TRUE(g.on_touch_down(255, 20));
}

static void test_clock_fallback() {
  ClockSource c;
  c.on_addon_time("22:15", 0);
  std::tm tm{};
  tm.tm_hour = 3;
  tm.tm_min = 7;
  TEST_ASSERT_EQUAL_STRING("22:15", c.display(60000, &tm).c_str());
  TEST_ASSERT_EQUAL_STRING("03:07", c.display(130000, &tm).c_str());
  TEST_ASSERT_EQUAL_STRING("22:15", c.display(130000, nullptr).c_str());
}

static void test_clock_without_addon_uses_local() {
  ClockSource c;
  std::tm tm{};
  tm.tm_hour = 23;
  tm.tm_min = 59;
  TEST_ASSERT_EQUAL_STRING("23:59", c.display(1000, &tm).c_str());
  TEST_ASSERT_EQUAL_STRING("", c.display(1000, nullptr).c_str());
}

static void test_outbox_drops_when_disconnected() {
  Outbox o;
  o.set_connected(false);
  TEST_ASSERT_FALSE(o.send("event,buttonPress2,iid.1,OnOff,1"));
  o.set_connected(true);
  TEST_ASSERT_TRUE(o.drain().empty());
  TEST_ASSERT_TRUE(o.send("e2"));
  auto d = o.drain();
  TEST_ASSERT_EQUAL(1, d.size());
  TEST_ASSERT_TRUE(o.drain().empty());
}

static void test_outbox_disconnect_drops_pending() {
  Outbox o;
  o.set_connected(true);
  o.send("e1");
  o.set_connected(false);
  o.set_connected(true);
  TEST_ASSERT_TRUE(o.drain().empty());
}

int main(int, char**) {
  UNITY_BEGIN();
  RUN_TEST(test_dark_is_zero);
  RUN_TEST(test_awake_override_in_dark);
  RUN_TEST(test_hysteresis_holds_state);
  RUN_TEST(test_ceiling_caps);
  RUN_TEST(test_no_lux_uses_addon_value);
  RUN_TEST(test_smoothing_no_jump);
  RUN_TEST(test_curve_monotonic_between_readable_and_ceiling);
  RUN_TEST(test_wake_guard);
  RUN_TEST(test_clock_fallback);
  RUN_TEST(test_clock_without_addon_uses_local);
  RUN_TEST(test_awake_without_lux_is_readable_under_zero_ceiling);
  RUN_TEST(test_outbox_drops_when_disconnected);
  RUN_TEST(test_outbox_disconnect_drops_pending);
  return UNITY_END();
}
