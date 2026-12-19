// Shared state of the plugin: the text typed in the dock, DGG's emote CSS, and the live sources that show them.
// The dock writes here (Qt main thread); each source reads here when it pushes to its hidden browser
// (also from the graphics thread, every second), so everything is behind one mutex.
#pragma once

#include <obs-module.h>

#include <mutex>
#include <string>
#include <vector>

struct EmoteTextSource;

class Hub {
public:
	static Hub &get();

	void setText(const std::string &text);
	std::string text();

	void setEmoteCss(const std::string &css);
	std::string emoteCss();

	void add(EmoteTextSource *s);
	void remove(EmoteTextSource *s);
	int sourceCount();

private:
	std::mutex mtx;
	std::string text_;
	std::string css_;
	std::vector<EmoteTextSource *> sources;
};
