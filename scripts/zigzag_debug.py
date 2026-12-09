"""지그재그 robots.txt 확인 (12/09)."""

import httpx

from tools.scout import client, robots_allows

r = httpx.get("https://zigzag.kr/robots.txt")
print(r.text)
with client() as c:
    for u in ("https://zigzag.kr/search?keyword=x", "https://zigzag.kr/catalog/products/123"):
        print("ALLOWS", u, robots_allows(c, u))
