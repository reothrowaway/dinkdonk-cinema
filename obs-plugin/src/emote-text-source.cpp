// "DGG Emote Text" source. It draws a hidden (private) OBS browser source that loads the plugin's own page
// (data/emote-text.html) with DGG's emote CSS injected, so emotes look and animate exactly as in DGG chat.
// The text and the look travel to the page as a JavaScript event (obs-browser's "javascript_event" proc), sent
// when something changes and again every second, so a page that just (re)loaded catches up.
#include "emote-text-source.hpp"
#include "hub.hpp"

#include <util/bmem.h>
#include <util/platform.h>

#include <cstdio>
#include <mutex>

#define S_WIDTH "width"
#define S_HEIGHT "height"
#define S_FONT "font"
#define S_COLOR "color"
#define S_ALIGN "align"
#define S_VALIGN "valign"
#define S_OUTLINE "outline"
#define S_OUTLINE_COLOR "outline_color"
#define S_SHADOW "shadow"
#define S_EMOTE_PCT "emote_pct"
#define S_BG "bg_color"

#define T_(s) obs_module_text(s)

struct EmoteTextSource {
	obs_source_t *self = nullptr;
	obs_source_t *browser = nullptr;
	uint32_t width = 1280, height = 200;
	std::mutex mtx;      // style + lastSent
	std::string style;   // JSON object of the look
	float since = 0.0f;  // seconds since the last push
};

// OBS colors are 0xAABBGGRR
static std::string css_color(long long c)
{
	unsigned v = (unsigned)c;
	char buf[64];
	snprintf(buf, sizeof(buf), "rgba(%u,%u,%u,%.3f)", v & 0xff, (v >> 8) & 0xff, (v >> 16) & 0xff,
		 ((v >> 24) & 0xff) / 255.0);
	return buf;
}

// obs_module_file() can be relative to OBS's working folder; obs-browser needs an absolute path for local files
static std::string page_path()
{
	char *p = obs_module_file("emote-text.html");
	char *abs = p ? os_get_abs_path_ptr(p) : nullptr;
	std::string out = abs ? abs : (p ? p : "");
	bfree(abs);
	bfree(p);
	return out;
}

static void set_browser_settings(obs_data_t *bs, uint32_t w, uint32_t h, const std::string &emoteCss)
{
	obs_data_set_bool(bs, "is_local_file", true);
	obs_data_set_string(bs, "local_file", page_path().c_str());
	obs_data_set_int(bs, "width", w);
	obs_data_set_int(bs, "height", h);
	obs_data_set_bool(bs, "shutdown", false);
	obs_data_set_bool(bs, "restart_when_active", false);
	obs_data_set_bool(bs, "reroute_audio", false);
	// obs-browser injects this into the page; the page's own CSS keeps the background transparent
	obs_data_set_string(bs, "css", emoteCss.c_str());
}

void emote_text_push(EmoteTextSource *s, const std::string &text)
{
	if (!s->browser)
		return;
	std::string style;
	{
		std::lock_guard<std::mutex> lock(s->mtx);
		style = s->style;
		s->since = 0.0f;
	}
	obs_data_t *msg = obs_data_create();
	obs_data_set_string(msg, "text", text.c_str());
	obs_data_t *st = obs_data_create_from_json(style.c_str());
	if (st) {
		obs_data_set_obj(msg, "style", st);
		obs_data_release(st);
	}
	const char *json = obs_data_get_json(msg);

	calldata_t cd = {0};
	calldata_set_string(&cd, "eventName", "dggEmoteText");
	calldata_set_string(&cd, "jsonString", json);
	proc_handler_call(obs_source_get_proc_handler(s->browser), "javascript_event", &cd);
	calldata_free(&cd);
	obs_data_release(msg);
}

void emote_text_set_css(EmoteTextSource *s, const std::string &emoteCss)
{
	if (!s->browser)
		return;
	obs_data_t *bs = obs_source_get_settings(s->browser);
	set_browser_settings(bs, s->width, s->height, emoteCss);
	obs_source_update(s->browser, bs);   // reloads the page once, when the emote list arrives or changes
	obs_data_release(bs);
}

static const char *et_get_name(void *)
{
	return T_("EmoteText");
}

static void et_update(void *data, obs_data_t *settings)
{
	auto *s = static_cast<EmoteTextSource *>(data);

	uint32_t w = (uint32_t)obs_data_get_int(settings, S_WIDTH);
	uint32_t h = (uint32_t)obs_data_get_int(settings, S_HEIGHT);
	bool resized = w != s->width || h != s->height;
	s->width = w;
	s->height = h;

	obs_data_t *font = obs_data_get_obj(settings, S_FONT);
	obs_data_t *st = obs_data_create();
	obs_data_set_string(st, "font", font ? obs_data_get_string(font, "face") : "Arial");
	obs_data_set_int(st, "size", font ? obs_data_get_int(font, "size") : 48);
	long long flags = font ? obs_data_get_int(font, "flags") : 0;
	obs_data_set_bool(st, "bold", (flags & OBS_FONT_BOLD) != 0);
	obs_data_set_bool(st, "italic", (flags & OBS_FONT_ITALIC) != 0);
	obs_data_release(font);
	obs_data_set_string(st, "color", css_color(obs_data_get_int(settings, S_COLOR)).c_str());
	obs_data_set_string(st, "align", obs_data_get_string(settings, S_ALIGN));
	obs_data_set_string(st, "valign", obs_data_get_string(settings, S_VALIGN));
	obs_data_set_int(st, "outline", obs_data_get_int(settings, S_OUTLINE));
	obs_data_set_string(st, "outlineColor", css_color(obs_data_get_int(settings, S_OUTLINE_COLOR)).c_str());
	obs_data_set_bool(st, "shadow", obs_data_get_bool(settings, S_SHADOW));
	obs_data_set_int(st, "emotePct", obs_data_get_int(settings, S_EMOTE_PCT));
	obs_data_set_string(st, "bg", css_color(obs_data_get_int(settings, S_BG)).c_str());
	{
		std::lock_guard<std::mutex> lock(s->mtx);
		s->style = obs_data_get_json(st);
	}
	obs_data_release(st);

	if (resized && s->browser)
		emote_text_set_css(s, Hub::get().emoteCss());
	emote_text_push(s, Hub::get().text());
}

static void *et_create(obs_data_t *settings, obs_source_t *source)
{
	auto *s = new EmoteTextSource();
	s->self = source;
	s->width = (uint32_t)obs_data_get_int(settings, S_WIDTH);
	s->height = (uint32_t)obs_data_get_int(settings, S_HEIGHT);

	obs_data_t *bs = obs_data_create();
	set_browser_settings(bs, s->width, s->height, Hub::get().emoteCss());
	s->browser = obs_source_create_private("browser_source", "dgg-emote-text-page", bs);
	obs_data_release(bs);
	if (!s->browser)
		blog(LOG_WARNING, "[dgg-emote-text] could not create the browser source (is obs-browser installed?)");

	et_update(s, settings);
	Hub::get().add(s);
	return s;
}

static void et_destroy(void *data)
{
	auto *s = static_cast<EmoteTextSource *>(data);
	Hub::get().remove(s);   // waits for a push in progress
	obs_source_release(s->browser);
	delete s;
}

static void et_defaults(obs_data_t *settings)
{
	obs_data_set_default_int(settings, S_WIDTH, 1280);
	obs_data_set_default_int(settings, S_HEIGHT, 200);
	obs_data_t *font = obs_data_create();
	obs_data_set_string(font, "face", "Arial");
	obs_data_set_string(font, "style", "Bold");
	obs_data_set_int(font, "size", 48);
	obs_data_set_int(font, "flags", OBS_FONT_BOLD);
	obs_data_set_default_obj(settings, S_FONT, font);
	obs_data_release(font);
	obs_data_set_default_int(settings, S_COLOR, 0xFFFFFFFF);
	obs_data_set_default_string(settings, S_ALIGN, "left");
	obs_data_set_default_string(settings, S_VALIGN, "top");
	obs_data_set_default_int(settings, S_OUTLINE, 6);
	obs_data_set_default_int(settings, S_OUTLINE_COLOR, 0xFF000000);
	obs_data_set_default_bool(settings, S_SHADOW, true);
	obs_data_set_default_int(settings, S_EMOTE_PCT, 100);
	obs_data_set_default_int(settings, S_BG, 0x00000000);
}

static obs_properties_t *et_properties(void *)
{
	obs_properties_t *p = obs_properties_create();
	obs_properties_add_text(p, "info", T_("Info"), OBS_TEXT_INFO);
	obs_properties_add_int(p, S_WIDTH, T_("Width"), 16, 8192, 1);
	obs_properties_add_int(p, S_HEIGHT, T_("Height"), 16, 8192, 1);
	obs_properties_add_font(p, S_FONT, T_("Font"));
	obs_properties_add_color_alpha(p, S_COLOR, T_("Color"));
	obs_property_t *a = obs_properties_add_list(p, S_ALIGN, T_("Align"), OBS_COMBO_TYPE_LIST, OBS_COMBO_FORMAT_STRING);
	obs_property_list_add_string(a, T_("Left"), "left");
	obs_property_list_add_string(a, T_("Center"), "center");
	obs_property_list_add_string(a, T_("Right"), "right");
	obs_property_t *v = obs_properties_add_list(p, S_VALIGN, T_("VAlign"), OBS_COMBO_TYPE_LIST, OBS_COMBO_FORMAT_STRING);
	obs_property_list_add_string(v, T_("Top"), "top");
	obs_property_list_add_string(v, T_("Middle"), "center");
	obs_property_list_add_string(v, T_("Bottom"), "bottom");
	obs_properties_add_int_slider(p, S_OUTLINE, T_("Outline"), 0, 40, 1);
	obs_properties_add_color(p, S_OUTLINE_COLOR, T_("OutlineColor"));
	obs_properties_add_bool(p, S_SHADOW, T_("Shadow"));
	obs_properties_add_int_slider(p, S_EMOTE_PCT, T_("EmoteSize"), 25, 400, 5);
	obs_properties_add_color_alpha(p, S_BG, T_("Background"));
	return p;
}

static void et_tick(void *data, float seconds)
{
	auto *s = static_cast<EmoteTextSource *>(data);
	bool due;
	{
		std::lock_guard<std::mutex> lock(s->mtx);
		s->since += seconds;
		due = s->since >= 1.0f;
	}
	if (due)
		emote_text_push(s, Hub::get().text());
}

static void et_render(void *data, gs_effect_t *)
{
	auto *s = static_cast<EmoteTextSource *>(data);
	if (s->browser)
		obs_source_video_render(s->browser);
}

static uint32_t et_width(void *data)
{
	return static_cast<EmoteTextSource *>(data)->width;
}

static uint32_t et_height(void *data)
{
	return static_cast<EmoteTextSource *>(data)->height;
}

// the hidden browser counts as part of this source, so OBS shows/activates it with us
static void et_enum_active(void *data, obs_source_enum_proc_t cb, void *param)
{
	auto *s = static_cast<EmoteTextSource *>(data);
	if (s->browser)
		cb(s->self, s->browser, param);
}

void register_emote_text_source()
{
	obs_source_info info = {};
	info.id = "dgg_emote_text";
	info.type = OBS_SOURCE_TYPE_INPUT;
	info.output_flags = OBS_SOURCE_VIDEO | OBS_SOURCE_CUSTOM_DRAW | OBS_SOURCE_SRGB;
	info.icon_type = OBS_ICON_TYPE_TEXT;
	info.get_name = et_get_name;
	info.create = et_create;
	info.destroy = et_destroy;
	info.update = et_update;
	info.get_defaults = et_defaults;
	info.get_properties = et_properties;
	info.video_tick = et_tick;
	info.video_render = et_render;
	info.get_width = et_width;
	info.get_height = et_height;
	info.enum_active_sources = et_enum_active;
	obs_register_source(&info);
}
