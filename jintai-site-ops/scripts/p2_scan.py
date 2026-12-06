# -*- coding: utf-8 -*-
"""P2 删除方案：重复媒体 + 垃圾文件，全站 HTML 引用扫描（只读，不删文件）"""
import os, re, hashlib, json, glob

ROOT = r"C:\site\public"
MEDIA_EXT = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".pdf", ".mp4", ".svg"}

# 1. 重建重复映射
hashes = {}
dups = []  # (dup_path, canonical_path, size)
for dirpath, dirs, files in os.walk(ROOT):
    for fn in files:
        ext = os.path.splitext(fn)[1].lower()
        if ext not in MEDIA_EXT:
            continue
        fp = os.path.join(dirpath, fn)
        try:
            with open(fp, "rb") as f:
                h = hashlib.md5(f.read()).hexdigest()
            sz = os.path.getsize(fp)
        except OSError:
            continue
        if h in hashes:
            dups.append({"dup": fp, "canonical": hashes[h], "size": sz})
        else:
            hashes[h] = fp

# 2. 垃圾文件名列表
junk = []
for pat in ("*`*", "*$*", "*[*"):
    junk += glob.glob(os.path.join(ROOT, "**", pat), recursive=True)
junk = sorted(set(junk))
junk = [{"path": j, "size": os.path.getsize(j)} for j in junk]

def webpath(fp):
    return "/" + os.path.relpath(fp, ROOT).replace(os.sep, "/")

# 3. 全站 HTML 引用扫描：对每个候选同时查「绝对路径」与「basename」
targets = {}
for d in dups:
    targets[webpath(d["dup"])] = {"kind": "dup", "basename": os.path.basename(d["dup"]),
                                  "abs_refs": 0, "base_refs": 0}
for j in junk:
    targets[webpath(j["path"])] = {"kind": "junk", "basename": os.path.basename(j["path"]),
                                   "abs_refs": 0, "base_refs": 0}

html_files = []
for dirpath, dirs, files in os.walk(ROOT):
    for fn in files:
        if fn.endswith(".html"):
            html_files.append(os.path.join(dirpath, fn))

needles_abs = list(targets.keys())
base_to_wps = {}
for wp, t in targets.items():
    base_to_wps.setdefault(t["basename"], []).append(wp)

for fp in html_files:
    try:
        text = open(fp, encoding="utf-8", errors="ignore").read()
    except OSError:
        continue
    for wp in needles_abs:
        if wp in text:
            targets[wp]["abs_refs"] += 1
    for bn, wps in base_to_wps.items():
        if bn in text:
            for wp in wps:
                targets[wp]["base_refs"] += 1

# 4. 汇总方案
plan = {"dups": [], "junk": [], "html_scanned": len(html_files)}
for d in dups:
    wp = webpath(d["dup"])
    t = targets[wp]
    plan["dups"].append({**d, "webpath": wp, "abs_refs": t["abs_refs"], "base_refs": t["base_refs"]})
for j in junk:
    wp = webpath(j["path"])
    t = targets[wp]
    plan["junk"].append({**j, "webpath": wp, "abs_refs": t["abs_refs"], "base_refs": t["base_refs"]})

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "p2_plan.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump(plan, f, ensure_ascii=False, indent=1)

dup_del = sum(1 for d in plan["dups"] if d["abs_refs"] == 0)
dup_rw = sum(1 for d in plan["dups"] if d["abs_refs"] > 0)
junk_ok = sum(1 for j in plan["junk"] if j["abs_refs"] == 0 and j["base_refs"] == 0)
print(f"HTML 扫描: {len(html_files)}")
print(f"重复文件 {len(plan['dups'])}: 无引用可删 {dup_del}, 有引用需重写 {dup_rw}")
print(f"垃圾文件 {len(plan['junk'])}: 零引用可删 {junk_ok}")
for d in plan["dups"]:
    if d["abs_refs"] > 0:
        print("  需重写:", d["webpath"], d["abs_refs"], "->", webpath(d["canonical"]))
for j in plan["junk"]:
    if j["abs_refs"] > 0 or j["base_refs"] > 0:
        print("  垃圾但有引用:", j["webpath"], j["abs_refs"], j["base_refs"])
print("plan ->", out)
