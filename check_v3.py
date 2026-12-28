from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
from hashlib import sha256
import json
root=Path(__file__).resolve().parent
class Links(HTMLParser):
    def handle_starttag(self, tag, attrs):
        for k,v in attrs:
            if k not in ('href','src') or not v:continue
            u=urlsplit(v)
            if u.scheme or u.netloc or not u.path:continue
            f=(root if u.path.startswith('/') else page.parent)/unquote(u.path).lstrip('/')
            if f.is_dir(): f=f/'index.html'
            if not f.is_file():raise ValueError((page.name,v))
pages=[*root.glob('*.html'),*(root/'paper1').glob('*.html'),*(root/'research').glob('*.html')]
for page in pages:
    s=page.read_text(encoding='utf8')
    Links().feed(s)
    if page.name.startswith('problem-') and 'href="research.html"' not in s:raise ValueError(page)
if len(pages)<47: raise ValueError(len(pages))
print('Internal page references PASS',len(pages))

# RC2. A historical statistic must never become a computed reference.
import re
mn='Чебышёвын r = 0.017 нь архивын үр дүн. V3-д дахин тооцоогүй.'
en='Chebyshev r = 0.017 is an archived result. It was not reproduced in V3.'
for page in root.rglob('*.html'):
    html=page.read_text(encoding='utf8')
    stripped=html.replace(mn,'').replace(en,'')
    if re.search(r'(?<!\d)0?\.017\b|significance boundary|consistent with (?:the )?BK amplitude law',stripped,re.I):
        raise ValueError('Unqualified archive claim: '+str(page))
    if mn in html and page.name!='paper.html' and en not in html:
        raise ValueError('Translation missing: '+str(page))
d=json.loads((root/'research/results.json').read_text())
for page in ['charts.html','paper1/charts.html']:
    html=(root/page).read_text()
    for ref in [[s['full_r'] for s in d.values()],[s['omit_r'][0] for s in d.values()]]:
        if '['+','.join(f'{v:.4f}' for v in ref)+']' not in html: raise ValueError('Chart mismatch '+page)
print('RC2 archive labels and lag charts PASS')
