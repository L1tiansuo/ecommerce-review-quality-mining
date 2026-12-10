# -*- coding: utf-8 -*-
"""8 周精简版（V2.1）装配脚本：复用 build_srs 的排版助手，只替换正文。

版式按《软件工程》大作业说明书模板：封面 → 摘要 → 修订记录 → 目录 → 正文 → 参考文献 → 附录。
"""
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

    s0 = doc.sections[0]
    B.setup_section(s0, header_text=None, page_field=False)
    B.cover(doc)

    s1 = doc.add_section(WD_SECTION.NEW_PAGE)
    B.setup_section(s1, header_text=B.HDR, page_field=True, fmt="upperRoman", start=1)
    B.abstract_page(doc)
    doc.add_page_break()
    B.revision_page(doc)
    doc.add_page_break()
    B.toc_page(doc)

    s2 = doc.add_section(WD_SECTION.NEW_PAGE)
    B.setup_section(s2, header_text=B.HDR, page_field=True, fmt="decimal", start=1)
    state = {"h1": 0}
    for mod in (content_v2_1, content_v2_2, content_v2_3):
        B.render_blocks(doc, mod.BLOCKS, state)

    cp = doc.core_properties
    cp.title = "电商商品评论数据挖掘与产品质量管理系统 软件需求规格说明书"
    cp.subject = "《软件工程》大作业说明书"
    cp.author = "项目组"
    cp.comments = "需求规格说明书 V2.1（按大作业说明书模板排版）"
    cp.version = "V2.1"

    doc.save(B.OUT)
    return B.OUT, state["h1"]


if __name__ == "__main__":
    path, n = build()
    print("saved", path)
    print("h1 count", n)
    print("size", os.path.getsize(path))
