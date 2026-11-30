#include <Arduino.h>
#include <Wire.h>
#include <esp_mac.h>
#include <lvgl.h>

#include <ctime>

#include "board/backlight.h"
#include "board/config_store.h"
#include "board/display.h"
#include "board/net.h"
#include "board/ota.h"
#include "board/portal.h"
#include "board/touch_gt911.h"
#include "core/clock_source.h"
#include "core/protocol.h"

#ifndef NS_FIRMWARE_VERSION
#define NS_FIRMWARE_VERSION "dev"
#endif

namespace {

constexpr int kSensorI2cSda = 18;
constexpr int kSensorI2cScl = 17;
constexpr int kBootPin = 0;
constexpr uint32_t kWipeHoldMs = 3000;

PanelConfig g_cfg;
bool g_setup_mode = false;
Handshake g_handshake;
ClockSource g_clock;
uint32_t g_seen_session = 0;
std::string g_last_cmd = "-";

lv_obj_t* g_status = nullptr;

constexpr uint8_t kVeml7700Addr = 0x10;
bool g_lux_present = false;

// One pass over the sensor bus at boot, logged; notes whether a VEML7700 answers.
void i2c_scan() {
  const uint32_t start = millis();
  Serial.print("[i2c] sensor bus (SDA 18 / SCL 17):");
  int found = 0;
  for (uint8_t addr = 1; addr < 127; ++addr) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.printf(" 0x%02X", addr);
      ++found;
      if (addr == kVeml7700Addr) g_lux_present = true;
    }
  }
  Serial.printf("%s (%lu ms)\n", found ? "" : " none", static_cast<unsigned long>(millis() - start));
  Serial.printf("[lux] VEML7700 %s\n", g_lux_present ? "found" : "absent; backlight follows the add-on dimmode");
}

void touch_indev_cb(lv_indev_t*, lv_indev_data_t* data) {
  int16_t x, y;
  if (touch_read(&x, &y)) {
    data->state = LV_INDEV_STATE_PRESSED;
    data->point.x = x;
    data->point.y = y;
  } else {
    data->state = LV_INDEV_STATE_RELEASED;
  }
}

lv_obj_t* label(lv_obj_t* parent, const lv_font_t* font, uint32_t color) {
  lv_obj_t* l = lv_label_create(parent);
  lv_obj_set_style_text_font(l, font, 0);
  lv_obj_set_style_text_color(l, lv_color_hex(color), 0);
  return l;
}

void show_message(const char* text) {
  lv_obj_t* scr = lv_screen_active();
  lv_obj_clean(scr);
  lv_obj_set_style_bg_color(scr, lv_color_black(), 0);
  lv_obj_t* l = label(scr, &lv_font_montserrat_28, 0xFFFFFF);
  lv_label_set_text(l, text);
  lv_obj_center(l);
  lv_timer_handler();
}

void show_portal_screen() {
  lv_obj_t* scr = lv_screen_active();
  lv_obj_clean(scr);
  lv_obj_set_style_bg_color(scr, lv_color_black(), 0);
  const String ssid = portal_ap_ssid();
  const String pass = portal_ap_pass();
  lv_obj_t* t = label(scr, &lv_font_montserrat_36, 0xFFFFFF);
  lv_label_set_text_fmt(t, "Join Wi-Fi\n%s\npassword %s", ssid.c_str(), pass.c_str());
  lv_obj_set_style_text_align(t, LV_TEXT_ALIGN_CENTER, 0);
  lv_obj_align(t, LV_ALIGN_LEFT_MID, 60, -40);
  lv_obj_t* h = label(scr, &lv_font_montserrat_20, 0xAAAAAA);
  lv_label_set_text(h, "then open http://192.168.4.1/\nif the setup page does not appear");
  lv_obj_align_to(h, t, LV_ALIGN_OUT_BOTTOM_LEFT, 0, 30);

  const String payload = "WIFI:S:" + ssid + ";T:WPA;P:" + pass + ";;";
  lv_obj_t* qr = lv_qrcode_create(scr);
  lv_qrcode_set_size(qr, 300);
  lv_qrcode_set_dark_color(qr, lv_color_black());
  lv_qrcode_set_light_color(qr, lv_color_white());
  lv_qrcode_update(qr, payload.c_str(), payload.length());
  lv_obj_set_style_border_color(qr, lv_color_white(), 0);
  lv_obj_set_style_border_width(qr, 10, 0);
  lv_obj_align(qr, LV_ALIGN_RIGHT_MID, -60, 0);
}

void build_status_screen() {
  lv_obj_t* scr = lv_screen_active();
  lv_obj_clean(scr);
  lv_obj_set_style_bg_color(scr, lv_color_hex(0x101418), 0);
  g_status = label(scr, &lv_font_montserrat_28, 0xFFFFFF);
  lv_obj_center(g_status);
}

void refresh_status() {
  if (g_status == nullptr) return;
  std::tm tm{};
  const time_t now = time(nullptr);
  const bool synced = now > 1700000000;
  if (synced) localtime_r(&now, &tm);
  const std::string clock = g_clock.display(millis(), synced ? &tm : nullptr);
  lv_label_set_text_fmt(g_status, "%s\npanel %s\nwifi %s  mqtt %s\n%s\nlast: %.40s\n%s", clock.c_str(),
                        g_cfg.panel.c_str(), net_wifi_connected() ? "up" : "down",
                        net_mqtt_connected() ? "up" : "down", net_ip().c_str(), g_last_cmd.c_str(),
                        NS_FIRMWARE_VERSION);
}

void on_payload(std::string_view payload) {
  const Command c = parse_command(payload);
  g_last_cmd = std::string(payload.substr(0, 40));
  g_handshake.on_command(c, millis());
  if (c.kind == CmdKind::Time && !c.fields.empty()) g_clock.on_addon_time(c.fields[0], millis());
}

// BOOT held at power-on for 3 s wipes the settings.
void check_boot_wipe() {
  pinMode(kBootPin, INPUT_PULLUP);
  if (digitalRead(kBootPin) != LOW) return;
  show_message("Keep holding BOOT to reset settings...");
  backlight_set_duty(200);
  const uint32_t start = millis();
  while (millis() - start < kWipeHoldMs) {
    if (digitalRead(kBootPin) != LOW) return;
    delay(20);
  }
  config_wipe();
  show_message("Settings erased. Restarting...");
  delay(1000);
  ESP.restart();
}

}  // namespace

void setup() {
  Serial.begin(115200);
  delay(200);
  uint8_t mac[6];
  esp_read_mac(mac, ESP_MAC_WIFI_STA);
  Serial.printf("\n[boot] nightstand-screen %s mac %02X:%02X:%02X:%02X:%02X:%02X\n", NS_FIRMWARE_VERSION,
                mac[0], mac[1], mac[2], mac[3], mac[4], mac[5]);

  backlight_init();
  Wire.begin(kSensorI2cSda, kSensorI2cScl, 100000U);
  Wire.setTimeOut(10);  // an empty or floating bus must not stall boot
  i2c_scan();
  touch_init();
  if (display_init()) {
    lv_indev_t* indev = lv_indev_create();
    lv_indev_set_type(indev, LV_INDEV_TYPE_POINTER);
    lv_indev_set_read_cb(indev, touch_indev_cb);
  }
  check_boot_wipe();

  if (!config_load(g_cfg)) {
    g_setup_mode = true;
    portal_begin_setup();
    show_portal_screen();
  } else {
    Serial.printf("[boot] panel %s\n", g_cfg.panel.c_str());
    net_set_lux_sensor_present(g_lux_present);
    net_begin(g_cfg, on_payload);
    portal_begin_sta(g_cfg);
    ota_web_setup(portal_server());
    ota_rollback_begin();
    build_status_screen();
  }
  lv_timer_handler();
  delay(400);  // let the first frame land before lighting the panel
  backlight_set_duty(200);
}

void loop() {
  portal_loop();
  if (ota_in_progress()) return;
  if (!g_setup_mode) {
    net_loop();
    const uint32_t now = millis();
    if (net_mqtt_connected()) {
      const uint32_t session = net_session();
      if (session != g_seen_session) {
        // A new MQTT session: announce until the add-on draws a page, since after a broker
        // restart it may not have resubscribed yet.
        g_seen_session = session;
        g_handshake.restart();
      }
      if (g_handshake.should_send_startup(now)) {
        net_publish_event(ev_startup());
      }
    }
    ota_rollback_check(net_mqtt_connected());
    static uint32_t last_refresh = 0;
    if (now - last_refresh > 500) {
      last_refresh = now;
      refresh_status();
    }
  }
  lv_timer_handler();
  delay(5);
}
