"""按路由重拍三张界面原图（数据补齐预计算后，数字已变）。

用法：
    python shoot_screens.py            # 三页全页截图，写入 images/_raw_*.png
    python shoot_screens.py --only alerts

依赖：pip install playwright；本机 Edge；docker compose up -d。
"""
from __future__ import annotations

import argparse
import json
import pathlib
import urllib.request

from playwright.sync_api import sync_playwright

BASE = "http://localhost:8080"
HERE = pathlib.Path(__file__).resolve().parent
IMAGES = HERE.parent / "images"

PAGES = {
    "dashboard": ("/dashboard", (1440, 1000)),
    "alerts": ("/alerts", (1440, 1000)),
    "profile": ("/product/900000001", (1440, 1100)),
}


def login_token(user: str = "admin", pwd: str = "QrDemo2026!", captcha: str = "2026") -> str:
    req = urllib.request.Request(
        f"{BASE}/api/v1/auth/login",
        data=json.dumps({"username": user, "password": pwd, "captcha": captcha}).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.load(resp)["data"]["token"]


def shoot(key: str, wait_ms: int = 2800) -> pathlib.Path:
    path, viewport = PAGES[key]
    token = login_token()
    out = IMAGES / ("_raw_%s.png" % key)
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)
        page = browser.new_page(viewport={"width": viewport[0], "height": viewport[1]},
                                device_scale_factor=2)
        page.goto(f"{BASE}/login", wait_until="domcontentloaded")
        page.evaluate(
            """t => {localStorage.setItem('qr-token', t);
                     localStorage.setItem('qr-role', 'ADMIN');
                     localStorage.setItem('qr-user', 'admin');}""",
            token,
        )
        page.goto(BASE + path, wait_until="networkidle")
        page.wait_for_timeout(wait_ms)
        page.screenshot(path=str(out), full_page=True)
        browser.close()
    print("%-10s -> %s (%d KB)" % (key, out.name, out.stat().st_size // 1024))
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    args = ap.parse_args()
    keys = [args.only] if args.only else list(PAGES)
    for k in keys:
        shoot(k)


if __name__ == "__main__":
    main()
