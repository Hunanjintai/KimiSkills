# -*- coding: utf-8 -*-
# sparox 夜间收割：搜索各品牌vtulka -> 产品页全文保存 + OEM候选提取
import asyncio, os, re, json
from playwright.async_api import async_playwright

BASE = os.path.expanduser('~/scrape/sparox')
os.makedirs(BASE + '/products', exist_ok=True)
QUERIES = ['scania vtulka', 'mercedes vtulka', 'scania втулка', 'mercedes втулка',
           'volvo vtulka', 'man vtulka', 'daf vtulka', 'iveco vtulka']
PAT_DIG = re.compile(r'\b\d{6,10}\b')
PAT_DOTTED = re.compile(r'\b\d{2}\.\d{3}\.\d{2}\.\d{2}\.\d\b')

async def grab(page, u, fn):
    try:
        await page.goto(u, timeout=30000, wait_until='domcontentloaded')
        await page.wait_for_timeout(2500)
        try:
            await page.evaluate('window.stop()')
        except Exception:
            pass
        html = await page.content()
        open(fn, 'w').write(html)
        return html
    except Exception as e:
        print('grab err', u, str(e)[:60], flush=True)
        return None

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True, args=['--no-sandbox'])
        ctx = await browser.new_context(
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
            locale='ru-RU')
        page = await ctx.new_page()
        all_links = {}
        for q in QUERIES:
            u = 'https://sparox.ru/search?text=' + q.replace(' ', '%20')
            html = await grab(page, u, os.path.join(BASE, 'search_' + q.replace(' ', '_') + '.html'))
            if not html:
                continue
            links = sorted(set(re.findall(r'href="(/catalog/(?:undefined|\w+)/(\d+))"', html)))
            ids = {l[0]: l[1] for l in links}
            all_links[q] = list(ids.keys())
            print(q, len(ids), 'product links', flush=True)
            await page.wait_for_timeout(2000)
        # 去重后逐个抓产品页
        todo = sorted({l for links in all_links.values() for l in links})
        print('TOTAL unique products:', len(todo), flush=True)
        n = 0
        with open(os.path.join(BASE, 'sparox_oem.jsonl'), 'a', encoding='utf-8') as fo:
            for path in todo:
                fn = os.path.join(BASE, 'products', path.strip('/').replace('/', '_') + '.html')
                if os.path.exists(fn):
                    continue
                html = await grab(page, 'https://sparox.ru' + path, fn)
                if not html:
                    continue
                txt = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', html))
                # 只保留产品正文附近的数字，去掉脚本噪音：直接全文匹配+上下文
                for m in list(PAT_DIG.finditer(txt))[:40]:
                    seg = txt[max(0, m.start()-100):m.end()+100]
                    if re.search(r'втулк|bushing|OEM|аналог|применяемость|scania|mercedes|volvo|\bman\b|daf|iveco', seg, re.I):
                        fo.write(json.dumps({'url': path, 'num': m.group(0), 'ctx': seg},
                                            ensure_ascii=False) + '\n')
                for m in PAT_DOTTED.finditer(txt):
                    seg = txt[max(0, m.start()-100):m.end()+100]
                    fo.write(json.dumps({'url': path, 'num': m.group(0), 'ctx': seg},
                                        ensure_ascii=False) + '\n')
                n += 1
                if n % 10 == 0:
                    print('products done:', n, flush=True)
                fo.flush()
                await page.wait_for_timeout(2500)
        await browser.close()
        print('SPAROX_NIGHT_DONE products:', n, flush=True)

asyncio.run(main())
