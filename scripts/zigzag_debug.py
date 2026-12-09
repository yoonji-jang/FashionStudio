"""지그재그 검색 페이지가 받는 응답 URL 을 찍는다 (본문은 저장·출력하지 않음)."""

import json
from urllib.parse import quote

from playwright.sync_api import sync_playwright

from tools.scout import SEARCH_URL, USER_AGENT

KW = "크롭 숏패딩"

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(
        user_agent=USER_AGENT, locale="ko-KR", viewport={"width": 1280, "height": 900}
    )

    def on_response(resp) -> None:
        ct = resp.headers.get("content-type", "")
        info = ""
        if "json" in ct:
            try:
                body = resp.json()
                s = json.dumps(body)
                keys = list(body.keys())[:5] if isinstance(body, dict) else type(body).__name__
                info = (
                    f"len={len(s)} catalog_product_id={s.count('catalog_product_id')} keys={keys}"
                )
                if isinstance(body, dict) and isinstance(body.get("data"), dict):
                    info += f" data_keys={list(body['data'].keys())[:5]}"
            except Exception as e:  # noqa: BLE001
                info = f"json err {e}"
        if resp.request.resource_type in ("fetch", "xhr", "document") or "json" in ct:
            req = resp.request
            op = ""
            if req.method == "POST" and req.post_data:
                try:
                    pd = json.loads(req.post_data)
                    op = f" op={pd.get('operationName') if isinstance(pd, dict) else '?'}"
                except Exception:  # noqa: BLE001
                    op = " op=?"
            print(f"{resp.status} {req.method} {req.resource_type} {resp.url[:160]}{op} {info}")

    page.on("response", on_response)
    url = SEARCH_URL.format(keyword=quote(KW))
    try:
        page.goto(url, wait_until="networkidle", timeout=60000)
    except Exception as e:  # noqa: BLE001
        print("goto err", e)
    print("FINAL URL", page.url, "TITLE", page.title())
    for _ in range(3):
        page.mouse.wheel(0, 5000)
        page.wait_for_timeout(3000)
    html = page.content()
    print(
        "html len",
        len(html),
        "catalog_product_id in html",
        html.count("catalog_product_id"),
        "__NEXT_DATA__" in html,
        "product links",
        html.count("/catalog/products/"),
    )
    browser.close()
