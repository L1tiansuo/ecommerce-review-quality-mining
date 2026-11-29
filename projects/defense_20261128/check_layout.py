# -*- coding: utf-8 -*-
"""版面自检：解析 svg_output/*.svg，检查文字与文字是否重叠、是否越出安全区。

用法：python check_layout.py [svg 目录]
输出：每页的问题清单；无问题则打印 OK。
"""
import glob
import os
import sys
from xml.etree import ElementTree as ET

from PIL import ImageFont

FONTS = {
    "hei": (r"C:\Windows\Fonts\simhei.ttf", 0),
    "song": (r"C:\Windows\Fonts\simsun.ttc", 0),
    "serif": (r"C:\Windows\Fonts\cambria.ttc", 0),
}
_cache = {}
NS = "{http://www.w3.org/2000/svg}"


def font(size, family):
    key = ("hei" if "SimHei" in family else "serif" if "Cambria" in family else "song", int(size))
    if key not in _cache:
        path, idx = FONTS[key[0]]
        _cache[key] = ImageFont.truetype(path, key[1], index=idx)
    return _cache[key]


def node_lines(node):
    """返回 [(text, x, baseline_y)]，把 tspan 的相对 dy 累加成绝对基线。"""
    size = float(node.get("font-size", 22))
    family = node.get("font-family", "")
    anchor = node.get("text-anchor", "start")
    x = float(node.get("x", 0))
    y = float(node.get("y", 0))
    out = []
    head = node.text or ""
    out.append((head, x, y, size, family, anchor))
    dy = 0.0
    for sp in node:
        if sp.tag == NS + "tspan":
            dy += float(sp.get("dy", 0) or 0)
            sx = float(sp.get("x", x) or x)
            out.append((sp.text or "", sx, y + dy, size, family, anchor))
    return out


def bbox(text, x, baseline, size, family, anchor):
    w = font(size, family).getlength(text)
    if anchor == "end":
        x0 = x - w
    elif anchor == "middle":
        x0 = x - w / 2
    else:
        x0 = x
    return (x0, baseline - 0.80 * size, x0 + w, baseline + 0.20 * size)


def inter(a, b):
    w = min(a[2], b[2]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[1], b[1])
    return w * h if w > 0 and h > 0 else 0.0


def check(path):
    root = ET.parse(path).getroot()
    items = []
    for node in root.iter(NS + "text"):
        for text, x, y, size, family, anchor in node_lines(node):
            if not text.strip():
                continue
            items.append((text, bbox(text, x, y, size, family, anchor)))
    issues = []
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            a, b = items[i][1], items[j][1]
            area = inter(a, b)
            if area <= 0:
                continue
            small = min((a[2] - a[0]) * (a[3] - a[1]), (b[2] - b[0]) * (b[3] - b[1]))
            if small and area / small > 0.20:
                issues.append("文字重叠 %.0f%%：%s ／ %s" % (
                    100 * area / small, items[i][0][:14], items[j][0][:14]))
    for text, bb in items:
        if bb[2] > 1214 or bb[0] < 66:
            issues.append("越出边距：%s（x %.0f—%.0f）" % (text[:14], bb[0], bb[2]))
    return issues


def main():
    folder = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "svg_output")
    bad = 0
    for path in sorted(glob.glob(os.path.join(folder, "*.svg"))):
        issues = check(path)
        if issues:
            bad += 1
            print("[%s]" % os.path.basename(path))
            for i in issues:
                print("   " + i)
    print("检查 %d 个文件，%d 个有问题" % (len(glob.glob(os.path.join(folder, "*.svg"))), bad))


if __name__ == "__main__":
    main()
