// DGG Emote Text for OBS: a text source that shows Destiny.gg emotes as emotes, typed in a dock with DGG-style
// Tab completion.
#include <obs-module.h>
#include <obs-frontend-api.h>

#include <QMainWindow>

#include "emote-dock.hpp"
#include "emote-store.hpp"
#include "emote-text-source.hpp"

OBS_DECLARE_MODULE()
OBS_MODULE_USE_DEFAULT_LOCALE("dgg-emote-text", "en-US")

MODULE_EXPORT const char *obs_module_description(void)
{
	return "Text source with Destiny.gg emotes and a typing dock with Tab completion";
}

bool obs_module_load(void)
{
	register_emote_text_source();
	blog(LOG_INFO, "[dgg-emote-text] loaded");
	return true;
}

// after every module loaded: Qt and the main window are up, the browser plugin is registered
void obs_module_post_load(void)
{
	EmoteStore::get();   // starts fetching the emote list
	auto *main = static_cast<QMainWindow *>(obs_frontend_get_main_window());
	auto *dock = new EmoteDock(main);
	if (!obs_frontend_add_dock_by_id("dgg-emote-text-dock", obs_module_text("DockTitle"), dock))
		delete dock;
}

void obs_module_unload(void)
{
	obs_frontend_remove_dock("dgg-emote-text-dock");
}
