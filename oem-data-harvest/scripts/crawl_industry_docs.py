# -*- coding: utf-8 -*-
# 全行业技术文档收割（质量优先版）：森林→农机+工程机械并行→矿山
# 质量校验：%PDF头 + 最小体积 + 文字层(/Font) + md5去重；索引含行业/品牌/大小/md5
import os, re, json, time, random, hashlib, subprocess, sys
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import urllib3
urllib3.disable_warnings()

UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'}
KW = re.compile(r'pdf|brochure|catalog|manual|technical|spec|harvester|forwarder|head|parts|service|loader|crane|tractor|excavator|dozer|combine|truck|crusher|screen|drill|sprayer|planter|baler|mower', re.I)

INDUSTRIES = {
    'agriculture': [
        'https://www.deere.com/en/tractors/', 'https://www.caseih.com/',
        'https://www.newholland.com/', 'https://www.masseyferguson.com/',
        'https://www.fendt.com/', 'https://www.claas.com/',
        'https://www.valtra.com/', 'https://www.kubota.com/',
        'https://www.mtz.by/', 'https://www.rostselmash.com/',
        'https://www.gomselmash.by/', 'https://www.krone.de/',
        'https://www.kuhn.com/', 'https://www.horsch.com/',
        'https://www.amazone.net/', 'https://www.lemken.com/',
    ],
    'construction': [
        'https://www.cat.com/', 'https://www.komatsu.com/',
        'https://www.hitachicm.com/', 'https://www.volvoce.com/',
        'https://www.hyundai-ce.com/', 'https://www.kobelcocm.com/',
        'https://www.sanyglobal.com/', 'https://www.xcmg.com/',
        'https://www.liugong.com/', 'https://www.bell.co.za/',
        'https://www.jcb.com/', 'https://www.bobcat.com/',
        'https://www.casece.com/', 'https://www.develon.com/',
    ],
    'mining': [
        'https://www.belaz.by/', 'https://www.metso.com/',
        'https://www.sandvik.com/', 'https://www.epiroc.com/',
        'https://www.normet.com/', 'https://www.terex.com/',
        'https://www.mccloskeyinternational.com/', 'https://www.kleemann.com/',
    ],
}

def crawl_industry(name, seeds):
    OUT = os.path.expanduser(f'~/exchange/{name}_docs')
    os.makedirs(OUT, exist_ok=True)
    idx_path = os.path.join(OUT, 'index.jsonl')
    done, md5s = set(), set()
    if os.path.exists(idx_path):
        for line in open(idx_path, encoding='utf-8'):
            try:
                r = json.loads(line)
                done.add(r['url'])
                md5s.add(r.get('md5', ''))
            except Exception:
                pass
    sess = requests.Session()
    sess.headers.update(UA)
    n_pdf = len(done)
    with open(idx_path, 'a', encoding='utf-8') as fi:
        for seed in seeds:
            if n_pdf >= 350:
                break
            dom = urlparse(seed).netloc.replace('www.', '')
            ddir = os.path.join(OUT, dom)
            os.makedirs(ddir, exist_ok=True)
            seen_pages, pdf_links, queue = set(), set(), [seed]
            print('SITE', name, dom, flush=True)
            while queue and len(seen_pages) < 40 and len(pdf_links) < 60:
                u = queue.pop(0)
                if u in seen_pages:
                    continue
                seen_pages.add(u)
                try:
                    r = sess.get(u, timeout=20, verify=False)
                    if r.status_code != 200 or 'html' not in (r.headers.get('Content-Type') or ''):
                        continue
                except Exception:
                    continue
                soup = BeautifulSoup(r.text, 'html.parser')
                for a in soup.find_all('a', href=True):
                    h = urljoin(u, a['href']).split('#')[0]
                    txt = (a.get_text(' ', strip=True) or '') + ' ' + h
                    if h.lower().endswith('.pdf'):
                        if KW.search(txt):
                            pdf_links.add(h)
                    elif KW.search(txt):
                        p = urlparse(h)
                        if dom in p.netloc and p.scheme.startswith('http') and not re.search(r'\.(jpg|png|css|js|zip)$', h):
                            if h not in seen_pages and len(queue) < 60:
                                queue.append(h)
                time.sleep(random.uniform(1.0, 2.0))
            print('  pages', len(seen_pages), 'pdf candidates', len(pdf_links), flush=True)
            for pdf in sorted(pdf_links):
                if n_pdf >= 350 or pdf in done:
                    continue
                try:
                    r = sess.get(pdf, timeout=60, verify=False, stream=True)
                    if r.status_code != 200:
                        continue
                    data = b''
                    for chunk in r.iter_content(131072):
                        data += chunk
                        if len(data) > 25 * 1048576:
                            break
                    # 质量三重校验
                    if not data.startswith(b'%PDF') or len(data) < 30000 or b'/Font' not in data:
                        print('  REJECT', pdf[-60:], flush=True)
                        continue
                    md5 = hashlib.md5(data).hexdigest()
                    if md5 in md5s:
                        continue
                    fn = re.sub(r'[^\w.-]', '_', os.path.basename(urlparse(pdf).path)) or 'doc.pdf'
                    open(os.path.join(ddir, fn), 'wb').write(data)
                    fi.write(json.dumps({'url': pdf, 'file': os.path.join(dom, fn), 'bytes': len(data),
                                         'md5': md5, 'industry': name, 'site': dom}, ensure_ascii=False) + '\n')
                    fi.flush()
                    done.add(pdf)
                    md5s.add(md5)
                    n_pdf += 1
                    print('  PDF', fn, len(data)//1024, 'KB', flush=True)
                    time.sleep(random.uniform(1.5, 3.0))
                except Exception as e:
                    print('  pdf err', str(e)[:60], flush=True)
    print(f'{name.upper()}_DONE total pdfs: {n_pdf}', flush=True)

if __name__ == '__main__':
    name = sys.argv[1]
    crawl_industry(name, INDUSTRIES[name])
