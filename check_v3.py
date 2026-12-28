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
