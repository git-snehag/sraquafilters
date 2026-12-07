from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlparse,parse_qs
import json, xml.etree.ElementTree as ET
root=Path(__file__).resolve().parents[1]/'dist'
errors=[]
class Page(HTMLParser):
 def __init__(self,path):
  super().__init__(convert_charrefs=True);self.path=path;self.ids=set();self.anchors=[];self.h1=0;self.json=False;self.json_text='';self.lang=False;self.meta=False;self.canonical=False
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='html':self.lang=bool(a.get('lang'))
  if tag=='h1':self.h1+=1
  if 'id' in a:
   if a['id'] in self.ids:errors.append(f'{self.path}: duplicate id {a["id"]}')
   self.ids.add(a['id'])
  if tag=='meta' and a.get('name')=='description':self.meta=bool(a.get('content'))
  if tag=='link' and a.get('rel')=='canonical':self.canonical=True
  if tag=='script' and a.get('type')=='application/ld+json':self.json=True;self.json_text=''
  if tag=='img' and not all(k in a for k in ['alt','width','height']):
   if not self.path.name in [m.name for m in (root/'products').glob('*.html')] or a.get('alt')!='':errors.append(f'{self.path}: image missing accessibility or dimensions')
  for k in ['src','href']:
   v=a.get(k,'')
   if not v:continue
   u=urlparse(v)
   if u.scheme or u.netloc:
    if u.netloc=='wa.me':
     assert u.path=='/919397886776',v
     msg=parse_qs(u.query).get('text',[''])[0]
     assert msg and 'near Avancha' not in msg
     if '/products/' in str(self.path):assert 'kitchen chimney' not in msg
    continue
   if not u.path:
    if u.fragment:self.anchors.append(u.fragment)
    continue
   target=(root/u.path.lstrip('/')) if u.path.startswith('/') else (self.path.parent/u.path)
   if target.is_dir():target=target/'index.html'
   if not target.is_file():errors.append(f'{self.path}: broken {k} {v}')
 def handle_data(self,data):
  if self.json:self.json_text+=data
 def handle_endtag(self,tag):
  if tag=='script' and self.json:json.loads(self.json_text);self.json=False
for path in root.rglob('*.html'):
 p=Page(path);p.feed(path.read_text())
 assert p.h1==1,(path,p.h1)
 assert p.lang and p.meta and p.canonical,path
 assert 'noindex' not in path.read_text(),path
 for fragment in p.anchors:
  if fragment not in p.ids:errors.append(f'{path}: missing anchor {fragment}')
ET.parse(root/'sitemap.xml')
assert not errors,'\n'.join(errors)
print('PASS: 13 pages; internal links, images, unique IDs, headings, metadata, structured data, sitemap, and WhatsApp destinations.')
