#pragma once
// NSPanel Lovelace UI panel protocol: the add-on sends "keyword~field~field..."
// payloads on cmnd/<panel>/CustomSend; the panel answers with comma-separated
// events wrapped as {"CustomRecv":"..."} on tele/<panel>/RESULT.
#include <cstdint>
#include <string>
#include <string_view>
#include <vector>

// Splits on '~', keeping empty fields ("a~~b" -> {"a","","b"}).
std::vector<std::string_view> split_tilde(std::string_view payload);

enum class CmdKind {
  PageType,
  EntityUpd,
  EntityUpdateDetail,
  EntityUpdateDetail2,
  Time,
  Date,
  WeatherUpdate,
  Dimmode,
  Timeout,
  Color,
  StatusUpdate,
  Notify,
  Unknown
};

struct Command {
  CmdKind kind = CmdKind::Unknown;
  std::vector<std::string> fields;  // excludes the keyword
};

Command parse_command(std::string_view payload);

std::string ev_startup();
std::string ev_button(std::string_view entity, std::string_view action, std::string_view value = {});
std::string ev_open_detail(std::string_view page, std::string_view iid);
std::string ev_sleep_reached(std::string_view page);
std::string wrap_custom_recv(std::string_view ev);

// Sends event,startup every 5 s until the add-on shows a page; an add-on restart
// (pageType~pageStartup) starts it again.
class Handshake {
 public:
  void on_command(const Command& c);
  bool should_send_startup(uint32_t now_ms);
  bool in_startup() const { return startup_; }

 private:
  static constexpr uint32_t kIntervalMs = 5000;
  bool startup_ = true;
  bool sent_ = false;
  uint32_t last_ms_ = 0;
};
