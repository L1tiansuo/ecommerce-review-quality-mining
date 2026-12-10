# -*- coding: utf-8 -*-
"""裁掉插图四周的纯白边，使同样的插入宽度下图形更大、字号更清晰。

注意：figs_v2.py 重新生成图片后需要再跑一次本脚本。
"""
import os

from PIL import Image, ImageChops

FIG = os.path.dirname(os.path.abspath(__file__))
PAD = 24
TARGETS = ["v2_dfd.png", "v2_er.png", "v2_usecase.png"]


def trim(path):
    im = Image.open(path).convert("RGB")
    bg = Image.new("RGB", im.size, (255, 255, 255))
    box = ImageChops.difference(im, bg).getbbox()
    if not box:
        return None
    l, t, r, b = box
    l = max(0, l - PAD)
    t = max(0, t - PAD)
    r = min(im.size[0], r + PAD)
    b = min(im.size[1], b + PAD)
    out = im.crop((l, t, r, b))
    out.save(path)
    return im.size, out.size


if __name__ == "__main__":
    for name in TARGETS:
        p = os.path.join(FIG, name)
        res = trim(p)
        print(name, res)
