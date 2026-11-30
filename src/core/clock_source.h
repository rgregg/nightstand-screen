#pragma once
#include <cstdint>
#include <ctime>
#include <string>

// Shows the add-on's time string while it is fresh, else local SNTP time.
class ClockSource {
 public:
  void on_addon_time(std::string s, uint32_t now_ms);
  // local is null while SNTP has not synced.
  std::string display(uint32_t now_ms, const std::tm* local) const;

 private:
  static constexpr uint32_t kStaleMs = 120000;
  std::string addon_;
  uint32_t addon_ms_ = 0;
  bool has_addon_ = false;
};
