# -*- coding: utf-8 -*-
"""8 周精简版（V2.0）装配脚本：复用 build_srs 的排版助手，只替换正文。"""
import os

from docx import Document
from docx.enum.section import WD_SECTION

import build_srs as B
import content_v2_1
import content_v2_2
import content_v2_3


def build():
    doc = Document()
    B.CHAPTER_BREAK = False
    B.setup_styles(doc)
    B.setup_toc_styles(doc)
    h1pf = doc.styles["Heading 1"].paragraph_format
    h1pf.space_before = B.Pt(26)
    h1pf.space_after = B.Pt(14)

    s0 = doc.sections[0]
    B.setup_section(s0, header_text=None, page_field=False)
    B.cover(doc)

    s1 = doc.add_section(WD_SECTION.NEW_PAGE)
    B.setup_section(s1, header_text=B.HDR, page_field=True, fmt="lowerRoman", start=1)
    B.toc_page(doc)

    s2 = doc.add_section(WD_SECTION.NEW_PAGE)
    B.setup_section(s2, header_text=B.HDR, page_field=True, fmt="decimal", start=1)
    state = {"h1": 0}
    for mod in (content_v2_1, content_v2_2, content_v2_3):
        B.render_blocks(doc, mod.BLOCKS, state)

    cp = doc.core_properties
    cp.title = "电商商品评论数据挖掘与产品质量管理系统 软件需求分析规格说明书"
    cp.subject = "软件工程课程设计"
    cp.author = "项目组"
    cp.comments = "需求规格说明书 V2.0（8 周精简版）"
    cp.version = "V2.0"

    doc.save(B.OUT)
    return B.OUT, state["h1"]


if __name__ == "__main__":
    path, n = build()
    print("saved", path)
    print("h1 count", n)
    print("size", os.path.getsize(path))
