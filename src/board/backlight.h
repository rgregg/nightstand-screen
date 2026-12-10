#pragma once
#include <stdint.h>

// LEDC PWM on GPIO 2, 250 Hz, 8-bit. The driver needs a ~30 us on-pulse, so the
// lowest duty steps are black.
void backlight_init();
void backlight_set_duty(uint8_t duty);
uint8_t backlight_duty();
