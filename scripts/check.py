"""Self-contained route, fragment and release integrity checks. From the project root."""
from pathlib import Path
import re,json
from hashlib import sha256
from urllib.parse import urljoin,urlsplit
from html.parser import HTMLParser
from xml.etree import ElementTree as ET
out=Path('dist')
text=Path('content/ARL-1.0.txt').read_text()
root='/licenses/arl-1.0'
refs=[]
docs={}
class Parser(HTMLParser):
 def __init__(self,url):
    super().__init__()
    self.ids=set();self.body=[];self.url=url
    self.intext=False;self.h1=0
 def handle_starttag(self,tag,attrs):
    att=dict(attrs)
    if 'id' in att:
        assert att['id'] not in self.ids,(self.url,att['id'])
        self.ids.add(att['id'])
    if tag=='h1':self.h1+=1
    if tag=='article' and att.get('id')=='legal':self.intext=True
    for k,v in attrs:
        if k in ('href','src') and v:
            if v.startswith(('https://','data:','mailto:')):continue
            refs.append((self.url,v))
    if tag in ['br','h2','p','pre','section'] and self.intext:self.body.append(' ')
    if tag=='img':assert 'alt' in att
 def handle_endtag(self,tag):
    if tag=='article':self.intext=False
 def handle_data(self,s):
    if self.intext:self.body.append(s)
for p in sorted(out.rglob('*.html')):
 url='/'+p.relative_to(out).as_posix().removesuffix('index.html')
 if url==root+'.html':url=root
 html=p.read_text()
 assert '<html lang="en"' in html and '<title>' in html
 assert not re.search('working reconstruction|draft 0\\.3|for final release only|not a final license',html,re.I),url
 doc=Parser(url);doc.feed(html);doc.close();docs[url]=doc
 assert doc.h1==1,url
 canonical='https://alephn.org/public/why-arl' if url=='/public/why-arl.html' else 'https://alephn.org'+(root if url==root+'/' else url)
 assert canonical in html
for key in [root,root+'/']:
 doc=docs[key]
 actual=''.join(doc.body).split()
 assert text.split()==actual,(key,len(actual),len(text.split()))
 assert all('section-5-'+k in doc.ids for k in 'abcdefg')
 assert all('section-'+str(k) in doc.ids for k in range(1,14))
docs['/public/why-arl']=docs['/public/why-arl.html']
assert (out/'licenses/arl-1.0/index.html').read_bytes()==(out/'licenses/arl-1.0.html').read_bytes()
for obj in json.loads((out/'assets/index.json').read_text()):refs.append(('/search/',obj['url']))
for page,target in refs:
 u=urlsplit(urljoin(page,target))
 assert u.path in docs or (out/u.path[1:]).is_file(),(page,target)
 if u.fragment:assert u.path in docs and u.fragment in docs[u.path].ids,(page,target)
for u in re.findall(r'url\(([^)]*)\)', ''.join(p.read_text() for p in (out/'assets').glob('*.css'))):
 if 'data:' not in u: assert (out/'assets'/u).is_file()
siteurls=[urlsplit(el.text).path for el in ET.parse(out/'sitemap.xml').getroot().iter() if el.tag.endswith('loc')]
archived={url for url in docs if url.startswith('/research/')}
assert len(siteurls)==16 and set(siteurls)==set(docs)-archived-{'/404.html',root+'/','/public/why-arl.html'}
essay_source=Path('content/why-arl.md').read_text(encoding='utf-8').rstrip()+'\n'
essay_public=Path('public/why-arl.html').read_text(encoding='utf-8')
essay_route=(out/'public/why-arl.html').read_text(encoding='utf-8')
assert essay_public==essay_route
assert (out/'public/why-arl.md').read_text(encoding='utf-8')==essay_source
essay_doc=docs['/public/why-arl.html']
assert essay_doc.h1==1 and 'Who gets to keep learning?' in essay_public
assert 'source-available license without OSI approval' in essay_public
assert 'data-copy=' not in essay_public and 'data-save' not in essay_public
assert "https://alephn.org/licenses/arl-1.0" in essay_public
assert "https://github.com/alephn-org/rfcs/discussions" in essay_public
assert '<script' not in essay_public and '<link rel="stylesheet"' not in essay_public
assert 'href="/public/why-arl"' in (out/'index.html').read_text()
assert 'https://alephn.org/public/why-arl"' in essay_public
essay_css=re.search(r'<style>(.*?)</style>',essay_public,re.S)[1]
from base64 import b64encode
headers=(out/'_headers').read_text()
assert re.search(r'(?m)^/public/why-arl$',headers)
assert "style-src 'sha256-"+b64encode(sha256(essay_css.encode()).digest()).decode()+"'" in headers
for page,target in refs:
    if page not in archived:
        assert not urlsplit(urljoin(page,target)).path.startswith('/research/'),(page,target)
assets=out/'licenses/arl-1.0'
assert (assets/'legalcode.txt').read_bytes()==Path('content/ARL-1.0.txt').read_bytes()
for l in (assets/'SHA256SUMS').read_text().splitlines():
 digest,filename=l.split()
 assert digest==sha256((assets/filename).read_bytes()).hexdigest()
assert (assets/'legalcode.pdf').read_bytes()==Path('content/ARL-1.0.pdf').read_bytes()
assert text.count('OR LICENSE MAINTAINER')==1
assert not list(out.rglob('responsive.html'))
from collections import Counter
from zipfile import ZipFile

catalog=json.loads((out/'assets/catalog.json').read_text())
assert len({entry['id'] for entry in catalog})==len(catalog)==158
assert Counter(entry['origin'] for entry in catalog)==dict(OSI=126, SPDX=23, Other=6, AlephN=1, Service=2)
assert len({entry['url'] for entry in catalog})==len(catalog)
for entry in catalog:
    assert all(entry[key].strip() for key in ('name','family','status','url','commercial','source','network','patent','distribution'))
    assert entry['url'].startswith(('https://','/licenses/arl-1.0'))
assert [item['id'] for item in catalog if item['origin']=='AlephN']==['ARL-1.0']
# Check license outcomes before generating public links and comparison actions.
assert {item['id'] for item in catalog if item['origin']=='Service'}=={'BUSL-1.1','SSPL-1.0'}
assert all(item['family']=='Source-available' for item in catalog if item['origin']=='Service')
# No/Yes order matters, notably for the proprietary and service branches.
import sys
sys.path.insert(0, str(Path.cwd()))
from license_tree import software
def outcome(answers):
    node=1
    for answer in answers:
        node=software[node][1 if answer=='N' else 2]
    return node
software_routes={'NY':'ARL-1.0','NNY':'Apache-2.0','NNNY':'BSD-3-Clause',
    'NNNNY':('0BSD','MIT-0'),'NNNNN':('MIT','ISC'),
    'YYY':'MPL-2.0','YYN':'LGPL-3.0-only','YNN':('GPL-3.0-only','GPL-2.0-only'),
    'YNYY':'AGPL-3.0-only','YNYNY':'BUSL-1.1','YNYNN':'SSPL-1.0'}
for path,expected in software_routes.items():
    assert outcome(path)==expected,(path,expected)
editions=['ARL-1.0.txt','ARL-1.0.md','ARL-1.0.pdf']
for name in editions:
    assert (assets/('legalcode.'+name.split('.')[-1])).read_bytes()==Path('content',name).read_bytes()
repository_md=Path('content/templates/LICENSE.md').read_bytes()
assert (assets/'LICENSE.md').read_bytes()==(out/'guide/templates/LICENSE.md').read_bytes()==repository_md
# The site preserves the original v1.0.0 Markdown for existing release checksums.
# The license repository's main branch displays the project edition.
assert sha256((assets/'legalcode.md').read_bytes()).hexdigest()=='06c461b4ef8b36fee4cdcadd8f3d3af06dcc5edd33870768486dcdd06b1bc2c5'
if Path('../licenses/templates/LICENSE.md').exists():
    assert Path('../licenses/templates/LICENSE.md').read_bytes()==Path('../licenses/ARL-1.0.md').read_bytes()==repository_md
for line in (out/'SCRIPT-SHA256SUMS').read_text().splitlines():
    digest,filename=line.split()
    script=(out/filename).read_bytes()
    assert sha256(script).hexdigest()==digest
    if filename=='arl.ps1':
        from base64 import b64decode
        encoded=re.findall(rb"FromBase64String\('([A-Za-z0-9+/=]+)'\)",script)
        assert [b64decode(payload,validate=True) for payload in encoded]==[repository_md,text.encode()]
        assert script.isascii()
    else:
        assert script.replace(b'\r\n',b'\n').count(text.encode())==1
        assert script.replace(b'\r\n',b'\n').count(repository_md)==1
    assert sha256(repository_md).hexdigest().encode() in script
    assert sha256(text.encode()).hexdigest().encode() in script
assert (out/'guide/HOW-TO-APPLY.md').read_bytes()==Path('content/HOW-TO-APPLY.md').read_bytes()
for repo,names in [('licenses',['ARL-1.0.txt','ARL-1.0.pdf','HOW-TO-APPLY.md','arl.sh','arl.bat','arl.ps1','SCRIPT-SHA256SUMS']),('rfcs',['RFC-0001.md','TEMPLATE.md'])]:
    sibling=Path('..',repo)
    if sibling.is_dir() and (sibling/names[0]).exists():
        for name in names:
            assert (sibling/name).read_bytes()==Path('content',name).read_bytes(),name
with ZipFile(out/'research/pairs/alephn-pairs.zip') as z:
    assert z.read('pairs/LICENSE')==Path('content/ARL-1.0.txt').read_bytes()
    assert z.read('pairs/synthetic.csv').splitlines()[0]==(out/'research/evaluation/observations.csv').read_bytes().splitlines()[0]
print(f'PASS: {len(siteurls)} pages + {len(archived)} archived + 404, {len(refs)} local references, {len(catalog)} entries, section anchors, HTML, TXT, Markdown, PDF and Pairs archive.')
