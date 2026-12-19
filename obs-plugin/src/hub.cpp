#include "hub.hpp"
#include "emote-text-source.hpp"

#include <algorithm>

Hub &Hub::get()
{
	static Hub hub;
	return hub;
}

// Pushing happens with the lock held, so a source can't be destroyed halfway (its destroy waits in remove()).
void Hub::setText(const std::string &text)
{
	std::lock_guard<std::mutex> lock(mtx);
	if (text == text_)
		return;
	text_ = text;
	for (EmoteTextSource *s : sources)
		emote_text_push(s, text_);
}

std::string Hub::text()
{
	std::lock_guard<std::mutex> lock(mtx);
	return text_;
}

void Hub::setEmoteCss(const std::string &css)
{
	std::lock_guard<std::mutex> lock(mtx);
	if (css == css_)
		return;
	css_ = css;
	for (EmoteTextSource *s : sources)
		emote_text_set_css(s, css_);
}

std::string Hub::emoteCss()
{
	std::lock_guard<std::mutex> lock(mtx);
	return css_;
}

void Hub::add(EmoteTextSource *s)
{
	std::lock_guard<std::mutex> lock(mtx);
	sources.push_back(s);
}

void Hub::remove(EmoteTextSource *s)
{
	std::lock_guard<std::mutex> lock(mtx);
	sources.erase(std::remove(sources.begin(), sources.end(), s), sources.end());
}

int Hub::sourceCount()
{
	std::lock_guard<std::mutex> lock(mtx);
	return (int)sources.size();
}
