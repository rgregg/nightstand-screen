#pragma once
#include <cstdint>
#include <optional>

// The VEML7700 on the sensor bus (Wire: SDA 18 / SCL 17), read about once a second.
// Call light_sensor_begin after Wire.begin, and only when the boot scan found the sensor.
void light_sensor_begin();
// Polls the sensor; never waits on it. True when a new reading came in.
bool light_sensor_loop(uint32_t now_ms);
// Latest lux, or empty when there is no sensor or it has stopped answering.
std::optional<float> light_sensor_lux();
