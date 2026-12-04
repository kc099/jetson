"""Search Indian electronics shops for each BOM part; writes india.json."""
import html
import json
import os
import re
import subprocess
import sys
import time
from urllib.parse import quote_plus

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, '..', 'web', 'india')
os.makedirs(CACHE, exist_ok=True)
CURL = r'C:/Windows/System32/curl.exe'
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'


def get(url, fn):
    path = os.path.join(CACHE, fn)
    if not os.path.exists(path):
        subprocess.run([CURL, '-s', '-L', '--compressed', '-A', UA, '--max-time', '30', '-o', path, url])
        time.sleep(0.7)
    return open(path, encoding='utf-8', errors='replace').read() if os.path.exists(path) else ''


def norm(s):
    return re.sub(r'[^A-Z0-9]', '', html.unescape(s).upper())


def shopify(base, site, q):
    t = get(f'{base}/search/suggest.json?q={quote_plus(q)}&resources%5Btype%5D=product&resources%5Blimit%5D=10',
            f'{site}_{norm(q)}.json')
    try:
        prods = json.loads(t)['resources']['results']['products']
    except Exception:
        return []
    return [dict(title=p['title'], url=base + p['url'].split('?')[0], price=p.get('price'),
                 stock='in stock' if p.get('available') else 'out of stock', ok=bool(p.get('available'))) for p in prods]


def evelta(q):
    t = get(f'https://www.evelta.com/search.php?search_query={quote_plus(q)}', f'evelta_{norm(q)}.html')
    out = []
    for blk in t.split('<li class="productCard')[1:]:
        m = re.search(r'<h4 class="card-title">\s*<a href="([^"]+)"[^>]*>(.*?)</a>', blk, re.S)
        if not m:
            continue
        sku = re.search(r'card-text--sku">SKU:\s*([^<]+)<', blk)
        pr = re.search(r'price-primary">([^<]+)<', blk)
        st = re.search(r'card-stock[^"]*">([^<]+)<', blk)
        stxt = st.group(1).strip() if st else ('out of stock' if 'Out of stock' in blk else '?')
        out.append(dict(title=html.unescape(m.group(2).strip()) + (f' [SKU {sku.group(1).strip()}]' if sku else ''),
                        url=html.unescape(m.group(1)).split('?')[0], price=pr.group(1).strip() if pr else None,
                        stock=stxt, ok=bool(re.search(r'\d+\s+in stock', stxt))))
    return out


def sharvi(q):
    t = get(f'https://sharvielectronics.com/?s={quote_plus(q)}&post_type=product', f'sharvi_{norm(q)}.html')
    out = []
    if 'single-product' in t[:20000] and 'product_title' in t:
        m = re.search(r'<h1[^>]*product_title[^>]*>(.*?)</h1>', t, re.S)
        can = re.search(r'<link rel="canonical" href="([^"]+)"', t)
        ok = 'stock in-stock' in t or ('in-stock' in t and 'out-of-stock' not in t)
        if m:
            out.append(dict(title=html.unescape(re.sub('<[^>]+>', '', m.group(1))).strip(), url=can.group(1) if can else '',
                            price=None, stock='in stock' if ok else 'out of stock', ok=ok))
        return out
    for m in re.finditer(r'class="([^"]*)" data-loop="\d+" data-id="\d+">(.*?)(?=data-loop="\d+" data-id=|<footer|$)', t, re.S):
        cls, blk = m.group(1), m.group(2)
        tm = re.search(r'wd-entities-title"><a href="([^"]+)"[^>]*>(.*?)</a>', blk, re.S)
        if not tm:
            continue
        pr = re.search(r'</span>([\d,.]+)</bdi>', blk)
        ok = 'instock' in cls.split()
        out.append(dict(title=html.unescape(tm.group(2)).strip(), url=tm.group(1), price=pr.group(1) if pr else None,
                        stock='in stock' if ok else 'out of stock', ok=ok))
    return out


SITES = {
    'Evelta': evelta,
    'Sharvi': sharvi,
    'Quartz': lambda q: shopify('https://quartzcomponents.com', 'quartz', q),
    'Robocraze': lambda q: shopify('https://robocraze.com', 'robocraze', q),
    'ThinkRobotics': lambda q: shopify('https://thinkrobotics.com', 'thinkrob', q),
}


def search(key, query, tokens):
    res = []
    for site, fn in SITES.items():
        try:
            items = fn(query)
        except Exception as e:  # noqa
            items = []
        for it in items:
            nt = norm(it['title'])
            if any(norm(tk) in nt for tk in tokens):
                res.append(dict(site=site, **it))
    return res


if __name__ == '__main__':
    queries = json.load(open(sys.argv[1], encoding='utf-8'))
    out = {}
    for key, q, toks in queries:
        out[key] = search(key, q, toks)
        hits = [f"{r['site']}:{'Y' if r['ok'] else 'n'}" for r in out[key]]
        print(f'{key:28} {len(out[key]):2}  {" ".join(hits)}')
    json.dump(out, open(sys.argv[2], 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
