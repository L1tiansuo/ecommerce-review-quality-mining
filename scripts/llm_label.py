# -*- coding: utf-8 -*-
"""用大模型给评论打方面弱标签（silver labels），写 JSONL，支持断点续跑。

用法：
  set DEEPSEEK_API_KEY=sk-xxx
  python scripts/llm_label.py --n 5 --smoke
  python scripts/llm_label.py --n 3000 --workers 6
"""
import argparse
import json
import os
import random
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "algo"))

DICT = json.loads((ROOT / "algo" / "data" / "aspect_dict.json").read_text(encoding="utf-8"))
OUT = ROOT / "data" / "eval" / "llm_labels.jsonl"
URL = "https://api.deepseek.com/chat/completions"
MODEL = "deepseek-chat"

LINES = []
for d in DICT["dimensions"]:
    for f in d["features"]:
        LINES.append("%s | %s / %s | %s" % (f["code"], f["name"], d["name"], "、".join(f.get("synonyms", [])[:6])))
SPEC = "\n".join(LINES)

SYSTEM = """你是电商评论标注员。给定一条中文商品评论，找出它明确评价了哪些质量特性，并判断每个特性的态度。

可用特性（必须严格使用左边的英文码，不许自创）：
%s

规则：
1. 只标评论里**明确针对该特性**表达态度的地方；只是出现相关名词、没有褒贬，极性是 neu。
2. 一条评论通常只涉及 0–3 个特性，不要为了凑数而标。
3. 完全看不出评价了哪个特性，就返回空数组。
4. polarity 只能是 pos / neg / neu 三者之一。

只返回 JSON，格式：{"aspects":[{"feature":"battery","polarity":"pos"}]}""" % SPEC

_lock = threading.Lock()


def call(text, key, tries=3):
    body = {
        "model": MODEL,
        "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": text}],
        "temperature": 0,
        "response_format": {"type": "json_object"},
        "max_tokens": 200,
    }
    for i in range(tries):
        try:
            r = requests.post(URL, headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"},
                              json=body, timeout=60)
            if r.status_code == 200:
                return json.loads(r.json()["choices"][0]["message"]["content"])
            if r.status_code in (429, 500, 502, 503):
                time.sleep(2 * (i + 1))
                continue
            raise RuntimeError("HTTP %d %s" % (r.status_code, r.text[:200]))
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(2 * (i + 1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=3000)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--smoke", action="store_true")
    a = ap.parse_args()

    key = os.environ.get("DEEPSEEK_API_KEY", "").strip()
    if not key:
        sys.exit("未设置 DEEPSEEK_API_KEY")

    df = pd.read_csv(ROOT / "data/seed/reviews.csv", dtype={"product_id": str})
    df = df[df["content_raw"].astype(str).str.len().between(10, 160)]
    gold_texts = {json.loads(l)["text"] for l in open(ROOT / "data/eval/aspects.jsonl", encoding="utf-8")}
    df = df[~df["content_raw"].astype(str).isin(gold_texts)]
    df = df.sample(n=min(a.n, len(df)), random_state=7).reset_index(drop=True)
    df["rid"] = ["S%06d" % i for i in range(len(df))]
    print("待标 %d 条" % len(df))

    done = set()
    if OUT.exists():
        for l in open(OUT, encoding="utf-8"):
            try:
                done.add(json.loads(l)["review_id"])
            except Exception:
                pass
        print("断点续跑，已完成 %d" % len(done))

    todo = [(r.rid, str(r.content_raw)) for r in df.itertuples() if r.rid not in done]
    if a.smoke:
        todo = todo[:5]

    ok = fail = 0
    with open(OUT, "a", encoding="utf-8") as fh, ThreadPoolExecutor(max_workers=a.workers) as ex:
        futs = {ex.submit(call, t, key): rid for rid, t in todo}
        for i, fu in enumerate(as_completed(futs), 1):
            rid = futs[fu]
            try:
                res = fu.result()
                aspects = []
                for x in res.get("aspects", []):
                    c = str(x.get("feature", "")).strip()
                    if c and x.get("polarity") in ("pos", "neg", "neu"):
                        aspects.append({"feature": c, "polarity": x["polarity"]})
                with _lock:
                    fh.write(json.dumps({"review_id": rid, "aspects": aspects}, ensure_ascii=False) + "\n")
                    fh.flush()
                ok += 1
                if a.smoke:
                    print(" ", rid, aspects)
            except Exception as e:
                fail += 1
                print("FAIL", rid, str(e)[:120])
            if i % 100 == 0:
                print("进度 %d/%d  ok=%d fail=%d" % (i, len(todo), ok, fail))
    print("完成 ok=%d fail=%d → %s" % (ok, fail, OUT))


if __name__ == "__main__":
    main()

