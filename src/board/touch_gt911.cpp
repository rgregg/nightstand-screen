// GT911 polling, ported from esp32-wireless-thermostat's gt911_read/poll_touch.
#include "board/touch_gt911.h"

#include <Arduino.h>
#include <Wire.h>

#include "board/display.h"

namespace {

constexpr uint8_t kGt911Addr = 0x5D;
constexpr int kTouchI2cSda = 19;
constexpr int kTouchI2cScl = 20;

TwoWire& bus() { return Wire1; }
bool g_ready = false;
uint16_t g_x_max = kDisplayWidth;
uint16_t g_y_max = kDisplayHeight;

bool gt911_read(uint16_t reg, uint8_t* buf, size_t len) {
  bus().beginTransmission(kGt911Addr);
  bus().write(static_cast<uint8_t>((reg >> 8) & 0xFF));
  bus().write(static_cast<uint8_t>(reg & 0xFF));
  if (bus().endTransmission(false) != 0) return false;
  const size_t n = bus().requestFrom(static_cast<int>(kGt911Addr), static_cast<int>(len));
  if (n != len) return false;
  for (size_t i = 0; i < len; ++i) buf[i] = bus().read();
  return true;
}

bool gt911_write(uint16_t reg, uint8_t val) {
  bus().beginTransmission(kGt911Addr);
  bus().write(static_cast<uint8_t>((reg >> 8) & 0xFF));
  bus().write(static_cast<uint8_t>(reg & 0xFF));
  bus().write(val);
  return bus().endTransmission() == 0;
}

}  // namespace

void touch_init() {
  bus().begin(kTouchI2cSda, kTouchI2cScl, 400000U);
  uint8_t res[4] = {0};
  if (gt911_read(0x8048, res, 4)) {
    const uint16_t x_max = static_cast<uint16_t>(res[1] << 8 | res[0]);
    const uint16_t y_max = static_cast<uint16_t>(res[3] << 8 | res[2]);
    if (x_max > 0) g_x_max = x_max;
    if (y_max > 0) g_y_max = y_max;
    Serial.printf("[touch] GT911 resolution: %ux%u\n", g_x_max, g_y_max);
  } else {
    Serial.println("[touch] GT911 not responding");
  }
  g_ready = true;
}

bool touch_read(int16_t* x, int16_t* y) {
  if (!g_ready) return false;
  uint8_t status = 0;
  if (!gt911_read(0x814E, &status, 1)) return false;
  const uint8_t points = status & 0x0F;
  if ((status & 0x80) == 0 || points == 0) {
    gt911_write(0x814E, 0);
    return false;
  }
  uint8_t data[8] = {0};
  if (!gt911_read(0x8150, data, sizeof(data))) return false;
  const uint16_t raw_x = static_cast<uint16_t>(data[1] << 8 | data[0]);
  const uint16_t raw_y = static_cast<uint16_t>(data[3] << 8 | data[2]);
  *x = (g_x_max != kDisplayWidth)
           ? static_cast<int16_t>(static_cast<uint32_t>(raw_x) * kDisplayWidth / g_x_max)
           : static_cast<int16_t>(raw_x);
  *y = (g_y_max != kDisplayHeight)
           ? static_cast<int16_t>(static_cast<uint32_t>(raw_y) * kDisplayHeight / g_y_max)
           : static_cast<int16_t>(raw_y);
  gt911_write(0x814E, 0);
  return true;
}
