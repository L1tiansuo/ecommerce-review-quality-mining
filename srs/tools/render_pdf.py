# -*- coding: utf-8 -*-
"""把 PDF 的指定页渲染成 PNG，便于目检排版。

用法: python render_pdf.py <pdf路径> <页码...>
"""
import os
import sys

import pymupdf

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pages")


def main(pdf, pages, dpi=105):
    os.makedirs(OUT, exist_ok=True)
    doc = pymupdf.open(pdf)
    print("total pages", doc.page_count)
    for pno in pages:
        if pno < 1 or pno > doc.page_count:
            continue
        pix = doc[pno - 1].get_pixmap(dpi=dpi)
        path = os.path.join(OUT, "p%02d.png" % pno)
        pix.save(path)
        print("saved", path, pix.width, pix.height)


if __name__ == "__main__":
    pdf = sys.argv[1]
    nums = [int(x) for x in sys.argv[2:]] or [1]
    main(pdf, nums)
