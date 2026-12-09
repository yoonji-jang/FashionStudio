"""지그재그 검색 페이지 확인 (12/09). 본문은 짧은 것만 찍는다."""

import json
from urllib.parse import quote

import httpx
from playwright.sync_api import sync_playwright

from tools.scout import SEARCH_URL, USER_AGENT

URL = SEARCH_URL.format(keyword=quote("크롭 숏패딩"))
NEW_UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36"
)

for ua in (USER_AGENT, NEW_UA):
    r = httpx.get(URL, headers={"User-Agent": ua, "Accept-Language": "ko-KR"}, follow_redirects=True)
    print("HTTPX", ua[-30:], r.status_code, len(r.text), dict(list(r.headers.items())[:12]))
    if len(r.text) < 400:
        print("BODY", r.text)
r = httpx.get("https://zigzag.kr/robots.txt")
print("ROBOTS", r.status_code, r.text[:300])

with sync_playwright() as p:
    browser = p.chromium.launch()
    for name, ua in (("old", USER_AGENT), ("new", NEW_UA), ("default", None)):
        kw = {"locale": "ko-KR", "viewport": {"width": 1280, "height": 900}}
        if ua:
            kw["user_agent"] = ua
        page = browser.new_page(**kw)
        hits = []

        def on_response(resp, hits=hits) -> None:
            t = resp.request.resource_type
            if t in ("fetch", "xhr"):
                op = ""
                pd = resp.request.post_data
                if pd:
                    try:
                        op = json.loads(pd).get("operationName", "")
                    except Exception:  # noqa: BLE001
                        op = "?"
                hits.append(f"{resp.status} {resp.url[:120]} {op}")

        page.on("response", on_response)
        try:
            resp = page.goto(URL, wait_until="networkidle", timeout=60000)
            print("PW", name, resp.status if resp else None, dict(list(resp.headers.items())[:12]) if resp else "")
        except Exception as e:  # noqa: BLE001
            print("PW", name, "goto err", e)
        page.wait_for_timeout(3000)
        html = page.content()
        print("PW", name, "html", len(html), "products", html.count("/catalog/products/"))
        if len(html) < 400:
            print("PW BODY", html)
        for h in hits[:40]:
            print("   ", h)
        page.close()
    browser.close()
