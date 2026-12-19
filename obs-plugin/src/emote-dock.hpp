// The "DGG Emote Text" dock: type like in DGG chat. Emotes that match the word under the caret show above the box;
// Tab / Shift+Tab completes and cycles through them, a click inserts one. Every edit goes live to the sources.
#pragma once

#include <QLabel>
#include <QLineEdit>
#include <QPushButton>
#include <QScrollArea>
#include <QStringList>
#include <QWidget>

class QHBoxLayout;
class QToolButton;
class QTimer;

class EmoteLineEdit : public QLineEdit {
	Q_OBJECT
public:
	using QLineEdit::QLineEdit;
signals:
	void tabPressed(bool back);
	void escapePressed();
	void otherKey();

protected:
	bool event(QEvent *e) override;   // Tab would move the focus otherwise
	void keyPressEvent(QKeyEvent *e) override;
};

class EmoteDock : public QWidget {
	Q_OBJECT
public:
	explicit EmoteDock(QWidget *parent = nullptr);
	~EmoteDock() override;

private:
	QStringList matches(const QString &word) const;
	void wordAt(int caret, int &start, int &end, QString &word) const;
	void showSuggestions(const QStringList &list, int on);
	void refreshSuggestions();
	void pick(const QStringList &list, int i);
	void onTab(bool back);
	void textChanged();
	void useRecent(const QString &name);
	void updateStatus();
	void load();
	void save();

	EmoteLineEdit *input;
	QPushButton *clear;
	QScrollArea *scroll;
	QWidget *bar;
	QHBoxLayout *barLayout;
	QLabel *status;
	QTimer *saveTimer;
	QStringList shown;
	QStringList recent;

	struct Cycle {
		bool on = false;
		int start = 0, end = 0, i = 0;
		QStringList list;
	} cyc;
	bool programmatic = false;
};
