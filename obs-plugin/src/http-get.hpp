// Plain HTTPS GET with Windows' WinHTTP. OBS ships Qt's network module without a TLS backend plugin, so Qt can't
// do HTTPS inside OBS; WinHTTP is part of Windows. Blocking: call it off the UI thread.
#pragma once

#include <string>

bool http_get(const std::string &url, std::string &body, std::string &error);
