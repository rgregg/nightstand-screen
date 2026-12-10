#pragma once
#include "core/panel_config.h"

// NVS-backed PanelConfig. config_load returns false when nothing valid is stored.
bool config_load(PanelConfig& c);
void config_save(const PanelConfig& c);
void config_wipe();
