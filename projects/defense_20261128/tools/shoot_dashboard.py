"""驾驶舱实机截图（Playwright + 本机 Edge，headless）。

用法：
    python shoot_dashboard.py            # 全页截图 -> images/dashboard-live.png
    python shoot_dashboard.py --clip     # 同时输出只含主内容的裁切图

依赖：pip install playwright（不需下载浏览器，使用 channel="msedge"）
前置：docker compose up -d，http://localhost:8080 可访问。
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


def login_token(user: str = "admin", pwd: str = "QrDemo2026!", captcha: str = "2026") -> str:
    req = urllib.request.Request(
        f"{BASE}/api/v1/auth/login",
        data=json.dumps({"username": user, "password": pwd, "captcha": captcha}).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.load(resp)["data"]["token"]


def shoot(path_name: str, viewport: tuple[int, int] = (1440, 1000), dsf: int = 2,
          wait_ms: int = 2500) -> pathlib.Path:
    token = login_token()
    out = IMAGES / path_name
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)
        page = browser.new_page(viewport={"width": viewport[0], "height": viewport[1]},
                                device_scale_factor=dsf)
        page.goto(f"{BASE}/login", wait_until="domcontentloaded")
        page.evaluate(
            """t => {localStorage.setItem('qr-token', t);
                     localStorage.setItem('qr-role', 'ADMIN');
                     localStorage.setItem('qr-user', 'admin');}""",
            token,
        )
        page.goto(f"{BASE}/dashboard", wait_until="networkidle")
        page.wait_for_timeout(wait_ms)  # 等 echarts 入场动画结束
        page.screenshot(path=str(out), full_page=True)
        browser.close()
    print(f"写成 {out}  ({out.stat().st_size // 1024} KB)")
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--clip", action="store_true")
    ap.add_argument("--name", default="dashboard-live.png")
    args = ap.parse_args()

    run = shoot(args.name)
    if args.clip:
        from PIL import Image

        im = Image.open(run)
        print("原始尺寸", im.size)
        # 去掉左侧导航与顶部空白，只留内容区（1440 逻辑宽 -> dsf 倍）
        im.crop((240 * 2, 0, im.width, im.height)).save(IMAGES / "dashboard-live-clip.png")
        print("裁切写成 images/dashboard-live-clip.png")


if __name__ == "__main__":
    main()
