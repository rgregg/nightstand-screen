#pragma once
#include <cstdint>
#include <optional>

struct BrightnessCfg {
  float dark_on_lux = 0.5f;   // below this the room is dark
  float dark_off_lux = 1.5f;  // above this it is lit again (hysteresis band)
  uint8_t min_readable_pct = 8;
  float full_lux = 300.f;     // lux at which the curve reaches the ceiling
  float tau_s = 1.5f;         // smoothing time constant
};

// Lux -> backlight duty (0-255). The add-on's dimmode value for the current
// state is the ceiling; a dark room turns the backlight fully off.
class Brightness {
 public:
  explicit Brightness(BrightnessCfg cfg = {}) : cfg_(cfg) {}
  uint8_t update(std::optional<float> lux, uint8_t addon_ceiling_pct, bool screensaver, bool awake_override,
                 float dt_s);
  bool is_dark() const { return dark_; }
  uint8_t readable_duty() const;
  const BrightnessCfg& cfg() const { return cfg_; }

 private:
  float target_pct(std::optional<float> lux, uint8_t ceiling_pct, bool awake) const;
  BrightnessCfg cfg_;
  bool dark_ = false;
  bool primed_ = false;
  float duty_ = 0.f;
};
