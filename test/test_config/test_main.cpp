#include <unity.h>

#include "core/lux_report.h"
#include "core/panel_config.h"
#include "core/web_guard.h"

void setUp() {}
void tearDown() {}

namespace {
PanelConfig good() {
  PanelConfig c;
  c.wifi_ssid = "net";
  c.mqtt_host = "broker";
  c.panel = "nightstand_ryan";
  c.admin_pass = "admin-secret";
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

static void test_admin_password_required() {
  PanelConfig c = good();
  c.admin_pass = "";
  TEST_ASSERT_TRUE(validate(c).has_value());
  c.admin_pass = "short";
  TEST_ASSERT_TRUE(validate(c).has_value());  // at least 8 characters
}

static void test_merge_keeps_blank_admin_password() {
  PanelConfig stored = good();
  PanelConfig form = good();
  form.admin_pass = "";
  TEST_ASSERT_EQUAL_STRING("admin-secret", merge_form(stored, form).admin_pass.c_str());
}

static void test_host_change_requires_mqtt_password() {
  PanelConfig stored = good();
  stored.mqtt_user = "panel";
  stored.mqtt_pass = "old-mqtt";
  PanelConfig form = stored;
  form.mqtt_host = "elsewhere";
  form.mqtt_pass = "";
  PanelConfig merged = merge_form(stored, form);
  TEST_ASSERT_EQUAL_STRING("", merged.mqtt_pass.c_str());
  TEST_ASSERT_TRUE(validate(merged).has_value());  // a user with no password is refused
  form.mqtt_pass = "new-mqtt";
  TEST_ASSERT_EQUAL_STRING("new-mqtt", merge_form(stored, form).mqtt_pass.c_str());
}

static void test_ssid_change_drops_wifi_password() {
  PanelConfig stored = good();
  stored.wifi_pass = "old-wifi";
  PanelConfig form = stored;
  form.wifi_ssid = "other-net";
  form.wifi_pass = "";
  TEST_ASSERT_EQUAL_STRING("", merge_form(stored, form).wifi_pass.c_str());
}

static void test_origin_check() {
  // No Origin/Referer (curl, some form posts): allowed; digest auth still applies.
  TEST_ASSERT_TRUE(origin_allowed("", "10.9.8.7", "10.9.8.7"));
  TEST_ASSERT_TRUE(origin_allowed("http://10.9.8.7", "10.9.8.7", "10.9.8.7"));
  TEST_ASSERT_TRUE(origin_allowed("http://10.9.8.7/config", "10.9.8.7", "10.9.8.7"));
  TEST_ASSERT_TRUE(origin_allowed("http://Nightstand.Local:80/x", "nightstand.local:80", "10.9.8.7"));
  TEST_ASSERT_FALSE(origin_allowed("http://evil.example", "10.9.8.7", "10.9.8.7"));
  TEST_ASSERT_FALSE(origin_allowed("http://10.9.8.7.evil.example/", "10.9.8.7", "10.9.8.7"));
  TEST_ASSERT_FALSE(origin_allowed("null", "10.9.8.7", "10.9.8.7"));
  TEST_ASSERT_FALSE(origin_allowed("http://10.9.8.7:8080", "10.9.8.7", "10.9.8.7"));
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
  RUN_TEST(test_admin_password_required);
  RUN_TEST(test_merge_keeps_blank_admin_password);
  RUN_TEST(test_host_change_requires_mqtt_password);
  RUN_TEST(test_ssid_change_drops_wifi_password);
  RUN_TEST(test_origin_check);
  return UNITY_END();
}
