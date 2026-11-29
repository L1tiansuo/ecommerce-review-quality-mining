# -*- coding: utf-8 -*-
"""统计 MULTI 预警里各条规则的出现次数（按级别）。"""
import json
import subprocess
from collections import Counter

DK = r"D:\Develop\Tools\Docker\resources\bin\docker.exe"


def query(sql):
    p = subprocess.run([DK, "exec", "-i", "quality-review-mysql-1", "sh", "-lc",
                        'mysql -uroot -p"$MYSQL_ROOT_PASSWORD" qr -N'],
                       input=sql.encode("utf-8"), capture_output=True)
    return p.stdout.decode("utf-8", "replace")


def main():
    rows = query("SELECT level, message FROM alert;")
    hits = {3: Counter(), 2: Counter(), 1: Counter()}
    for line in rows.splitlines():
        if not line.strip():
            continue
        lvl, msg = line.split("\t", 1)
        try:
            arr = json.loads(msg)
        except Exception:
            hits[int(lvl)]["<unparsed>"] += 1
            continue
        for h in arr:
            code = h.get("rule") or h.get("code") or h.get("rule_code")
            hits[int(lvl)][code] += 1
    for lvl in (3, 2, 1):
        print(lvl, dict(hits[lvl]))


if __name__ == "__main__":
    main()
