#pragma once

#include <obs-module.h>
#include <string>

struct EmoteTextSource;

void register_emote_text_source();

// called by Hub with its lock held: they must not call back into Hub
void emote_text_push(EmoteTextSource *s, const std::string &text);
void emote_text_set_css(EmoteTextSource *s, const std::string &emoteCss);
