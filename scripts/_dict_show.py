# -*- coding: utf-8 -*-
"""打印词表里每个特性的同义词。用法：python scripts/_dict_show.py [维度名]"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
d = json.loads((ROOT / "algo" / "data" / "aspect_dict.json").read_text(encoding="utf-8"))
want = sys.argv[1] if len(sys.argv) > 1 else ""
for dim in d["dimensions"]:
    if want and want not in dim["name"]:
        continue
    print("## %s (%.2f)" % (dim["name"], dim.get("weight", 0)))
    for f in dim["features"]:
        print("   %-14s %-10s %s" % (f["code"], f["name"], "/".join(f["synonyms"])))
