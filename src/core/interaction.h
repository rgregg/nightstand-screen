#pragma once
// Touch and timer rules that sit between the touch panel, the UI and the add-on.
#include <cstdint>
#include <string>

#include "core/wake_guard.h"

enum class TouchAction {
  None,             // no new press
  Deliver,          // a press the UI should handle
  Wake,             // swallowed: the screen was dark or unreadable; brighten it
  ExitScreensaver,  // swallowed: a tap on the screensaver leaves it (bExit)
};

// Runs every touch sample through the wake rules. A swallowed press stays swallowed
// until the finger lifts, so the page that appears under it never sees the release.
class TouchGate {
 public:
  // Returns true when the UI should see the touch as pressed. `action` reports what a
  // new press (the press edge) did; it is None otherwise.
  bool sample(bool pressed, uint8_t duty, uint8_t readable_duty, bool screensaver, TouchAction* action);

 private:
  WakeGuard guard_;
  bool down_ = false;
  bool swallow_ = false;
};

// After `timeout` seconds without a touch on a page other than the screensaver, the panel
// tells the add-on (sleepReached) once; it sends the screensaver back.
class SleepTimer {
 public:
  void set_timeout_s(uint32_t s) { timeout_ms_ = s * 1000u; }
  void on_touch(uint32_t now_ms);
  void on_page(const std::string& page, uint32_t now_ms);
  bool due(uint32_t now_ms);

 private:
  static bool sleeps_on(const std::string& page);
  std::string page_;
  uint32_t timeout_ms_ = 20000;
  uint32_t last_ms_ = 0;
  bool armed_ = false;
};

// The thermostat's -/+ buttons change the setpoint locally; the value goes to the add-on
// once the buttons have been left alone for kDelayMs.
class SetpointDebounce {
 public:
  static constexpr uint32_t kDelayMs = 1500;
  void press(int value, uint32_t now_ms);
  // True once per burst of presses, kDelayMs after the last one; value is the setpoint.
  bool due(uint32_t now_ms, int* value);
  bool pending() const { return pending_; }
  void cancel() { pending_ = false; }

 private:
  bool pending_ = false;
  int value_ = 0;
  uint32_t last_ms_ = 0;
};

// One -/+ step, kept within [min, max].
int step_setpoint(int value, int step, int min, int max, int direction);
