// Board bring-up: display, touch, backlight and a scan of the sensor I2C bus.
#include <Arduino.h>
#include <Wire.h>
#include <esp_mac.h>
#include <lvgl.h>

#include "board/backlight.h"
#include "board/display.h"
#include "board/touch_gt911.h"

#ifndef NS_FIRMWARE_VERSION
#define NS_FIRMWARE_VERSION "dev"
#endif

namespace {

constexpr int kSensorI2cSda = 18;
constexpr int kSensorI2cScl = 17;
constexpr uint32_t kScanEveryMs = 30000;

lv_obj_t* g_touch_label = nullptr;
lv_obj_t* g_dot = nullptr;
int16_t g_last_x = -1, g_last_y = -1;

void i2c_scan() {
  Serial.print("[i2c] sensor bus (SDA 18 / SCL 17):");
  int found = 0;
  for (uint8_t addr = 1; addr < 127; ++addr) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.printf(" 0x%02X", addr);
      ++found;
    }
  }
  Serial.println(found ? "" : " none");
}

void touch_indev_cb(lv_indev_t*, lv_indev_data_t* data) {
  int16_t x, y;
  if (touch_read(&x, &y)) {
    data->state = LV_INDEV_STATE_PRESSED;
    data->point.x = x;
    data->point.y = y;
    if (x != g_last_x || y != g_last_y) {
      g_last_x = x;
      g_last_y = y;
      Serial.printf("[touch] %d,%d\n", x, y);
      lv_label_set_text_fmt(g_touch_label, "touch: %d, %d", x, y);
      lv_obj_set_pos(g_dot, x - 10, y - 10);
    }
  } else {
    data->state = LV_INDEV_STATE_RELEASED;
  }
}

void build_screen() {
  lv_obj_t* scr = lv_screen_active();
  lv_obj_set_style_bg_color(scr, lv_color_hex(0x101418), 0);
  lv_obj_t* title = lv_label_create(scr);
  lv_label_set_text(title, "nightstand-screen bring-up " NS_FIRMWARE_VERSION);
  lv_obj_set_style_text_color(title, lv_color_white(), 0);
  lv_obj_align(title, LV_ALIGN_TOP_MID, 0, 16);

  g_touch_label = lv_label_create(scr);
  lv_label_set_text(g_touch_label, "touch: -");
  lv_obj_set_style_text_font(g_touch_label, &lv_font_montserrat_36, 0);
  lv_obj_set_style_text_color(g_touch_label, lv_color_hex(0x7FD1FF), 0);
  lv_obj_center(g_touch_label);

  // Corner markers to aim at.
  const lv_align_t corners[4] = {LV_ALIGN_TOP_LEFT, LV_ALIGN_TOP_RIGHT, LV_ALIGN_BOTTOM_LEFT,
                                 LV_ALIGN_BOTTOM_RIGHT};
  for (lv_align_t a : corners) {
    lv_obj_t* m = lv_obj_create(scr);
    lv_obj_set_size(m, 24, 24);
    lv_obj_set_style_bg_color(m, lv_color_hex(0xFF8800), 0);
    lv_obj_set_style_border_width(m, 0, 0);
    lv_obj_align(m, a, 0, 0);
  }

  g_dot = lv_obj_create(scr);
  lv_obj_set_size(g_dot, 20, 20);
  lv_obj_set_style_radius(g_dot, LV_RADIUS_CIRCLE, 0);
  lv_obj_set_style_bg_color(g_dot, lv_color_hex(0x00FF66), 0);
  lv_obj_set_style_border_width(g_dot, 0, 0);
  lv_obj_set_pos(g_dot, -40, -40);
}

}  // namespace

void setup() {
  Serial.begin(115200);
  delay(200);
  uint8_t mac[6];
  esp_read_mac(mac, ESP_MAC_WIFI_STA);
  Serial.printf("\n[boot] nightstand-screen %s mac %02X:%02X:%02X:%02X:%02X:%02X\n",
                NS_FIRMWARE_VERSION, mac[0], mac[1], mac[2], mac[3], mac[4], mac[5]);

  backlight_init();
  Wire.begin(kSensorI2cSda, kSensorI2cScl, 100000U);
  i2c_scan();
  touch_init();

  if (display_init()) {
    lv_indev_t* indev = lv_indev_create();
    lv_indev_set_type(indev, LV_INDEV_TYPE_POINTER);
    lv_indev_set_read_cb(indev, touch_indev_cb);
    build_screen();
    lv_timer_handler();
  }
  delay(400);  // let the first frame land before lighting the panel
  backlight_set_duty(200);
}

void loop() {
  static uint32_t last_scan = millis();
  lv_timer_handler();
  if (millis() - last_scan > kScanEveryMs) {
    last_scan = millis();
    i2c_scan();
  }
  delay(5);
}
