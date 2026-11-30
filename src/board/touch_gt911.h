#pragma once
#include <stdint.h>

// GT911 capacitive touch on SDA 19 / SCL 20 (address 0x5D).
void touch_init();
// Returns true while a finger is down; x/y are display coordinates.
bool touch_read(int16_t* x, int16_t* y);
