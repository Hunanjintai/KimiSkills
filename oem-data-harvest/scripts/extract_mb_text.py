# -*- coding: utf-8 -*-
# 从 mybushing 已存HTML全文提取 OEM 号候选（带点格式/纯数字/A件号/OEM#行）
import os, re, json, glob
import html as H

BASE = os.path.expanduser('~/scrape/mybushing')
OUT = os.path.join(BASE, 'oem_text_candidates.jsonl')

PAT_DOTTED = re.compile(r'\b\d{2}\.\d{3}\.\d{2}\.\d{2}\.\d\b')       # BPW 03.112.33.16.0
PAT_OEMH = re.compile(r'OEM#\s*=\s*([0-9A-Z\-/ ]{4,60})', re.I)        # OEM# = 1407700 / ...
PAT_MB = re.compile(r'\bA[\s-]?\d{3}[\s-]?\d{3}[\s-]?\d{2}[\s-]?\d{2}\b')
PAT_DIG = re.compile(r'\b\d{6,10}\b')
BRAND_CTX = re.compile(r'mercedes|actros|axor|atego|benz|scania|bpw|volvo|\bman\b|daf|iveco|renault', re.I)

def clean_html(h):
    h = re.sub(r'(?s)<(script|style).*?</\1>', ' ', h)
    h = re.sub(r'<[^>]+>', ' ', h)
    return re.sub(r'\s+', ' ', H.unescape(h))

seen = set()
n = 0
with open(OUT, 'w', encoding='utf-8') as fo:
    for fp in sorted(glob.glob(os.path.join(BASE, '*.html'))):
        cat = os.path.basename(fp).replace('.html', '')
        text = clean_html(open(fp, encoding='utf-8', errors='replace').read())
        def emit(num, kind, pos):
            global n
            key = (cat, num)
            if key in seen:
                return
            seen.add(key)
            ctx = text[max(0, pos-120):pos+120]
            fo.write(json.dumps({'cat': cat, 'num': num, 'kind': kind, 'ctx': ctx},
                                ensure_ascii=False) + '\n')
            n += 1
        for m in PAT_OEMH.finditer(text):
            emit(m.group(1).strip(), 'oem_hash', m.start())
        for m in PAT_DOTTED.finditer(text):
            emit(m.group(0), 'dotted', m.start())
        for m in PAT_MB.finditer(text):
            emit(m.group(0), 'mb_a', m.start())
        for m in PAT_DIG.finditer(text):
            seg = text[max(0, m.start()-150):m.end()+150]
            if BRAND_CTX.search(seg):
                emit(m.group(0), 'digits', m.start())
print('TOTAL candidates:', n)
# 品牌分布粗统计
rows = [json.loads(l) for l in open(OUT, encoding='utf-8')]
for b in ['mercedes', 'scania', 'bpw']:
    cnt = sum(1 for r in rows if b in r['ctx'].lower())
    print(b, cnt)
for r in rows[:5]:
    print(r['num'], '|', r['ctx'][:120])
