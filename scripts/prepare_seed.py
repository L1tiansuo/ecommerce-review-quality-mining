# -*- coding: utf-8 -*-
"""把 data/seed.zip 解到 data/seed/。

仓库里只提交 seed.zip（约 11 MB），不提交解出来的 69 MB 明细。
`docker compose up` 依赖 data/seed/ 下的文件，所以 clone 后先跑这一步。

    python scripts/prepare_seed.py            # 解压（已存在则跳过，--force 覆盖）
    python scripts/prepare_seed.py --check    # 只检查，不写盘
"""
import argparse
import os
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEED = os.path.join(ROOT, "data", "seed")
ZIP = os.path.join(ROOT, "data", "seed.zip")

# 缺任何一个，compose 起 mysql 时会挂不上初始化脚本，或后端导入无数据
REQUIRED = ["reviews.csv", "products.csv", "indices.jsonl", "analysis.jsonl",
            "category_dim_avg.sql", "scenarios.json"]


def missing():
    return [f for f in REQUIRED if not os.path.exists(os.path.join(SEED, f))]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="已有文件也重新解压")
    ap.add_argument("--check", action="store_true", help="只检查，不解压")
    a = ap.parse_args()

    miss = missing()
    if a.check:
        if miss:
            print("缺少：" + "、".join(miss))
            print("请先运行 python scripts/prepare_seed.py")
            return 1
        print("数据齐备：%s" % SEED)
        return 0

    if not miss and not a.force:
        print("数据已就绪，跳过解压（需要覆盖请加 --force）：%s" % SEED)
        return 0

    if not os.path.exists(ZIP):
        print("找不到 %s" % ZIP)
        print("可从仓库 Release 或 dist/seed.zip 取回后放到 data/seed.zip")
        return 1

    os.makedirs(SEED, exist_ok=True)
    with zipfile.ZipFile(ZIP) as z:
        names = z.namelist()
        z.extractall(SEED)
    print("解压 %d 个文件到 %s" % (len(names), SEED))

    miss = missing()
    if miss:
        print("解压后仍缺少：" + "、".join(miss))
        return 1
    for f in REQUIRED:
        p = os.path.join(SEED, f)
        print("  %-24s %8.1f MB" % (f, os.path.getsize(p) / 1048576))
    print("就绪，可以 docker compose up -d")
    return 0


if __name__ == "__main__":
    sys.exit(main())
