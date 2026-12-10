#!/usr/bin/env python3
"""Ping IndexNow (Bing, Copilot, Yandex) with every URL in the built sitemap.

Runs in CI after deploy. Reads the domain and key from site.json and the URLs
from _site/sitemap.xml, so held guides (not in the sitemap) are never sent.
Never fails the build.
"""
import json, re, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main():
    site = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))
    key, host = site.get("indexnow_key"), site["domain"]
    if not key:
        print("[indexnow] no indexnow_key in site.json; skipping"); return
    sm = (ROOT / "_site" / "sitemap.xml").read_text(encoding="utf-8")
    urls = re.findall(r"<loc>(https://%s/[^<]*)</loc>" % re.escape(host), sm)
    if not urls:
        print("[indexnow] no urls; skipping"); return
    payload = {"host": host, "key": key, "keyLocation": f"https://{host}/{key}.txt", "urlList": urls}
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json; charset=utf-8"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            print(f"[indexnow] submitted {len(urls)} urls for {host} -> HTTP {r.status}")
    except Exception as e:
        print(f"[indexnow] ping failed (non-fatal): {e}")


if __name__ == "__main__":
    main()
