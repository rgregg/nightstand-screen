#include "core/clock_source.h"

#include <utility>

void ClockSource::on_addon_time(std::string s, uint32_t now_ms) {
  addon_ = std::move(s);
  addon_ms_ = now_ms;
  has_addon_ = true;
}

std::string ClockSource::display(uint32_t now_ms, const std::tm* local) const {
  if (has_addon_ && now_ms - addon_ms_ <= kStaleMs) return addon_;
  if (local != nullptr) {
    char buf[8];
    std::strftime(buf, sizeof(buf), "%H:%M", local);
    return buf;
  }
  return addon_;
}
