"""Tell IndexNow search engines (Bing, which feeds ChatGPT search and Copilot, plus Yandex, Seznam, Naver)
which Strikethrough pages changed, so they recrawl them within hours instead of weeks.

Reads sitemap.xml, whose <lastmod> is each page's real content date (build_pages.py), and submits
  --all          every URL (first run, or after a sitewide change)
  (default)      URLs whose lastmod is the newest date in the sitemap, i.e. pages changed in the latest refresh
The key file /<KEY>.txt at the site root proves we own the host. Run by .github/workflows/indexnow.yml.
Added by the GM, 29 Dec 2026. Google does not use IndexNow (it reads the sitemap).
"""
import json
import pathlib
import re
import sys
import time
import urllib.error
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent.parent
HOST = "strikethrough.com.au"
KEY = "4f5f719655957647b1c25529143f385b"
KEY_URL = f"https://{HOST}/{KEY}.txt"
UA = "StrikethroughIndexNow/1.0 (+https://strikethrough.com.au/contact/)"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read().decode("utf-8", "replace")


def wait_for_key(tries=12, gap=30):
    """The key file deploys with the same push (Workers Builds takes ~1 minute)."""
    for i in range(tries):
        try:
            if get(KEY_URL).strip() == KEY:
                return True
        except Exception as ex:  # noqa: BLE001
            print("key not live yet:", ex)
        time.sleep(gap)
    return False


def main():
    sm = (HERE / "sitemap.xml").read_text()
    pairs = re.findall(r"<loc>([^<]+)</loc><lastmod>([^<]+)</lastmod>", sm)
    if "--all" in sys.argv:
        urls = [u for u, _ in pairs]
    else:
        newest = max(d for _, d in pairs)
        urls = [u for u, d in pairs if d == newest]
    urls = [u for u in urls if u.startswith(f"https://{HOST}/")][:10000]
    print(len(urls), "URLs to submit")
    if not urls:
        return
    if not wait_for_key():
        sys.exit(f"key file not live at {KEY_URL}")
    body = json.dumps({"host": HOST, "key": KEY, "keyLocation": KEY_URL, "urlList": urls}).encode()
    # A new key can be refused with 403 SiteVerificationNotCompleted for a few minutes while the
    # search engine fetches the key file, so retry a few times before giving up.
    for attempt in range(6):
        req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body, method="POST",
                                     headers={"Content-Type": "application/json; charset=utf-8", "User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                print("IndexNow:", r.status)
                return
        except urllib.error.HTTPError as ex:
            msg = ex.read()[:300]
            print("IndexNow error:", ex.code, msg)
            if ex.code == 429:
                return
            if ex.code == 403 and b"SiteVerificationNotCompleted" in msg and attempt < 5:
                time.sleep(120)
                continue
            sys.exit(1)


if __name__ == "__main__":
    main()
