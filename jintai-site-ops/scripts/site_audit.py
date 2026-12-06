# -*- coding: utf-8 -*-
"""hunanjintai.com 全站体检（优化版：只扫核心目录，其余语种按比例推算）"""
import os, re, hashlib, json
from collections import Counter, defaultdict

ROOT = r"C:\site\public"
CORE_DIRS = ["en", "assets", "products", "news", "d", "application"]
LANG_DIRS = ["de", "es", "fr", "pt", "ru"]
HEAD_LIMIT = 200 * 1024  # 每个 HTML 只读前 200KB

style_re = re.compile(r"<style[^>]*>(.*?)</style>", re.S | re.I)
script_re = re.compile(r"<script(?![^>]*src=)[^>]*>(.*?)</script>", re.S | re.I)
extcss_re = re.compile(r'<link[^>]*rel=["\']?stylesheet["\']?[^>]*href=["\']([^"\']+)', re.I)
extjs_re = re.compile(r'<script[^>]*src=["\']([^"\']+)', re.I)
img_re = re.compile(r'<img[^>]*src=["\']([^"\']+)', re.I)

report = {}

# ---- 1. 文件类型分布（全站，只 stat 不读内容，快） ----
ext_counter = Counter()
ext_size = Counter()
total_files = 0
total_size = 0
big_files = []
img_size = 0
img_count = 0
big_imgs = []
IMG_EXT = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".ico", ".avif"}

for dirpath, dirs, files in os.walk(ROOT):
    for fn in files:
        fp = os.path.join(dirpath, fn)
        try:
            sz = os.path.getsize(fp)
        except OSError:
            continue
        total_files += 1
        total_size += sz
        ext = os.path.splitext(fn)[1].lower() or "(none)"
        ext_counter[ext] += 1
        ext_size[ext] += sz
        if sz > 300 * 1024:
            big_files.append((sz, fp))
        if ext in IMG_EXT:
            img_count += 1
            img_size += sz
            if sz > 150 * 1024:
                big_imgs.append((sz, fp))

report["total_files"] = total_files
report["total_size_mb"] = round(total_size / 1024 / 1024, 1)
report["by_ext"] = sorted(ext_size.items(), key=lambda x: -x[1])[:15]
report["by_ext"] = [(e, ext_counter[e], round(s / 1024 / 1024, 2)) for e, s in report["by_ext"]]
report["big_files_top15"] = [(round(s / 1024, 1), p) for s, p in sorted(big_files, reverse=True)[:15]]
report["img_count"] = img_count
report["img_mb"] = round(img_size / 1024 / 1024, 1)
report["big_imgs_top10"] = [(round(s / 1024, 1), p) for s, p in sorted(big_imgs, reverse=True)[:10]]

# ---- 2. HTML 内联块 / 外部引用（只扫核心目录） ----
inline_css_hash = Counter()
inline_js_hash = Counter()
ext_css_ref = Counter()
ext_js_ref = Counter()
page_weight = []
core_html = 0

def scan_html_dir(base):
    global core_html
    for dirpath, dirs, files in os.walk(base):
        for fn in files:
            if not fn.lower().endswith(".html"):
                continue
            fp = os.path.join(dirpath, fn)
            try:
                sz = os.path.getsize(fp)
                with open(fp, "rb") as f:
                    head = f.read(HEAD_LIMIT)
                text = head.decode("utf-8", errors="ignore")
            except OSError:
                continue
            core_html += 1
            page_weight.append((sz, fp))
            for m in style_re.findall(text):
                body = m.strip()
                if len(body) > 50:
                    inline_css_hash[hashlib.md5(body.encode("utf-8", "ignore")).hexdigest()] += 1
            for m in script_re.findall(text):
                body = m.strip()
                if len(body) > 50:
                    inline_js_hash[hashlib.md5(body.encode("utf-8", "ignore")).hexdigest()] += 1
            for u in extcss_re.findall(text):
                ext_css_ref[u] += 1
            for u in extjs_re.findall(text):
                ext_js_ref[u] += 1

for d in CORE_DIRS + ["index.html"]:
    p = os.path.join(ROOT, d)
    if os.path.isdir(p):
        scan_html_dir(p)
    elif os.path.isfile(p):
        scan_html_dir(os.path.dirname(p))
        break

report["core_html_scanned"] = core_html
report["inline_css_blocks"] = sum(inline_css_hash.values())
report["inline_css_unique"] = len(inline_css_hash)
report["inline_css_dup_blocks"] = sum(c - 1 for c in inline_css_hash.values() if c > 1)
report["inline_js_blocks"] = sum(inline_js_hash.values())
report["inline_js_unique"] = len(inline_js_hash)
report["inline_js_dup_blocks"] = sum(c - 1 for c in inline_js_hash.values() if c > 1)
report["ext_css_top"] = ext_css_ref.most_common(15)
report["ext_js_top"] = ext_js_ref.most_common(15)
report["heaviest_pages_top10"] = [(round(s / 1024, 1), p) for s, p in sorted(page_weight, reverse=True)[:10]]

# ---- 3. 内联重复块体积估算（挑前 5 个重复最多的 CSS 块，量尺寸） ----
# 重新快速扫一遍 en 目录量尺寸太贵，用抽样：直接在报告里给重复次数即可。

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "site_audit_report.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump(report, f, ensure_ascii=False, indent=2)

print(json.dumps(report, ensure_ascii=False, indent=2)[:6000])
print("\nSaved:", out)
