// Ported from esp32-wireless-thermostat's init_backlight/apply_backlight.
#include "board/backlight.h"

#include <Arduino.h>

namespace {
constexpr int kBacklightPin = 2;
// The backlight driver needs ~30 us per enable pulse to start, so ultrasonic
// PWM can't dim. 250 Hz sits where the ear is far less sensitive to whine.
constexpr int kBacklightFreq = 250;
constexpr int kBacklightResolution = 8;
uint8_t g_duty = 0;
}  // namespace

void backlight_init() {
  ledcAttach(kBacklightPin, kBacklightFreq, kBacklightResolution);
  backlight_set_duty(0);
}

void backlight_set_duty(uint8_t duty) {
  g_duty = duty;
  ledcWrite(kBacklightPin, duty);
}

uint8_t backlight_duty() { return g_duty; }
