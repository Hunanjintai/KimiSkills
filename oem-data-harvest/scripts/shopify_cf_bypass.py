# -*- coding: utf-8 -*-
"""part-book.com Shopify products.json via Playwright (bypass CF)."""
import json, re, time, sys
from playwright.sync_api import sync_playwright

BASE = 'https://www.part-book.com'
OUT = '/home/ubuntu/scrape/partbook/partbook_products.jsonl'
LOG = print

KW = re.compile(r'(?i)bushing|bush\b|sleeve|thrust washer|plain bearing|\bbearing\b')
BRANDS = ['SANY','Sany','XCMG','Zoomlion','LIUGONG','Liugong','SDLG','Shantui','Yuchai','Weichai',
          'Caterpillar','CAT','Komatsu','Hitachi','Volvo','Doosan','Hyundai','Kobelco','JCB',
          'Liebherr','Terex','Konecranes','Kalmar','Cummins','Perkins','Deutz','Yanmar',
          'John Deere','Case','New Holland','Massey Ferguson','Kubota','Foton','Lovol','Sinotruk','Howo']

def find_brand(t):
    for b in BRANDS:
        if re.search(r'\b'+re.escape(b)+r'\b', t):
            return {'CAT':'Caterpillar','Sany':'SANY','Liugong':'LIUGONG'}.get(b, b)
    return ''

def oems_from(t):
    out = []
    # OEM after "OEM" keyword
    for m in re.finditer(r'(?i)OEM[: ]+([A-Z0-9][A-Z0-9\-\.]{3,25})', t):
        out.append(m.group(1).upper().rstrip('.,'))
    # standalone part-number-like tokens
    for m in re.finditer(r'(?<![A-Za-z0-9])([A-Z]{1,5}\d{4,}[A-Z0-9]*|\d{6,}[A-Z]{0,3}|\d{3}-\d{2}-\d{4,6})(?![A-Za-z0-9])', t):
        out.append(m.group(1).upper())
    seen=[]
    for o in out:
        if o not in seen and not re.fullmatch(r'0\d{2}IN', o):
            seen.append(o)
    return seen

def main():
    import os
    os.makedirs('/home/ubuntu/scrape/partbook', exist_ok=True)
    n_saved = 0
    with sync_playwright() as p:
        b = p.chromium.launch(headless=True, args=['--no-sandbox','--disable-blink-features=AutomationControlled'])
        ctx = b.new_context(user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
                            viewport={'width':1366,'height':768}, locale='en-US')
        pg = ctx.new_page()
        # warm-up: pass CF challenge on homepage
        r = pg.goto(BASE + '/', timeout=90000, wait_until='domcontentloaded')
        for _ in range(10):
            pg.wait_for_timeout(5000)
            ti = pg.title().lower()
            if 'verifying' not in ti and 'moment' not in ti:
                break
        LOG('warmup title:', pg.title()[:60])
        with open(OUT, 'a', encoding='utf-8') as f:
            for page_no in range(1, 5):
                url = f'{BASE}/products.json?limit=250&page={page_no}'
                try:
                    resp = ctx.request.get(url, timeout=60000)
                    if resp.status != 200:
                        LOG(f'page {page_no} HTTP {resp.status}')
                        if resp.status in (401,403):
                            # re-warm
                            pg.goto(BASE + '/', timeout=60000, wait_until='domcontentloaded')
                            pg.wait_for_timeout(12000)
                            continue
                        break
                    data = resp.json()
                except Exception as e:
                    LOG(f'page {page_no} ERR {str(e)[:120]}')
                    break
                prods = data.get('products', [])
                LOG(f'page {page_no}: {len(prods)} products')
                if not prods:
                    break
                for pr in prods:
                    title = pr.get('title','')
                    if not KW.search(title):
                        continue
                    brand = find_brand(title)
                    oems = oems_from(title)
                    if not oems:
                        continue
                    price = ''
                    if pr.get('variants'):
                        price = pr['variants'][0].get('price','')
                    img = pr['images'][0]['src'] if pr.get('images') else ''
                    f.write(json.dumps({
                        'oems': oems, 'brand': brand, 'title': title,
                        'price': price, 'image': img,
                        'source_url': BASE + '/products/' + pr.get('handle',''),
                        'industry': 'construction', 'source_site': 'part-book.com (Shopify, 待核-中国B2B)',
                    }, ensure_ascii=False) + '\n')
                    n_saved += 1
                pg.wait_for_timeout(1500)
        b.close()
    LOG('PARTBOOK_DONE saved:', n_saved)

if __name__ == '__main__':
    main()
