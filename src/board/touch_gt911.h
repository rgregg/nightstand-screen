#pragma once
#include <stdint.h>

// GT911 capacitive touch on SDA 19 / SCL 20 (address 0x5D).
void touch_init();
// Returns true while a finger is down; x/y are display coordinates.
bool touch_read(int16_t* x, int16_t* y);
// For the bench: the GT911's reported resolution and switch bytes, and the last few press-down
// points as raw controller coordinates and the display coordinates they mapped to (plain text).
const char* touch_debug_text();
