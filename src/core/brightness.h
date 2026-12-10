#pragma once
#include <cstdint>
#include <optional>

struct BrightnessCfg {
  float dark_on_lux = 0.5f;   // below this the room is dark
  float dark_off_lux = 1.5f;  // above this it is lit again (hysteresis band)
  uint8_t min_readable_pct = 8;
  float full_lux = 300.f;     // lux at which the curve reaches the ceiling
  float tau_s = 1.5f;         // smoothing time constant
  float first_lux_timeout_s = 5.f;  // give up waiting for a present sensor's first reading
};

// Lux -> backlight duty (0-255). The add-on's dimmode value for the current
// state is the ceiling; a dark room turns the backlight fully off.
//
// Power-on: the backlight starts at start_duty() (the readable floor), never at the ceiling, so a
// restart in a dark bedroom does not flash the room. After await_first_lux() it holds there until
// the sensor's first reading (then goes to that reading's level: off when dark, else eases up), or
// for first_lux_timeout_s, after which it eases up to the sensor-less level (the ceiling).
class Brightness {
 public:
  explicit Brightness(BrightnessCfg cfg = {});
  // A sensor is present but has not read yet: hold at the start level until it does.
  void await_first_lux() { awaiting_lux_ = true; waited_s_ = 0.f; }
  bool awaiting_lux() const { return awaiting_lux_; }
  uint8_t update(std::optional<float> lux, uint8_t addon_ceiling_pct, bool screensaver, bool awake_override,
                 float dt_s);
  bool is_dark() const { return dark_; }
  uint8_t readable_duty() const;
  // The duty to light the panel with at boot, before the first update().
  uint8_t start_duty() const { return readable_duty(); }
  const BrightnessCfg& cfg() const { return cfg_; }

 private:
  float target_pct(std::optional<float> lux, uint8_t ceiling_pct, bool awake) const;
  BrightnessCfg cfg_;
  bool dark_ = false;
  bool awaiting_lux_ = false;
  float waited_s_ = 0.f;
  float duty_;
};
