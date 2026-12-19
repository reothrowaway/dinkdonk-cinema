#include "http-get.hpp"

#include <windows.h>
#include <winhttp.h>

#include <vector>

static std::wstring widen(const std::string &s)
{
	if (s.empty())
		return std::wstring();
	int n = MultiByteToWideChar(CP_UTF8, 0, s.data(), (int)s.size(), nullptr, 0);
	std::wstring w(n, L'\0');
	MultiByteToWideChar(CP_UTF8, 0, s.data(), (int)s.size(), w.data(), n);
	return w;
}

struct Handle {
	HINTERNET h = nullptr;
	explicit Handle(HINTERNET x) : h(x) {}
	~Handle()
	{
		if (h)
			WinHttpCloseHandle(h);
	}
	operator HINTERNET() const { return h; }
};

bool http_get(const std::string &url, std::string &body, std::string &error)
{
	body.clear();
	std::wstring wurl = widen(url);
	URL_COMPONENTS uc = {sizeof(uc)};
	wchar_t host[256] = {0}, path[2048] = {0};
	uc.lpszHostName = host;
	uc.dwHostNameLength = 255;
	uc.lpszUrlPath = path;
	uc.dwUrlPathLength = 2047;
	if (!WinHttpCrackUrl(wurl.c_str(), 0, 0, &uc)) {
		error = "bad url";
		return false;
	}
	Handle session(WinHttpOpen(L"obs-dgg-emote-text", WINHTTP_ACCESS_TYPE_AUTOMATIC_PROXY, WINHTTP_NO_PROXY_NAME,
				   WINHTTP_NO_PROXY_BYPASS, 0));
	if (!session) {
		error = "WinHttpOpen failed";
		return false;
	}
	WinHttpSetTimeouts(session, 10000, 10000, 15000, 15000);
	Handle conn(WinHttpConnect(session, host, uc.nPort, 0));
	if (!conn) {
		error = "connect failed";
		return false;
	}
	DWORD flags = uc.nScheme == INTERNET_SCHEME_HTTPS ? WINHTTP_FLAG_SECURE : 0;
	Handle req(WinHttpOpenRequest(conn, L"GET", path, nullptr, WINHTTP_NO_REFERER, WINHTTP_DEFAULT_ACCEPT_TYPES, flags));
	if (!req) {
		error = "request failed";
		return false;
	}
	DWORD decomp = WINHTTP_DECOMPRESSION_FLAG_ALL;
	WinHttpSetOption(req, WINHTTP_OPTION_DECOMPRESSION, &decomp, sizeof(decomp));
	if (!WinHttpSendRequest(req, WINHTTP_NO_ADDITIONAL_HEADERS, 0, WINHTTP_NO_REQUEST_DATA, 0, 0, 0) ||
	    !WinHttpReceiveResponse(req, nullptr)) {
		error = "no answer (error " + std::to_string(GetLastError()) + ")";
		return false;
	}
	DWORD status = 0, len = sizeof(status);
	WinHttpQueryHeaders(req, WINHTTP_QUERY_STATUS_CODE | WINHTTP_QUERY_FLAG_NUMBER, WINHTTP_HEADER_NAME_BY_INDEX,
			    &status, &len, WINHTTP_NO_HEADER_INDEX);
	if (status != 200) {
		error = "HTTP " + std::to_string(status);
		return false;
	}
	std::vector<char> buf(64 * 1024);
	for (;;) {
		DWORD got = 0;
		if (!WinHttpReadData(req, buf.data(), (DWORD)buf.size(), &got)) {
			error = "read failed";
			return false;
		}
		if (!got)
			break;
		body.append(buf.data(), got);
		if (body.size() > 32 * 1024 * 1024) {
			error = "too big";
			return false;
		}
	}
	return true;
}
