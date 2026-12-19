#include "emote-store.hpp"
#include "hub.hpp"
#include "http-get.hpp"

#include <obs-module.h>

#include <QImage>
#include <QJsonArray>
#include <QJsonDocument>
#include <QJsonObject>
#include <QPointer>
#include <QRegularExpression>

#include <thread>

static const char *CDN = "https://r2cdn.destiny.gg";

EmoteStore &EmoteStore::get()
{
	static EmoteStore *store = new EmoteStore();   // lives until OBS exits
	return *store;
}

EmoteStore::EmoteStore()
{
	connect(&timer, &QTimer::timeout, this, &EmoteStore::refresh);
	timer.start(30 * 60 * 1000);   // DGG adds emotes now and then
	refresh();
}

void EmoteStore::fetch(const QString &url, std::function<void(bool, const QByteArray &, const QString &)> done)
{
	QPointer<EmoteStore> self(this);
	std::thread([self, url = url.toStdString(), done]() {
		std::string body, error;
		bool ok = http_get(url, body, error);
		QByteArray data(body.data(), (qsizetype)body.size());
		QString err = QString::fromStdString(error);
		if (self)
			QMetaObject::invokeMethod(self.data(), [done, ok, data, err]() { done(ok, data, err); }, Qt::QueuedConnection);
	}).detach();
}

void EmoteStore::refresh()
{
	fetch(QString(CDN) + "/emotes/emotes.json", [this](bool ok, const QByteArray &body, const QString &err) {
		if (!ok) {
			blog(LOG_WARNING, "[dgg-emote-text] emotes.json: %s", qPrintable(err));
			emit failed(err);
			QTimer::singleShot(10000, this, &EmoteStore::refresh);   // try again soon
			return;
		}
		gotList(body);
		// the CSS after the list, so has() already knows every name
		fetch(QString(CDN) + "/emotes/emotes.css", [this](bool ok2, const QByteArray &css, const QString &err2) {
			if (ok2)
				gotCss(css);
			else
				blog(LOG_WARNING, "[dgg-emote-text] emotes.css: %s", qPrintable(err2));
		});
	});
}

void EmoteStore::gotList(const QByteArray &body)
{
	QJsonArray arr = QJsonDocument::fromJson(body).array();
	QStringList n;
	QHash<QString, QString> u;
	for (const QJsonValue &v : arr) {
		QJsonObject e = v.toObject();
		QString prefix = e.value("prefix").toString();
		QString url = e.value("image").toArray().at(0).toObject().value("url").toString();
		if (prefix.isEmpty() || url.isEmpty())
			continue;
		n << prefix;
		u.insert(prefix, url);
	}
	if (n.isEmpty())
		return;
	names_ = n;
	urls = u;
	blog(LOG_INFO, "[dgg-emote-text] %d emotes", (int)n.size());
	emit changed();
}

void EmoteStore::gotCss(QByteArray body)
{
	QString css = QString::fromUtf8(body);
	// relative image URLs would point at the local page; make them absolute (same as standby-server.js)
	static const QRegularExpression rel(R"(url\(\s*["']?(?!https?:|data:)([^"')]+)["']?\s*\))");
	css.replace(rel, QString("url(\"%1/emotes/\\1\")").arg(CDN));

	// sprite sheets for the dock thumbnails: the last plain ".emote.NAME { ... }" rule's width and background-position
	static const QRegularExpression rule(R"(^\.emote\.([A-Za-z0-9_-]+)\s*\{([^}]*)\})",
					     QRegularExpression::MultilineOption);
	static const QRegularExpression width(R"((?:^|[;\s])width:\s*(\d+)px)");
	static const QRegularExpression bgpos(R"(background-position:\s*(-?\d+)px)");
	frameW.clear();
	frameX.clear();
	auto it = rule.globalMatch(css);
	while (it.hasNext()) {
		auto m = it.next();
		QString name = m.captured(1), decl = m.captured(2);
		auto w = width.match(decl);
		if (w.hasMatch())
			frameW.insert(name, w.captured(1).toInt());
		auto x = bgpos.match(decl);
		if (x.hasMatch())
			frameX.insert(name, -x.captured(1).toInt());
	}
	thumbs.clear();
	Hub::get().setEmoteCss(css.toStdString());
	emit changed();
}

QPixmap EmoteStore::thumb(const QString &name, int height)
{
	QString key = name + "@" + QString::number(height);
	auto hit = thumbs.find(key);
	if (hit != thumbs.end())
		return hit.value();
	if (!urls.contains(name) || loading.contains(key))
		return QPixmap();
	loading.insert(key);
	fetch(urls.value(name), [this, name, key, height](bool ok, const QByteArray &data, const QString &) {
		loading.remove(key);
		QImage img = ok ? QImage::fromData(data) : QImage();   // first frame of a GIF/WebP
		if (img.isNull())
			return;
		int fw = frameW.value(name, img.width());
		int fx = frameX.value(name, 0);
		if (fw > 0 && fw < img.width()) {
			fx = qBound(0, fx, img.width() - fw);
			img = img.copy(fx, 0, fw, img.height());
		}
		thumbs.insert(key, QPixmap::fromImage(img.scaledToHeight(height, Qt::SmoothTransformation)));
		emit thumbReady(name);
	});
	return QPixmap();
}
