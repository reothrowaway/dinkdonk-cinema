#include "emote-dock.hpp"
#include "emote-store.hpp"
#include "hub.hpp"

#include <obs-module.h>
#include <util/platform.h>

#include <QHBoxLayout>
#include <QKeyEvent>
#include <QScrollBar>
#include <QTimer>
#include <QToolButton>
#include <QVBoxLayout>

#include <algorithm>

#define T_(s) QString::fromUtf8(obs_module_text(s))

// ---------- line edit ----------
bool EmoteLineEdit::event(QEvent *e)
{
	if (e->type() == QEvent::KeyPress) {
		auto *k = static_cast<QKeyEvent *>(e);
		if (k->key() == Qt::Key_Tab || k->key() == Qt::Key_Backtab) {
			emit tabPressed(k->key() == Qt::Key_Backtab || (k->modifiers() & Qt::ShiftModifier));
			return true;
		}
	}
	return QLineEdit::event(e);
}

void EmoteLineEdit::keyPressEvent(QKeyEvent *e)
{
	if (e->key() == Qt::Key_Escape) {
		emit escapePressed();
		return;
	}
	if (e->key() != Qt::Key_Shift && e->key() != Qt::Key_Control && e->key() != Qt::Key_Alt &&
	    e->key() != Qt::Key_Meta)
		emit otherKey();
	QLineEdit::keyPressEvent(e);
}

// ---------- dock ----------
EmoteDock::EmoteDock(QWidget *parent) : QWidget(parent)
{
	setObjectName("dggEmoteTextDock");
	auto *v = new QVBoxLayout(this);
	v->setContentsMargins(4, 4, 4, 4);
	v->setSpacing(4);

	bar = new QWidget();
	barLayout = new QHBoxLayout(bar);
	barLayout->setContentsMargins(2, 2, 2, 2);
	barLayout->setSpacing(3);
	barLayout->addStretch(1);
	scroll = new QScrollArea();
	scroll->setWidget(bar);
	scroll->setWidgetResizable(true);
	scroll->setVerticalScrollBarPolicy(Qt::ScrollBarAlwaysOff);
	scroll->setHorizontalScrollBarPolicy(Qt::ScrollBarAsNeeded);
	scroll->setFixedHeight(52);
	scroll->setFocusPolicy(Qt::NoFocus);
	v->addWidget(scroll);

	auto *row = new QHBoxLayout();
	input = new EmoteLineEdit();
	input->setPlaceholderText(T_("Dock.Placeholder"));
	input->setMaxLength(500);
	clear = new QPushButton(T_("Dock.Clear"));
	clear->setFocusPolicy(Qt::NoFocus);
	row->addWidget(input, 1);
	row->addWidget(clear);
	v->addLayout(row);

	status = new QLabel();
	status->setStyleSheet("color: gray; font-size: 11px;");
	v->addWidget(status);
	v->addStretch(1);

	connect(input, &EmoteLineEdit::tabPressed, this, &EmoteDock::onTab);
	connect(input, &EmoteLineEdit::escapePressed, this, [this]() {
		cyc.on = false;
		showSuggestions({}, -1);
	});
	connect(input, &EmoteLineEdit::otherKey, this, [this]() { cyc.on = false; });
	connect(input, &QLineEdit::textEdited, this, [this]() {
		cyc.on = false;
		refreshSuggestions();
		textChanged();
	});
	connect(input, &QLineEdit::cursorPositionChanged, this, [this]() {
		if (programmatic)
			return;
		cyc.on = false;   // moved the caret: a new word
		refreshSuggestions();
	});
	connect(clear, &QPushButton::clicked, this, [this]() {
		input->clear();
		cyc.on = false;
		refreshSuggestions();
		textChanged();
		input->setFocus();
	});

	EmoteStore &store = EmoteStore::get();
	connect(&store, &EmoteStore::changed, this, [this]() {
		refreshSuggestions();
		updateStatus();
	});
	connect(&store, &EmoteStore::failed, this,
		[this](const QString &why) { status->setText(T_("Dock.LoadFailed") + " " + why); });
	connect(&store, &EmoteStore::thumbReady, this, [this](const QString &name) {
		for (QToolButton *b : bar->findChildren<QToolButton *>())
			if (b->property("emote").toString() == name)
				b->setIcon(EmoteStore::get().thumb(name, 28));
	});
	// the source count in the status line
	auto *t = new QTimer(this);
	connect(t, &QTimer::timeout, this, &EmoteDock::updateStatus);
	t->start(2000);

	saveTimer = new QTimer(this);
	saveTimer->setSingleShot(true);
	saveTimer->setInterval(1000);
	connect(saveTimer, &QTimer::timeout, this, &EmoteDock::save);

	load();
	Hub::get().setText(input->text().toStdString());
	updateStatus();
}

EmoteDock::~EmoteDock()
{
	save();
}

// like DGG: emotes that start with the word; exact case and recently used first, then ones that contain it
QStringList EmoteDock::matches(const QString &word) const
{
	if (word.isEmpty())
		return {};
	const QString lw = word.toLower();
	QStringList pre, mid;
	for (const QString &n : EmoteStore::get().names()) {
		QString ln = n.toLower();
		if (ln.startsWith(lw))
			pre << n;
		else if (ln.contains(lw))
			mid << n;
	}
	auto score = [&](const QString &n) {
		int r = recent.indexOf(n);
		return (n.startsWith(word) ? 0 : 1) * 1000 + (r >= 0 ? r : 100) * 5 + (int)n.size();
	};
	std::sort(pre.begin(), pre.end(), [&](const QString &a, const QString &b) {
		int sa = score(a), sb = score(b);
		return sa != sb ? sa < sb : a.compare(b, Qt::CaseInsensitive) < 0;
	});
	std::sort(mid.begin(), mid.end(), [](const QString &a, const QString &b) { return a.size() < b.size(); });
	return (pre + mid).mid(0, 30);
}

void EmoteDock::wordAt(int caret, int &start, int &end, QString &word) const
{
	const QString v = input->text();
	start = caret;
	while (start > 0 && !v.at(start - 1).isSpace())
		start--;
	end = caret;
	while (end < v.size() && !v.at(end).isSpace())
		end++;
	word = v.mid(start, caret - start);
}

void EmoteDock::showSuggestions(const QStringList &list, int on)
{
	if (list == shown) {   // same list: only move the highlight
		const auto buttons = bar->findChildren<QToolButton *>();
		for (QToolButton *b : buttons) {
			bool sel = b->property("index").toInt() == on;
			b->setChecked(sel);
			if (sel)
				scroll->ensureWidgetVisible(b, 8, 0);
		}
		return;
	}
	shown = list;
	for (QToolButton *b : bar->findChildren<QToolButton *>()) {
		b->setParent(nullptr);   // out of findChildren() at once
		b->deleteLater();
	}
	for (int i = 0; i < list.size(); i++) {
		auto *b = new QToolButton();
		b->setText(list[i]);
		b->setIcon(EmoteStore::get().thumb(list[i], 28));
		b->setIconSize(QSize(84, 28));
		b->setToolButtonStyle(Qt::ToolButtonTextBesideIcon);
		b->setCheckable(true);
		b->setChecked(i == on);
		b->setAutoRaise(true);
		b->setFocusPolicy(Qt::NoFocus);
		b->setProperty("emote", list[i]);
		b->setProperty("index", i);
		connect(b, &QToolButton::clicked, this, [this, list, i]() {
			pick(list, i);
			input->setFocus();
		});
		barLayout->insertWidget(i, b);
	}
	scroll->horizontalScrollBar()->setValue(0);
}

void EmoteDock::refreshSuggestions()
{
	int s, e;
	QString w;
	wordAt(input->cursorPosition(), s, e, w);
	showSuggestions(matches(w), -1);
}

// put list[i] in place of the word being completed, plus a space; Tab again replaces it with the next one
void EmoteDock::pick(const QStringList &list, int i)
{
	QString v = input->text();
	int start, end;
	if (cyc.on) {
		start = cyc.start;
		end = cyc.end;
	} else {
		QString w;
		wordAt(input->cursorPosition(), start, end, w);
		if (end < v.size() && v.at(end) == ' ')
			end++;
	}
	const QString ins = list[i] + ' ';
	v = v.left(start) + ins + v.mid(end);
	programmatic = true;
	input->setText(v);
	input->setCursorPosition(start + ins.size());
	programmatic = false;
	cyc.on = true;
	cyc.start = start;
	cyc.end = start + ins.size();
	cyc.list = list;
	cyc.i = i;
	showSuggestions(list, i);
	useRecent(list[i]);
	textChanged();
}

void EmoteDock::onTab(bool back)
{
	if (cyc.on && !cyc.list.isEmpty()) {
		int n = cyc.list.size();
		pick(cyc.list, (cyc.i + (back ? n - 1 : 1)) % n);
		return;
	}
	int s, e;
	QString w;
	wordAt(input->cursorPosition(), s, e, w);
	QStringList list = matches(w);
	if (!list.isEmpty())
		pick(list, back ? list.size() - 1 : 0);
}

void EmoteDock::textChanged()
{
	Hub::get().setText(input->text().toStdString());
	updateStatus();
	saveTimer->start();
}

void EmoteDock::useRecent(const QString &name)
{
	recent.removeAll(name);
	recent.prepend(name);
	while (recent.size() > 40)
		recent.removeLast();
}

void EmoteDock::updateStatus()
{
	int n = (int)EmoteStore::get().names().size();
	int sources = Hub::get().sourceCount();
	if (!n)
		status->setText(T_("Dock.Loading"));
	else if (!sources)
		status->setText(QString("%1 emotes · ").arg(n) + T_("Dock.NoSource"));
	else
		status->setText(QString("%1 emotes · ").arg(n) + T_("Dock.OnStream").arg(sources));
}

// the text and the recent emotes survive an OBS restart (plugin config folder)
void EmoteDock::load()
{
	char *path = obs_module_config_path("dock.json");
	obs_data_t *d = path ? obs_data_create_from_json_file(path) : nullptr;
	bfree(path);
	if (!d)
		return;
	programmatic = true;
	input->setText(QString::fromUtf8(obs_data_get_string(d, "text")));
	programmatic = false;
	recent = QString::fromUtf8(obs_data_get_string(d, "recent")).split(' ', Qt::SkipEmptyParts);
	obs_data_release(d);
}

void EmoteDock::save()
{
	char *dir = obs_module_config_path("");
	if (dir) {
		os_mkdirs(dir);
		bfree(dir);
	}
	char *path = obs_module_config_path("dock.json");
	if (!path)
		return;
	obs_data_t *d = obs_data_create();
	obs_data_set_string(d, "text", input->text().toUtf8().constData());
	obs_data_set_string(d, "recent", recent.join(' ').toUtf8().constData());
	obs_data_save_json_safe(d, path, "tmp", "bak");
	obs_data_release(d);
	bfree(path);
}
