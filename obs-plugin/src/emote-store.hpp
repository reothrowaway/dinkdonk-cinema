// DGG's emote list and emote CSS, fetched straight from DGG's CDN (r2cdn.destiny.gg) every 30 minutes, plus small
// thumbnails for the dock's suggestion bar. Lives on the Qt main thread.
#pragma once

#include <QHash>
#include <QObject>
#include <QPixmap>
#include <QSet>
#include <QStringList>
#include <QTimer>

#include <functional>
#include <string>

class EmoteStore : public QObject {
	Q_OBJECT
public:
	static EmoteStore &get();

	const QStringList &names() const { return names_; }
	bool has(const QString &n) const { return urls.contains(n); }
	// a thumbnail of the emote's first frame, height px; null until downloaded (thumbReady then fires)
	QPixmap thumb(const QString &name, int height);

signals:
	void changed();
	void thumbReady(const QString &name);
	void failed(const QString &why);

private:
	EmoteStore();
	void refresh();
	void gotList(const QByteArray &body);
	void gotCss(QByteArray body);

	// download on a worker thread, then run done(ok, body, error) back on the Qt main thread
	void fetch(const QString &url, std::function<void(bool, const QByteArray &, const QString &)> done);

	QTimer timer;
	QStringList names_;
	QHash<QString, QString> urls;        // name -> image url
	QHash<QString, int> frameW, frameX;  // sprite sheets: one frame's width and the sheet offset, from the CSS
	QHash<QString, QPixmap> thumbs;
	QSet<QString> loading;
};
