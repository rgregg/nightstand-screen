#include <unity.h>

#include "core/lux_report.h"
#include "core/panel_config.h"

void setUp() {}
void tearDown() {}

namespace {
PanelConfig good() {
  PanelConfig c;
  c.wifi_ssid = "net";
  c.mqtt_host = "broker";
  c.panel = "nightstand_ryan";
  return c;
}
}  // namespace

static void test_panel_name_rules() {
  PanelConfig c = good();
  TEST_ASSERT_FALSE(validate(c).has_value());
  for (const char* bad : {"", "a/b", "a+b", "a#b", "a b", "123456789012345678901234567890123"}) {
    c.panel = bad;
    TEST_ASSERT_TRUE_MESSAGE(validate(c).has_value(), bad);
  }
  c.panel = "12345678901234567890123456789012";  // 32 chars is fine
  TEST_ASSERT_FALSE(validate(c).has_value());
}

static void test_topics() {
  PanelConfig c = good();
  TEST_ASSERT_EQUAL_STRING("cmnd/nightstand_ryan/CustomSend", send_topic(c).c_str());
  TEST_ASSERT_EQUAL_STRING("tele/nightstand_ryan/RESULT", recv_topic(c).c_str());
  TEST_ASSERT_EQUAL_STRING("tele/nightstand_ryan/LWT", lwt_topic(c).c_str());
}

static void test_requires_ssid_and_host() {
  PanelConfig c = good();
  c.wifi_ssid = "";
  TEST_ASSERT_TRUE(validate(c).has_value());
  c = good();
  c.mqtt_host = "";
  TEST_ASSERT_TRUE(validate(c).has_value());
  c = good();
  c.mqtt_port = 0;
  TEST_ASSERT_TRUE(validate(c).has_value());
}

static void test_merge_keeps_blank_passwords() {
  PanelConfig stored = good();
  stored.wifi_pass = "old-wifi";
  stored.mqtt_pass = "old-mqtt";
  PanelConfig form = good();
  form.wifi_pass = "";
  form.mqtt_pass = "new-mqtt";
  PanelConfig merged = merge_form(stored, form);
  TEST_ASSERT_EQUAL_STRING("old-wifi", merged.wifi_pass.c_str());
  TEST_ASSERT_EQUAL_STRING("new-mqtt", merged.mqtt_pass.c_str());
}

static void test_lux_report_cadence() {
  LuxReport r;
  TEST_ASSERT_TRUE(r.should_publish(5.0f, 0));       // first value always goes out
  TEST_ASSERT_FALSE(r.should_publish(5.2f, 1000));   // < 10% change, < 30 s
  TEST_ASSERT_TRUE(r.should_publish(5.6f, 2000));    // > 10% change
  TEST_ASSERT_FALSE(r.should_publish(5.6f, 20000));
  TEST_ASSERT_TRUE(r.should_publish(5.6f, 32000));   // 30 s since the last publish
  TEST_ASSERT_FALSE(r.should_publish(0.0f + 5.6f, 33000));
  LuxReport z;
  TEST_ASSERT_TRUE(z.should_publish(0.0f, 0));
  TEST_ASSERT_FALSE(z.should_publish(0.0f, 1000));   // zero to zero is no change
  TEST_ASSERT_TRUE(z.should_publish(0.2f, 2000));    // leaving zero is a change
}

int main(int, char**) {
  UNITY_BEGIN();
  RUN_TEST(test_panel_name_rules);
  RUN_TEST(test_topics);
  RUN_TEST(test_requires_ssid_and_host);
  RUN_TEST(test_merge_keeps_blank_passwords);
  RUN_TEST(test_lux_report_cadence);
  return UNITY_END();
}
