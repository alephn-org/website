"""Static English edition. Run from the checkout root with Python 3.10+."""
from pathlib import Path
from html import escape as e, unescape
from hashlib import sha256
import re, json, shutil, sys, base64
from urllib.parse import urlsplit
home='https://alephn.org'
arl='/licenses/arl-1.0'
src=Path('content/ARL-1.0.txt').read_text(encoding='utf-8')
digest=sha256(src.encode()).hexdigest()
assert Path('content/print.sha256').read_text().strip()==digest, "Rebuild the print edition with scripts/print_edition.py"
out=Path('dist')
if out.exists(): shutil.rmtree(out)
out.mkdir()
shutil.copytree('assets',out/'assets')
def write(url,data):
    path=out/url.lstrip('/')
    path.parent.mkdir(parents=True,exist_ok=True)
    if isinstance(data,bytes):path.write_bytes(data)
    else:path.write_text(data,encoding='utf-8')
for n in ['txt','md','pdf']:write(arl+'/legalcode.'+n,Path('content/ARL-1.0.'+n).read_bytes())
write(arl+'/SHA256SUMS', ''.join(sha256(Path('content/ARL-1.0.'+n).read_bytes()).hexdigest()+'  legalcode.'+n+'\n' for n in ['txt','md','pdf']))
write('/assets/mark.svg',Path('assets/alephn.svg').read_bytes())
logo='<a class="brand" href="/" aria-label="AlephN home"><img src="/assets/logo.svg" alt="AlephN" width="470" height="118"></a>'
nav=[('Licenses','/licenses/'),('Governance','/governance/'),('About','/about/')]
foot=[
 [('Licensing','/licenses/'),('Choose a license','/licenses/choose/'),('ARL 1.0',arl),('Apply ARL','/guide/#apply'),('Eligibility','/reciprocity/'),('FAQ','/faq/')],
 [('Governance','/governance/'),('How we work','/governance/'),('Principles','/principles/'),('RFCs','/rfc/'),('Review a proposal','/participate/')],
 [('Organization','/about/'),('About AlephN','/about/'),('Brand assets','/brand/'),('Contact','mailto:contact@alephn.org')]]
paths={
 'search':'<circle cx="10.5" cy="10.5" r="7.4"/><path d="m16 16 5 5"/>',
 'menu':'<path d="M2 6h20M2 12h20M2 18h20"/>',
 'close':'<path d="m5 5 14 14M5 19 19 5"/>',
 'file':'<path d="M6 2.5h8l5 5v14H5v-19ZM13 3v6h6M9 13h6M9 17h6"/>',
 'copy':'<rect x="8" y="8" width="12" height="13" rx="1.6"/><path d="M15 5V3H3v13h2"/>',
 'book':'<path d="M3 5C6 4 9 4 12 6c3-2 6-2 9-1v14c-3-1-6-1-9 1-3-2-6-2-9-1ZM12 6v14"/>',
 'link':'<path d="M10 13a5 5 0 0 0 7.4.3l3-3a5 5 0 0 0-7.1-7.1l-1.6 1.6M14 11a5 5 0 0 0-7.4-.3l-3 3a5 5 0 0 0 7.1 7.1l1.6-1.6"/>',
 'rfc':'<path d="M3 4h18v13H10l-5 4v-4H3ZM7 9h10M7 12h6"/>',
 'scale':'<path d="M4 6h16M12 3v18M7 21h10M5 6l-4 9h8ZM19 6l-4 9h8Z"/>',
 'globe':'<circle cx="12" cy="12" r="9.5"/><ellipse cx="12" cy="12" rx="4.8" ry="9.5"/><path d="M3 12h18"/>',
 'lines':'<path d="M4 4v16h17M8 15l4-6 4 3 4-7"/>',
 'plus':'<path d="M12 4v16M4 12h16"/>'}
def ic(k):return f'<svg class="icon" viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths[k]}</svg>'
def button(label,target,mode='',icon='',download=False):
    return f'<a class="btn {mode}" href="{target}"'+(' download' if download else '')+'>'+(ic(icon) if icon else '')+label+'</a>'
def txtlink(t,u):return f'<a class="textlink" href="{u}">{t}</a>'
def copybtn(label,selector):
    return f'<button class="btn js" data-copy="{selector}">{ic("copy")}{label}</button>'
def plain(html):return unescape(re.sub(r'\s+',' ',re.sub('<[^>]+>', ' ',html)).strip())
def progress(items):
    return ''.join(f'<a href="{url}">{t}</a>' for t,url in items)
footer=f'<footer><div class="wrap foot"><div>{logo}<p>Knowledge without bounds.</p></div>'+''.join(f'<div><strong>{col[0][0]}</strong>{progress(col[1:])}</div>' for col in foot)+'</div><div class="wrap floor"><span>© 2026 AlephN</span><a href="https://github.com/alephn-org">GitHub</a><a href="mailto:contact@alephn.org">contact@alephn.org</a><a href="/search/">Document index</a><a href="#top">Back to top</a></div></footer>'
index=[]
urlset=[]
def record(url,title,kind,desc,text):
    index.append(dict(url=url,title=title,type=kind,description=desc,body=plain(text)))
def page(url,title,desc,body,kind='Organization',extra='',indexable=True):
    if url=='/guide/':extra+='<script defer src="/assets/apply.js"></script>'
    # Preserve old bookmarks without listing archived examples in either index.
    if url.startswith('/research/'):
        indexable=False
        extra+='<meta name="robots" content="noindex">'
    elif url!='/404.html':
        urlset.append(url)
    if url!='/' and indexable: record(url,title,kind,desc,body if url not in (arl,'/licenses/choose/') else desc)
    act=('/licenses/' if url.startswith(('/guide/','/faq/','/reciprocity/')) else '/governance/' if url.startswith(('/rfc/','/participate/','/principles/')) else '/about/' if url.startswith('/brand/') else url)
    links=''.join('<a href="'+u+'"'+(' aria-current="page"' if url==u else ' class="active"' if act.startswith(u) else '')+'>'+t+'</a>' for t,u in nav)
    header=f'''<header><div class="wrap mast">{logo}<nav aria-label="Main" id="nav">{links}<a class="narrow" href="/participate/">Participate</a></nav>
    <div class="controls"><a href="/search/" class="searchBtn" aria-label="Search documents">{ic('search')}<span>Search</span></a><a class="join" href="/participate/">Participate</a><button class="hamb" aria-expanded="false" aria-controls="nav" aria-label="Toggle navigation">{ic('menu')}{ic('close')}</button></div></div></header>'''
    fulltitle=e('AlephN — Independent Technology Initiative' if url=='/' else title+' | AlephN')
    canonical=home+url
    path=url+('index.html' if url.endswith('/') else '.html' if url==arl else '')
    write(path,f'''<!doctype html>
<html lang="en" id="top"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{fulltitle}</title><meta name="description" content="{e(desc)}"><meta name="theme-color" content="#faf9f5">
<link rel="canonical" href="{canonical}"><meta property="og:title" content="{fulltitle}"><meta property="og:type" content="website"><meta property="og:url" content="{canonical}"><meta property="og:description" content="{e(desc)}"><meta property="og:image" content="{home}/assets/seal.png">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="stylesheet" href="/assets/site.css"><script defer src="/assets/site.js"></script>{extra}<link rel="stylesheet" href="/assets/editorial.css">
</head><body><a href="#main" class="skip">Skip to content</a>{header}
<main id="main">{body}</main>{footer}
<dialog id="search" aria-label="Search AlephN"><div class="find">{ic('search')}<input type="search" placeholder="Search publications and clauses" aria-label="Search publications and clauses" autocomplete="off"><button class="x" aria-label="Close search">{ic('close')}</button></div><div class="results" aria-live="polite"></div></dialog>
<div id="toast" role="status"></div></body></html>''')
# A single source for both extensionless hosting and directory-first static servers.
def intro(label,title,desc):
    return f'<div class="intro wrap"><div class="label">{label}</div><h1>{title}</h1><p>{desc}</p></div>'

def render_essay_markdown(source):
    """Render the limited, intentionally small Markdown vocabulary used by the essay."""
    blocks=re.split(r'\n\s*\n',source.strip())
    title=blocks[0].removeprefix('# ').strip()
    def inline(text):
        parts=re.split(r'(\[[^\]]+\]\(https?://[^\s)]+\))',text)
        rendered=[]
        for part in parts:
            match=re.fullmatch(r'\[([^\]]+)\]\((https?://[^\s)]+)\)',part)
            if match:
                rendered.append(f'<a href="{e(match[2],quote=True)}">{e(match[1])}</a>')
            else: rendered.append(e(part))
        return ''.join(rendered)
    html=[]; active=False
    for block in blocks[1:]:
        lines=block.splitlines()
        if len(lines)==1 and lines[0].startswith('## '):
            label=lines[0][3:].strip()
            slug=re.sub(r'[^a-z0-9]+','-',label.lower()).strip('-')
            if active:html.append('</section>')
            html.append(f'<section id="{slug}"><h2>{e(label)}</h2>')
            active=True
        else:
            html.append('<p>'+inline(' '.join(line.strip() for line in lines))+'</p>')
    if active:html.append('</section>')
    return title,html

def build_standalone_essay(source,body,title):
    """Create the separately openable, self-contained English article."""
    logo=Path('assets/logo.svg').read_bytes()
    logo_data='data:image/svg+xml;base64,'+base64.b64encode(logo).decode('ascii')
    plain_source=re.sub(r'\[([^\]]+)\]\((https?://[^\s)]+)\)',r'\1',source.strip())
    plain_source=re.sub(r'^#{1,2} ', '',plain_source,flags=re.M)
    article_text=plain_source.split('\n',1)[1].lstrip()
    markdown_text=source.rstrip()+'\n'
    page_css='''*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:#faf9f5;color:#191919;font:18px/1.75 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;-webkit-font-smoothing:antialiased}main{width:min(90%,760px);margin:0 auto;padding:34px 0 100px}.top{display:flex;justify-content:space-between;align-items:center;padding:0 0 22px;border-bottom:1px solid #b9bcb9}.top img{width:148px;height:auto}.top a,.essay a{color:#23476c;text-underline-offset:.2em}.label{margin:60px 0 12px;color:#485264;font:12px/1.6 ui-monospace,SFMono-Regular,monospace;letter-spacing:.08em;text-transform:uppercase}h1{font:400 clamp(42px,7vw,64px)/1.12 Georgia,"Times New Roman",serif;letter-spacing:-.045em;margin:0 0 20px}.actions{display:flex;gap:10px;flex-wrap:wrap;margin:20px 0 44px}.actions button,.actions a{border:1px solid #afb6c6;border-radius:3px;padding:9px 12px;background:transparent;color:#191919;text-decoration:none;font:inherit;font-size:14px;font-weight:600;line-height:1.3;cursor:pointer}.actions button:hover,.actions a:hover{background:#ecf1ff}.essay{border-top:1px solid #d7d7d1;padding-top:30px}.essay p{margin:0 0 25px}.essay h2{font:400 32px/1.2 Georgia,"Times New Roman",serif;letter-spacing:-.035em;margin:62px 0 24px}.essay h2:after{content:"";display:block;width:46px;border-bottom:2px solid #23476c;margin-top:15px}.footer{margin-top:60px;padding-top:18px;border-top:1px solid #d7d7d1;color:#51565b;font-size:14px}.footer a{color:#23476c}.sr{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:pre-wrap;border:0}@media(max-width:520px){main{padding-top:21px}.label{margin-top:42px}.actions{gap:7px}.actions button,.actions a{font-size:13px;padding:9px}.essay h2{font-size:28px}}'''
    page_js='''document.addEventListener('click',async event=>{const button=event.target.closest('[data-copy]');if(!button)return;const value=document.getElementById(button.dataset.copy).textContent;try{await navigator.clipboard.writeText(value)}catch{const field=document.createElement('textarea');field.value=value;document.body.append(field);field.select();if(!document.execCommand('copy')){field.remove();return}field.remove()}button.setAttribute('data-copied','true');const label=button.textContent;button.textContent='Copied';setTimeout(()=>{button.textContent=label;button.removeAttribute('data-copied')},1800)});document.querySelector('[data-save]')?.addEventListener('click',()=>{const data=document.getElementById('article-markdown').textContent;const url=URL.createObjectURL(new Blob([data],{type:'text/markdown;charset=utf-8'}));const link=document.createElement('a');link.href=url;link.download='why-arl.md';link.click();setTimeout(()=>URL.revokeObjectURL(url),1000)});'''
    output=f'''<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="A reading essay on equal treatment, independent AI research and the principles behind ARL 1.0."><meta name="color-scheme" content="light"><link rel="canonical" href="{home}/public/why-arl.html"><meta property="og:title" content="{e(title)} | AlephN"><meta property="og:type" content="article"><meta property="og:url" content="{home}/public/why-arl.html"><meta property="og:description" content="{e(essay_description)}"><title>{e(title)} | AlephN</title><style>{page_css}</style></head><body><main><header class="top"><a href="https://alephn.org/" aria-label="AlephN home"><img src="{logo_data}" alt="AlephN"></a><a href="https://alephn.org/licenses/arl-1.0">ARL 1.0</a></header><div class="label">A public essay · AlephN</div><h1 id="article-title">{e(title)}</h1><div class="actions" aria-label="Article actions"><button type="button" data-copy="article-title">Copy title</button><button type="button" data-copy="article-text">Copy article</button><button type="button" data-copy="article-markdown">Copy Markdown</button><button type="button" data-save>Save .md</button></div><article class="essay">{''.join(body)}</article><pre class="sr" id="article-text">{e(article_text)}</pre><pre class="sr" id="article-markdown">{e(markdown_text)}</pre><footer class="footer"><a href="https://alephn.org/">AlephN</a> · <a href="https://alephn.org/licenses/arl-1.0">Read ARL 1.0</a> · <a href="https://github.com/alephn-org/rfcs/discussions">Join the discussion</a></footer></main><script>{page_js}</script></body></html>'''
    return output,page_css,page_js
def listing(items):
    return '<div class="listing">'+''.join(f'<a href="{u}"><span class="rowicon">{ic(icon)}</span><span><strong>{title}</strong><span>{blurb}</span></span><small>{kind}</small></a>' for icon,title,blurb,kind,u in items)+'</div>'
catalog=json.loads(Path('assets/catalog.json').read_text())
total=len(catalog)
osi_count=sum(x['origin']=='OSI' for x in catalog)
for filename in ('arl.sh','arl.bat','arl.ps1','SCRIPT-SHA256SUMS'):
    write('/'+filename,Path('content',filename).read_bytes())
resources=[
 ('file','AlephN Reciprocal License','Permissions, eligibility and limits on restrictions by general-purpose AI providers.','ARL 1.0',arl),
 ('book','Adoption guide','Create or replace your license with a shell or Windows script and prepare a notice.','Guide','/guide/'),
 ('scale','Assessing eligibility','Work through the criteria for providers and affiliated entities.','Method','/reciprocity/'),
 ('lines','Evaluating model capabilities','Compare service tiers and document the limits of your evidence.','Protocol','/research/evaluation/'),
 ('rfc','Why ARL uses entity-level eligibility','Seven principles, boundary cases and unresolved legal risks.','RFC 0001','/rfc/0001/'),
 ('rfc','Frequently asked questions','How we work, how to choose terms and what ARL means for builders.','FAQ','/faq/')]
resources.extend([
 ('scale','Choose a license',f'Compare {total} licensing options, including ARL 1.0.','Interactive guide','/licenses/choose/'),
 ('lines','Energy in a simulated spring','Measure the error introduced by two numerical methods.','Experiment','/research/oscillator/'),
 ('file','AlephN Pairs','Analyze matched trials and quantify the effect of missing data.','Python tool','/research/pairs/'),
 ('rfc','Review an exception','Record evidence for all seven conditions in Section 5.','Worksheet','/reciprocity/#worksheet')])
principle='The freedom to learn from others carries a responsibility to preserve that freedom for others.'
page('/','AlephN','AlephN is an independent technology initiative. Compare licenses for software, designs and data, read ARL 1.0 or review a proposal.',Path('content/home.html').read_text().replace('__PRINCIPLE__',e(principle)).replace('__TOTAL__',str(total)))
essay_source=Path('content/why-arl.md').read_text(encoding='utf-8')
essay_title,essay_body=render_essay_markdown(essay_source)
essay_description='A reading essay on equal treatment, independent AI research and the principles behind the AlephN Reciprocal License 1.0.'
essay_html,essay_css,essay_js=build_standalone_essay(essay_source,essay_body,essay_title)
essay_file=Path('public/why-arl.html')
essay_file.parent.mkdir(parents=True,exist_ok=True)
essay_file.write_text(essay_html,encoding='utf-8')
Path('public/why-arl.md').write_text(essay_source.rstrip()+'\n',encoding='utf-8')
write('/public/why-arl.html',essay_html)
write('/public/why-arl.md',essay_source.rstrip()+'\n')
urlset.append('/public/why-arl.html')
essay_plain=re.sub(r'\[([^\]]+)\]\((https?://[^\s)]+)\)',r'\1',essay_source)
record('/public/why-arl.html',essay_title,'Essay',essay_description,essay_plain)
page('/licenses/','Licenses','Compare licenses for new projects, read ARL 1.0 and prepare a project notice.',intro('Public licensing','Licenses','Compare the terms for distributing software, sharing a design or running a service. For an existing project, start with the exact license in its notice.')+
 '<section class="wrap shelf">'+listing([resources[6]])+'<div class="actions">'+button('Choose a license','/licenses/choose/','primary')+txtlink(f'Browse all {total} options','/licenses/choose/#catalog')+txtlink('Compare MIT, Apache 2.0 and ARL','/licenses/choose/?compare=MIT,Apache-2.0,ARL-1.0#compare')+'</div></section>'+
 '<section class="wrap splitsheet"><div><h2>AlephN Reciprocal License</h2><p class="metadata">Version 1.0 &nbsp; / &nbsp; English &nbsp; / &nbsp; Source-available</p><p>Eligible developers can sell proprietary software without publishing their source. Restrictions imposed by a general-purpose AI provider on research, distillation or competition may affect its eligibility across the entity. Misleading capability reductions and integrated affiliates also require review.</p><div class="actions">'+button('Read ARL 1.0',arl,'primary')+button('Apply ARL','/guide/#apply')+button('PDF',arl+'/legalcode.pdf',download=True)+'</div></div><aside><div class="label">Custom identifier</div><code>LicenseRef-AlephN-ARL-1.0</code><p>ARL 1.0 has no OSI approval. Include the full text in your project. Check the license requirements of your users and dependencies.</p></aside></section><section class="wrap shelf"><h2>Using ARL 1.0</h2>'+listing([resources[i] for i in (1,2,4,5)])+'</section>','Licensing')
write('/assets/catalog.js','const catalog = '+json.dumps(catalog,ensure_ascii=False,separators=(',',':'))+';\n')
write('/licenses/choose/CATALOG.md',Path('CATALOG.md').read_bytes())
from license_tree import render as license_tree
page('/licenses/choose/','Choose a license',f'Compare commercial use, source obligations, network services, patents and distribution for {total} choices.',Path('content/choose.html').read_text().replace('__TREE__',license_tree(catalog)).replace('__TOTAL__',str(total)).replace('__OSI__',str(osi_count)),'Interactive guide','<link rel="stylesheet" href="/assets/choose.css"><script defer src="/assets/catalog.js"></script><script defer src="/assets/choose.js"></script>')
for row in catalog:
    record('/licenses/choose/?compare='+row['id']+'#compare',row['id']+' · '+row['name'],'License directory',row['family']+' · '+row['status']+' · '+row['origin'],row['name']+' '+row['id'])

# Preserve document order and verbatim legal language across formats.
raw=re.split(r'(?m)^(\d+\. .+|END OF TERMS AND CONDITIONS|APPENDIX:.+)$',src)
parts=list(zip(raw[1::2],raw[2::2]))
labels=['Specificity','Substantiation','Necessity','Proportionality','Consistency','Minimal restriction','Transparency']
detailsForSearch=['Identify the activity and the risk of harm or operational need.','Check the factual, technical or legal grounds.','Assess whether the restriction is needed.','Compare scope, severity and duration.','Compare treatment across similar activities and risks.','Examine equally effective, less restrictive alternatives.','Identify the information provided to affected users.']
outline=[]; rendered=[]
notice='\n'.join(parts[-1][1].strip().splitlines()[:4])
for i,(title,block) in enumerate(parts,1):
    spot=f'section-{i}'
    if i==12:
        rendered.append(f'<p class="end" id="{spot}">{title}</p>');continue
    short=title.split('. ',1)[-1] if i!=13 else 'How to apply'
    outline.append(f'<a href="#{spot}"><span>{i if i<12 else "A"}</span>{e(short)}</a>')
    record(arl+'#'+spot,title,'ARL 1.0',block.strip().splitlines()[0][:135]+'…',block)
    outblock=f'<section id="{spot}" class="clause"><h2><a href="#{spot}">{e(title)}</a></h2>'
    if i==13:
        outblock+=f'<pre id="sample">{e(notice)}</pre><p>{e(block.strip().splitlines()[-1])}</p>'
    else:
        for line in block.strip().splitlines():
            text=e(line)
            if line.startswith('(') and i in (4,5):
                k=line[1]
                target=spot+'-'+k
                if i==5:
                    term=labels[ord(k)-97]
                    text=text.replace(term,'<strong>'+term+'</strong>',1)
                    record(arl+'#'+target,term,f'§ 5({k})',detailsForSearch[ord(k)-97],line)
                outblock+=f'<p class="sub" id="{target}"><a aria-label="Section {i}({k})" href="#{target}">{text[:3]}</a> <span>{text[4:]}</span></p>'
            elif i==1:
                for s in re.split(r'(?<=\. )(?=(?:Licensee|Licensed Material|Covered Act|Covered Provider|Restrictive Practice|Control|Restricted Entity) means)',text):
                    outblock+='<p>'+re.sub(r'^(.+?) means ',r'<strong>\1</strong> means ',s)+'</p>'
            else:
                outblock+=f'<p>{text}</p>'
    rendered.append(outblock+'</section>')
page(arl,'AlephN Reciprocal License 1.0','Full text of the AlephN Reciprocal License, version 1.0, with permanent section links, downloads and a project notice.',f'''
<div class="wrap dochead"><a href="/licenses/" class="label">Licenses &nbsp; / &nbsp; ARL-1.0</a><h1>AlephN Reciprocal License</h1><div class="specs">Version 1.0 <span>English</span><span>Source-available</span></div>
<div class="actions">{button('Download TXT',arl+'/legalcode.txt','primary','file',True)}{button('Markdown',arl+'/legalcode.md','',download=True)}{button('PDF · 5 pages',arl+'/legalcode.pdf','',download=True)}{copybtn('Copy full text','license')}{txtlink('Apply ARL','/guide/#apply')}</div></div>
<div class="wrap docgrid"><aside><details class="toc" open><summary>Contents</summary><nav aria-label="License contents">{''.join(outline)}</nav></details></aside>
<div class="textwrap"><article id="legal"><div class="edition"><b>AlephN Reciprocal License</b><br>Version 1.0<br><a href="https://alephn.org">https://alephn.org</a></div>{''.join(rendered)}</article>
<div class="actions">{copybtn('Copy notice','#sample')}{txtlink('Personalize this notice','/guide/#notice')}</div>
<div class="notes"><h3>File verification</h3><p>SHA-256 of the UTF-8 plain text</p><code>{digest}</code><p>{txtlink('Download checksums',arl+'/SHA256SUMS')}</p><p>For the rationale and interpretation questions, see <a href="/rfc/0001/">RFC 0001</a>. The <a href="https://github.com/alephn-org/licenses/releases/tag/v1.0.0">GitHub release</a> preserves this version.</p></div></div></div>''','License')
def reading(url,kind,title,desc,sections,more=(0,1,2),extra=''):
    toc=''.join(f'<a href="#{slug}">{label}</a>' for slug,label,_ in sections)
    blocks=''.join(f'<section id="{slug}"><h2>{label}</h2>{body}</section>' for slug,label,body in sections)
    related=('<div class="wrap shelf related"><h2>Related documents</h2>'+listing([resources[j] for j in more])+'</div>') if more else ''
    page(url,title,desc,intro(kind,title,desc)+extra+f'<div class="wrap docgrid"><aside><details class="toc" open><summary>On this page</summary><nav aria-label="On this page">{toc}</nav></details></aside><article class="prose">{blocks}</article></div>'+related,kind)
def ref(s,k=''):
    return f'<a href="{arl}#section-{s}">{k or "Section "+str(s)}</a>'
def downloads(label,path):
    return button(label,path,'','file',True)
def localnote(txt):
    return '<p class="local">'+txt+' All entries stay in this tab. Download your work before leaving the page.</p>'
def field(label,key,placeholder='',multi=False,required=True):
    attrs=f'name="{key}" placeholder="{e(placeholder)}" '+('required' if required else '')
    return f'<label>{label}'+(f'<textarea rows="4" {attrs}></textarea>' if multi else f'<input type="text" {attrs}>')+'</label>'
def saver(label,name,area):
    return f'<form data-file="{name}" aria-label="{label}"><div>{area}</div><div class="actions"><button type="submit" class="btn primary">{label}</button><button type="reset" class="btn">Clear</button></div></form>'
reading('/guide/','Adoption guide','Use ARL 1.0 in a project','Add the English license to your project, check the scope of the grant and prepare a notice for recipients.',[
 ('apply','Apply from the command line',Path('content/apply.html').read_text()),
 ('scope','Choose the material',f'<p>Identify the files, data or weights you control. Check contributor agreements and retain notices for third-party dependencies. Make exclusions visible in the README. A label on a repository cannot supply rights that its owner lacks.</p><p>Read {ref(2)} for the grant and {ref(7)} for distribution. Check {ref(9)} if patent claims or separate authorizations are relevant.</p>'),
 ('license','Add the text manually',f'<p>Save the text file as <code>LICENSE</code> at the root of the project. For projects using several licenses, identify the files covered by each one. Preserve the notices that came with redistributed material and mark the changes you distribute.</p><div class="actions">{button("Download license text",arl+"/legalcode.txt","primary","file",True)}{txtlink("Read all 11 sections",arl)}</div>'),
 ('notice','Prepare the notice',f'''<p>Enter the year and the person or organization that holds the rights. The text updates locally as you type.</p>
 <form id="builder" aria-label="Project notice"><div class="fields"><label>Year<input name="year" inputmode="numeric" pattern="[0-9]{{4}}" maxlength="4" value="2026" required></label><label>Copyright holder<input name="holder" maxlength="150" placeholder="Your name or organization" required></label></div>
 <pre id="noticeText">{e(notice)}</pre><div class="actions">{copybtn("Copy notice","#noticeText")}<button type="submit" class="btn">Save NOTICE.txt</button></div></form>'''),
 ('reference','Use the custom identifier','<p><code>LicenseRef-AlephN-ARL-1.0</code> is a user-defined reference. For an SPDX 2.3 document, include the corresponding extracted license text. The identifier alone does not convey the terms.</p><p><a href="https://spdx.github.io/spdx-spec/v2.3/SPDX-license-expressions/">SPDX license expressions</a></p>'),
 ('packaging','Package the license','<p>For npm, use <code>"license": "SEE LICENSE IN LICENSE"</code>. For Cargo, use <code>license-file = "LICENSE"</code>. Keep the full license in the package and use the custom reference in additional metadata where supported. Check the archive before publication.</p>'+downloads('File headers and packaging examples','/guide/HOW-TO-APPLY.md'))
],(0,5,6))
write('/guide/HOW-TO-APPLY.md',Path('content/HOW-TO-APPLY.md').read_bytes())
write('/guide/ARL-1.0.txt',src)
qs=[
 ('May a small team sell a closed-source tool?',f'Yes, if eligible. {ref(2)} expressly includes proprietary development. A distributor must preserve notices, supply a copy or durable reference, and identify distributed modifications under {ref(7)}.'),
 ('Does an AI customer support integration count?',f'{ref(1)} excludes integration alone when the third-party system serves a substantially limited and specific purpose. A service also offering general model access needs a separate assessment.'),
 ('Does training put every new model under ARL?',f'No automatic extension follows from training alone. {ref(2)} preserves applicable rights in any protected portions incorporated in the result.'),
 ('Does ARL override a provider’s terms of service?',f'No. {ref(3)} defines what counts as protected for ARL eligibility. Other contracts and independent restrictions still require their own review.'),
 ('Do safety measures require public disclosure of security details?',f'{ref(5)} allows confidential substantiation and independent verification where appropriate. It also addresses emergency measures. The label “safety” alone cannot establish the exception.'),
 ('Is one weaker answer enough to show an undisclosed downgrade?',f'{ref(4)} expressly distinguishes ordinary variability. Compare the advertised service and delivered service using repeated, matched observations. Record the version, date, settings and errors for each trial.'),
 ('Who can issue a separate authorization?',f'The relevant rights holder, or a party with authority to do so. AlephN maintains the license. Under {ref(9)} its role gives it no general power to grant exceptions for other projects.'),
 ('Is ARL an open source license?','ARL limits the entities eligible to exercise rights. We describe it as source-available. See the <a href="https://opensource.org/osd">Open Source Definition</a>, particularly its non-discrimination criteria.')]
organization=[
 ('What does AlephN work on?','AlephN develops software, specifications and public licenses. Our <a href="/licenses/choose/">license guide</a> helps authors compare the terms of licenses for software, designs and data. We also maintain <a href="/licenses/arl-1.0">ARL 1.0</a>.'),
 ('What kinds of projects can I propose?','A simulation file format, a hardware interface or a reproducible systems experiment would all fit. Name a specific problem, supply a small example and explain how another team could check the outcome. Use the <a href="/rfc/">RFC process</a>.'),
 ('Does AlephN certify providers or enforce other projects’ terms?','No. We publish criteria and tools. Projects control their own grants. A directory, public discussion or assessment cannot give an entity restricted status. See <a href="/governance/">governance</a>.')]
selection=[
 ('How do I choose a license for a new project?','Identify the material and rights you control. Choose Software, Design or Data in the <a href="/licenses/choose/">selection tree</a>. Follow the Yes or No branches and compare the resulting terms. Verify compatibility with dependencies and any requirements imposed by funders or customers.'),
 ('Can I ship proprietary software under MIT, Apache 2.0 or ARL?', 'Yes, provided you meet the terms. All three allow distribution without a general duty to publish your source. MIT requires its copyright and permission notices. Apache 2.0 includes an express patent grant, requires marking changed files and may require NOTICE attributions. ARL includes a separate patent grant and distribution duties. It also restricts eligibility for general-purpose AI providers and certain affiliates. MIT and Apache 2.0 have OSI approval. ARL is source-available and has no OSI approval. <a href="/licenses/choose/?compare=MIT,Apache-2.0,ARL-1.0#compare">Compare the three licenses</a>.'),
 ('What is the difference between GPL, AGPL and ARL?','GPLv3 includes source obligations when you convey covered binaries. AGPLv3 also requires a remote source offer for a modified program that supports remote interaction. ARL conditions permission on eligibility and has no general source disclosure requirement. <a href="/licenses/choose/?compare=GPL-3.0-only,AGPL-3.0-only,ARL-1.0#compare">Compare all three</a>.'),
 ('What do “only” and “or later” mean?','An explicit “only” grant fixes the named GNU license version. An express “or later” grant lets the recipient choose that version or a later one published by the Free Software Foundation. Read the project notice. A shorthand identifier may omit an important detail.'),
 ('Why does the directory include historical licenses?','Existing projects still carry these notices. The catalog retains all OSI records from the snapshot and adds SPDX variants, terms for publications and data, and ARL. Search the directory for additional versions and historical terms. <a href="/licenses/choose/#sources">Review sources and counting rules</a>.')]
qs.extend([
 ('Can two companies under common ownership have different eligibility?',f'Yes. {ref(6)} requires control and an integrated technical or operational arrangement. Document real separation, access and transfers. Common ownership alone is insufficient.'),
 ('What if the restriction is required by law?',f'Identify the rule and what it actually requires. For an additional restriction relying on the seven conditions in {ref(5)}, document all seven. Emergency measures require timely review. Use the <a href="/reciprocity/#worksheet">worksheet</a>.'),
 ('Does the 60-day transition apply to every provider?',f'No. Initial ineligibility confers no grant. For a previously eligible user, the limited transition begins when eligibility changes. Other remediable material breaches have a separate period after substantiated notice. See {ref(8)}.'),
 ('Will a later RFC change my existing ARL license?',f'No. Under {ref(11)}, the designated version governs. Proposed changes to rights require a separately versioned release.')])
faq=''
for name,prefix,items in [('About AlephN','org',organization),('Choosing terms','choice',selection),('Using ARL 1.0','question',qs)]:
    faq+='<h2>'+name+'</h2>'+''.join(f'<details id="{prefix}-{i}"><summary>{q}{ic("plus")}</summary><p>{ans}</p></details>' for i,(q,ans) in enumerate(items,1))
page('/faq/','Frequently asked questions','AlephN projects, license selection and ARL 1.0 scenarios.',intro('Guidance','Frequently asked questions','How to choose terms for a project, apply ARL 1.0 and propose a change.')+'<section class="wrap faq">'+faq+'<div class="actions">'+button('Choose a license','/licenses/choose/','primary')+txtlink('Review eligibility','/reciprocity/')+'</div></section>','Guidance')
details=[
 'Identify the activity and the material harm or operational need.',
 'Note the verifiable technical, factual or legal basis.',
 'Explain why an intervention is needed.',
 'Compare its scope, severity and duration with the risk.',
 'Compare materially similar users and activities.',
 'Record other feasible measures and their effectiveness.',
 'Identify the notice given and any legitimate limits on disclosure.']
def checklist():
    return ''.join(f'<li><div><a href="{arl}#section-5-{chr(97+i)}">({chr(97+i)}) {lab}</a><p>{details[i]}</p></div><select aria-label="{lab}" name="{lab}"><option>Unreviewed</option><option>Supported</option><option>Unclear</option><option>Unsupported</option></select></li>' for i,lab in enumerate(labels))
reading('/reciprocity/','Assessment method','Assessing eligibility','Use the criteria to organize evidence. Keep questions about eligibility separate from any allegation of infringement.',[
 ('act','Identify the covered act',f'<p>Start with the specific material, its rights holder, the version of the license, and what the entity did. Public terms may show a restriction. They cannot by themselves show use of the material. See {ref(1)} and {ref(8)}.</p>'),
 ('provider','Identify the provider',f'<p>Document which legal entity offers the system and what it can do. Record distinct tasks, service terms and applicable service tier. An integration for a single limited purpose has a different role from a general-purpose model platform.</p><p>For an affiliate, look for control and an integrated technical or operational arrangement. Common ownership alone is insufficient. Check for genuine separation under {ref(6)}.</p>'),
 ('practice','Compare policy and practice',f'<p>Specify which protected activity is at issue. Save the policy version, effective date, scope and the exact wording. Compare that with direct observations and possible alternative explanations. Map each claim to {ref(3)} and {ref(4)}.</p><p>For example, if a service prohibits all use of output to train a competing model, examine the restriction under Section 4(b) and (c). Establish what exceptions apply before drawing a conclusion.</p>'),
 ('worksheet','Review the exception',f'''<p>First check whether applicable law requires the restriction. If the provider relies on the seven-part test, all seven conditions apply. Document temporary emergency measures separately, including the review date.</p>
 {localnote("This worksheet records evidence. It does not determine eligibility.")}
 {saver("Download worksheet","exception-review.md",field("Policy or measure","Measure","Service, version and date",required=False)+field("Legal requirement or emergency basis","Basis","Record the applicable rule or emergency circumstances",True,False)+'<ol class="criteria">'+checklist()+'</ol>'+field('Evidence and outstanding questions','Evidence','Use non-confidential references',True,False))}'''),
 ('notice','Track the correct deadline',f'''<p>Under {ref(8)}, a substantiated notice identifies the material, alleged act, restriction or violation, and supporting evidence. Track these three clocks separately.</p><dl class="times"><dt>30 calendar days</dt><dd>Response to a substantiated notice, including grounds for an exception or independence.</dd><dt>60 calendar days from the effective change</dt><dd>Transition for a previously eligible licensee. Use is limited to maintaining existing operations and achieving compliance without material expansion.</dd><dt>60 calendar days following substantiated notice</dt><dd>Cure period for other remediable material breaches.</dd></dl><p>Initial ineligibility has no retroactive authorization. An assessment on this site cannot create restricted status.</p>''')
],(0,5))
page('/research/','Archived examples','Earlier examples preserved for existing references.',intro('Archive','Archived examples','These examples remain available for readers following older links.')+'<section class="wrap shelf"><h2>Experiments and software</h2>'+listing([resources[7],resources[8]])+'</section><section class="wrap shelf"><h2>Methods and specifications</h2>'+listing([resources[3],resources[9]])+'<div class="actions">'+txtlink('Propose a method','/rfc/')+'</div></section>','Research')
page('/research/oscillator/','Energy in a simulated spring','Compare two numerical integrators and download their energy errors over six periods.',Path('content/oscillator.html').read_text(),'Experiment','<link rel="stylesheet" href="/assets/oscillator.css"><script defer src="/assets/oscillator.js"></script>')
import io,zipfile
bundle=io.BytesIO()
with zipfile.ZipFile(bundle,'w') as archive:
    for fn in ('LICENSE','README.md','pairs.py','synthetic.csv','test_pairs.py'):
        archive.writestr(zipfile.ZipInfo('pairs/'+fn),Path('tools/pairs',fn).read_bytes())
write('/research/pairs/alephn-pairs.zip',bundle.getvalue())
write('/research/pairs/synthetic.csv',Path('tools/pairs/synthetic.csv').read_bytes())
reading('/research/pairs/','Research tool','AlephN Pairs','Compare success rates in matched trials. Pairs reports missing observations, service errors and how much either could change the result.',[
 ('example','A result that could reverse','<p>In the synthetic example, five trials have a score in both conditions. A succeeds twice and B succeeds three times. On those trials B leads by 20 percentage points.</p><p>Three more pairs have missing scores. Give each missing score its best or worst possible value and the difference across all eight pairs ranges from −12.5 to +25 points. With the observations available, even the direction is uncertain.</p>'+downloads('Synthetic data','/research/pairs/synthetic.csv')),
 ('use','Run the tool','<p>Unzip the download and open the pairs directory. Run the following command with Python 3.10 or newer. No additional packages are needed.</p><pre>python3 pairs.py synthetic.csv A B --vary plan</pre><p>Add <code>--json</code> for machine-readable output. Run <code>python3 -m unittest -v test_pairs</code> to check the installation.</p>'),
 ('method','Prepare your own data','<p>Use the <a href="/research/evaluation/">evaluation protocol</a> to define success before testing. Match the task, prompt set version, criterion and trial. Specify one factor to vary and hold other settings fixed. Score successes as 1 and failures as 0. Record a service error separately.</p><p>Pairs estimates a conservative 95% interval assuming independent tasks. Repeated trials for one task can be related. The separate missing-score range covers observed keys only. Compare them with the planned trials to find pairs that are missing entirely.</p>'),
 ('terms','Use and distribution','<p>The code, sample, documentation and tests in this download use <a href="/licenses/arl-1.0">ARL 1.0</a>. Check eligibility before use and keep the included notices when redistributing. The example uses synthetic data.</p>')
],(3,7),'<div class="wrap shelf">'+button('Download Pairs · ZIP','/research/pairs/alephn-pairs.zip','primary','file',True)+'</div>')
write('/research/evaluation/observations.csv','run_id,utc_time,condition,plan,advertised_model,reported_model,region,task_id,prompt_set_version,settings,tool_access,trial,criterion,score,latency_ms,error_code,public_evidence_ref,notes\n')
reading('/research/evaluation/','Research method','Evaluating model capabilities','A repeatable comparison for users with authorized access to an AI service. This protocol describes a method and contains no results for any provider.',[
 ('claim','Write down the claim','<p>Archive the public description of the service, including plan, model label, dates, limits and routing disclosures. State a testable claim before collecting answers. For example, “Both plans can accept the advertised input length under the same settings.”</p>'),
 ('test','Define the comparison','<p>Choose two permitted conditions and change one factor at a time. Fix the prompt set, input length, tools, conversation state, sampling settings where available, and scoring rubric. Use materials you have permission to share.</p><p>For a context test, place a unique string at a recorded position in a document you create. Define an exact match as success. Include a short document as a control and vary the string between paired trials.</p>'),
 ('record','Record each trial','<p>Interleave the conditions. Use the same number of trials per task and condition. Log UTC timestamps, displayed model, tool availability, settings and errors separately. Remove access credentials and personal data. Store raw material separately and use references in the CSV.</p>'+downloads('Blank observation log','/research/evaluation/observations.csv')),
 ('report','Report what changed','<p>Show both the number of successes and the total trials for each condition. Report paired differences and uncertainty. Separate rate limits and service errors from incorrect answers. Repeat the comparison in another time window.</p><p>State what you could not observe. Variability, changed defaults or tool availability can explain differences. A lower score alone cannot establish hidden routing or a provider’s intent.</p>'),
 ('review','Connect evidence to a clause',f'<p>Compare the observations with {ref("4-e","Section 4(e)")} and {ref("4-g","Section 4(g)")}. Identify the representation that may have been misleading and preserve evidence against the claim as well as evidence for it.</p>')
],(8,7,2))
reading('/principles/','About AlephN','Our principles',principle,[
 ('freedom-to-learn','Protect independent inquiry','<p>We learn from the code, papers and tools that others share. People who build on our work should be free to test it, publish their findings and develop competing tools.</p><p>When we consider a safety restriction, we ask what harm it would prevent and whether we would apply the same rule to our own team under comparable conditions.</p>'),
 ('methods','Make results reproducible','<p>State the assumptions and publish the inputs alongside the result. Where an exact solution exists, give readers a way to compare it with the calculation.</p>'),
 ('review','Keep a record of changes','<p>Keep earlier versions available. Document the reason for a change, the alternatives considered and its effect on existing users. A <a href="/rfc/">request for comments</a> records that discussion.</p>'),
 ('entity','Identify who makes each decision','<p>Authors define the scope of their work. Maintainers document decisions and corrections. Each project decides which licenses it can offer and which rights it can enforce.</p>'),
 ('research','Make independent checks possible','<p>Specify enough detail for another team to repeat a trial or write its own implementation. Include failed attempts and explain which observations are missing.</p>'),
 ('competition','Use the same test for each alternative','<p>Keep the inputs and scoring rules fixed. When conditions differ, name the difference and explain why it matters.</p>'),
 ('safety','Limit what is collected','<p>Share enough evidence to test a claim. Remove personal details and confidential material before posting a report. Use a synthetic example where it illustrates the same problem.</p>'),
 ('transparency','Report uncertainty','<p>Explain which assumptions could change a conclusion. If a claim depends on missing information, say what evidence would settle it.</p>'),
 ('group','Credit the people behind the work','<p>Preserve copyright notices, cite the version you used and distinguish your modifications from the material you received.</p>'),
 ('effect','Review the practical effect','<p>Test an interpretation against a concrete example. For the seven principles specific to the AlephN Reciprocal License, see <a href="/rfc/0001/#seven-principles">RFC 0001</a>.</p>')
],(4,5))
page('/rfc/','Requests for comments','The public design record for AlephN documents.',intro('Governance','Requests for comments','An RFC records a problem, the options considered and the reasons for a proposed solution. The applicable license text governs permissions.')+'<section class="wrap shelf">'+listing([resources[4]])+'<div class="actions">'+button('Prepare a review','/participate/','primary')+downloads('Proposal template','/rfc/TEMPLATE.md')+txtlink('How changes are reviewed','/governance/')+'</div></section>','Governance')
write('/rfc/TEMPLATE.md',Path('content/TEMPLATE.md').read_bytes())
write('/rfc/0001/RFC-0001.md',Path('content/RFC-0001.md').read_bytes())
def rfc_sections():
    # Only paragraphs, bullet lists, headings and HTTPS links are used in RFC 0001.
    groups=Path('content/RFC-0001.md').read_text().split('\n## ')[1:]
    for group in groups:
        heading,paragraphs=group.strip().split('\n\n',1)
        html=''
        for paragraph in paragraphs.split('\n\n'):
            text=re.sub(r'\[([^\]]+)\]\((https://[^)]+)\)',r'<a href="\2">\1</a>',e(paragraph))
            text=text.replace('href="https://alephn.org/','href="/')
            if text.startswith('### '):html+='<h3>'+text[4:]+'</h3>'
            elif text.startswith('- '):html+='<ul>'+''.join('<li>'+line[2:]+'</li>' for line in text.splitlines())+'</ul>'
            else:html+='<p>'+text+'</p>'
        yield re.sub('[^a-z0-9]+','-',heading.lower()),e(heading),html
reading('/rfc/0001/','RFC 0001 · Informational','Why ARL 1.0 uses entity-level eligibility','Design record for the AlephN Reciprocal License. The designated English license governs. This record adds no conditions.',list(rfc_sections()),(0,2,9),'<div class="wrap shelf">'+downloads('RFC 0001 · Markdown','/rfc/0001/RFC-0001.md')+'</div>')
reading('/governance/','Organization','Governance','AlephN records significant changes to software, specifications and licenses in public requests for comments (RFCs). Each proposal explains who would be affected and why the change matters.',[
 ('roles','Responsibilities','<p>Maintainers prepare releases and preserve the review record. Contributors describe how to reproduce a result and disclose relevant interests. Each project decides what it has authority to license. Only a rights holder or an authorized party can grant separate permission.</p>'),
 ('review','From proposal to release','<ol><li>Write a proposal with a specific problem, an example and a testable outcome. Open one thread in <a href="https://github.com/alephn-org/rfcs/discussions">RFC Discussions</a>, the designated public review forum.</li><li>Record the RFC number, review period and affected versions. Include alternative designs, costs, counterexamples and any unresolved objections.</li><li>Publish the decision, date and rationale. Mark the proposal accepted, deferred, declined or withdrawn.</li><li>Freeze an accepted version with its changes and links to the discussion. Preserve previous versions. Use the same process for substantial guidance changes.</li></ol>'+downloads('Proposal template','/rfc/TEMPLATE.md')),
 ('limits','Evidence and authority',f'<p>AlephN publishes criteria and reproducible tools. It maintains no blacklist and has no general authority to represent licensors, investigate private disputes or decide which companies may use a project. Sections {ref(10,"10")} and {ref(11,"11")} describe these limits. A formal notice goes to the relevant party under {ref(8)}.</p>'),
 ('review-law','Independent legal review','<p>Before recommending broad commercial adoption, we require independent legal review of affiliate treatment, cross-border enforceability and competition law. <a href="/rfc/0001/#unresolved-legal-and-practical-risks">RFC 0001</a> documents these open questions. This publication makes no claim of a completed review.</p>'),
 ('version','Version integrity','<p>Each release identifies the controlling text. Revisions to rights or obligations require a separate version. Compare your copy against the <a href="https://github.com/alephn-org/licenses/releases/tag/v1.0.0">published release</a> and retain the version supplied with the project.</p>'+txtlink('View checksums',arl+'/SHA256SUMS'))
],(4,0))
reviewform=saver('Download review','alephn-review.md',
 '<label>Document<select name="Document"><option>ARL 1.0</option><option>RFC 0001</option><option>Governance</option><option>License directory</option></select></label>'+
 field('Clause or heading','Reference','Section 5(f)')+field('What happened?','Scenario','Describe the facts and sources.',True)+field('How do you read this passage?','Reading','Include an alternative interpretation or counterexample.',True)+field('Suggested resolution','Proposal','State the requested clarification and its likely effects.',True,False)+field('Relevant interests (optional)','Interests','Organization, funding or other connection',False,False))
write('/participate/review.md','# AlephN document review\n\n'+''.join('## '+x+'\n\n' for x in ['Document and version','Clause or heading','Scenario and evidence','Reading and counterexample','Suggested resolution and effects','Relevant interests']))
reading('/participate/','Participate','Review a document','Write a review that another reader can reproduce. The form creates a Markdown file on your device.',[
 ('prepare','Choose a passage','<p>Use the link on a section heading or clause label to cite the exact text. Describe a scenario that could produce two different readings. Remove personal information, credentials and confidential details before sharing.</p>'+downloads('Blank review template','/participate/review.md')),
 ('form','Write your review',localnote('AlephN receives no copy.')+reviewform),
 ('share','Public review','<p>Use <a href="https://github.com/alephn-org/rfcs/discussions">RFC Discussions</a> as the single official forum for public review and feedback. Search for an existing thread and include the relevant version, evidence and proposed change. The form only downloads your note. Send rights requests and legal notices directly to the appropriate party.</p>')
],(4,0,6))
reading('/about/','Independent Technology Initiative','About AlephN','AlephN is an independent technology initiative. We develop software, write technical specifications and maintain public licenses.',[
 ('why','What we work on','<p>We start with a problem that people encounter in practice. A maintainer releasing software, for example, may want to allow commercial reuse while requiring changes to certain files to remain public. Our <a href="/licenses/choose/">license guide</a> turns questions like this into a short list of terms to compare.</p>'),
 ('work','Proposing a project','<p>We welcome proposals across engineering disciplines, from a file format to a hardware interface. Describe what is difficult today, give a small example and explain how someone else could test the proposed solution. The <a href="/rfc/">RFC process</a> gives contributors a place to discuss alternatives.</p>'),
 ('licensing','Public licensing','<p>We maintain the <a href="/licenses/arl-1.0">AlephN Reciprocal License</a>. Its <a href="/rfc/0001/">design record</a> explains the eligibility rules and the legal questions that remain open. The <a href="https://github.com/alephn-org/licenses/releases/tag/v1.0.0">versioned release</a> contains the English text and checksums.</p>'),
 ('name','Why ℵₙ?','<p>In set theory, ℵ<sub>0</sub> is the size of the natural numbers. Each successive aleph denotes a larger infinite cardinal.</p><div class="sequence"><math aria-label="Aleph zero is less than aleph one, which is less than aleph two, and so on"><msub><mi>ℵ</mi><mn>0</mn></msub><mo>&lt;</mo><msub><mi>ℵ</mi><mn>1</mn></msub><mo>&lt;</mo><msub><mi>ℵ</mi><mn>2</mn></msub><mo>&lt;</mo><mo>⋯</mo></math></div><p>The open index <i>n</i> in our <a href="/brand/">symbol</a> stands for the next question. It gives us our motto, <em>Knowledge without bounds.</em></p>'),
 ('independence','How we work','<p>Readers can propose a change or report a problem in <a href="https://github.com/alephn-org/rfcs/discussions">public discussions</a>. We record substantive decisions in <a href="/rfc/">requests for comments</a> and preserve earlier releases so that a result or a clause can be traced to its source.</p><p><a href="/governance/">Governance</a> · <a href="/principles/">Principles</a> · <a href="https://github.com/alephn-org">GitHub</a> · <a href="mailto:contact@alephn.org">contact@alephn.org</a></p>')
],(6,0,4))

page('/brand/','Brand assets','Download the AlephN symbol, seal and wordmark.',intro('Organization','Brand assets','The AlephN symbol pairs the mathematical aleph with a lowercase italic n. The same two characters sit at the center of the seal.')+f'''
<div class="wrap brandarea">
<figure class="seal"><div><img src="/assets/seal.svg" alt="Twenty-two rotated ellipses around an aleph with subscript n"></div><figcaption>Seal</figcaption><div class="actions">{downloads('SVG','/assets/seal.svg')}{downloads('PNG','/assets/seal.png')}</div></figure>
<figure class="symbol"><div><img src="/assets/alephn.svg" alt="Aleph with a lowercase italic n as its subscript"></div><figcaption>Symbol</figcaption><div class="actions">{downloads('SVG','/assets/alephn.svg')}{downloads('PNG','/assets/alephn.png')}</div></figure>
<figure class="word"><div><img src="/assets/logo.svg" alt="AlephN wordmark with the symbol on the left"></div><figcaption>Wordmark</figcaption><div class="actions">{downloads('SVG','/assets/logo.svg')}{downloads('PNG','/assets/logo.png')}</div></figure></div>
<div class="wrap splitsheet"><div><h2>Using the marks</h2><p>Use the seal on covers and at display sizes. Its 22 ellipses share a center. Each successive ellipse turns through 9° as both semi-axes grow by 3.7 units.</p><p>Use the symbol for avatars and the <a href="/assets/favicon.svg" download>small icon</a> for browser tabs. Keep the subscript visible. Use the wordmark for page headers and write AlephN with a capital A and N.</p><p>Read about <a href="/about/#name">the name</a>. Please avoid uses that imply endorsement by AlephN.</p></div><aside><div class="label">Identity palette</div><p>Ink &nbsp; #191919<br>Slate &nbsp; #64748B<br>Paper &nbsp; #F7F6F2</p></aside></div>''')
page('/search/','Document index','Find licenses, proposals, guidance and individual sections of ARL 1.0.',intro('Directory','Document index','Search by topic, license ID or clause. Try “patents”, “Apache-2.0” or “5(f)”.')+'<div class="wrap directory"><div class="find">'+ic('search')+'<input aria-label="Search documents" type="search" placeholder="Search documents" autocomplete="off"></div><div class="results" aria-live="polite"></div><noscript>'+listing([row for row in resources if not row[-1].startswith("/research/")])+'</noscript></div>',indexable=False)
page('/404.html','Page unavailable','The requested page could not be located.',intro('404','Page unavailable','Check the address or search the documents for the clause you need.')+'<div class="wrap shelf">'+button('Document index','/search/','primary')+' '+txtlink('Home','/')+'</div>',indexable=False)
write(arl+'/index.html',(out/'licenses/arl-1.0.html').read_bytes())
write('/assets/index.json',json.dumps(index,ensure_ascii=False,separators=(',',':')))
write('/sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{home}{u}</loc></url>\n' for u in urlset)+'</urlset>')
write('/robots.txt','User-agent: *\nAllow: /\nSitemap: https://alephn.org/sitemap.xml\n')
essay_inline_policy=f"""/public/why-arl.html
  ! Content-Security-Policy
  Content-Security-Policy: default-src 'none'; img-src data:; script-src 'sha256-{base64.b64encode(sha256(essay_js.encode()).digest()).decode()}'; style-src 'sha256-{base64.b64encode(sha256(essay_css.encode()).digest()).decode()}'; base-uri 'none'; form-action 'none'; object-src 'none'; connect-src 'none'; frame-ancestors 'none'
"""
write('/_headers','''/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=()
  Content-Security-Policy: default-src 'self'; img-src 'self' data:; base-uri 'none'; form-action 'none'; object-src 'none'
/arl.sh
  Content-Type: text/plain; charset=utf-8
/arl.ps1
  Content-Type: text/plain; charset=utf-8
/arl.bat
  Content-Type: application/octet-stream
  Content-Disposition: attachment; filename="arl.bat"
/SCRIPT-SHA256SUMS
  Content-Type: text/plain; charset=utf-8
/licenses/arl-1.0/SHA256SUMS
  Content-Type: text/plain; charset=utf-8
/licenses/arl-1.0/legalcode.txt
  Content-Type: text/plain; charset=utf-8
'''+essay_inline_policy)
print('Built',len(urlset),'pages plus 404 and',len(index),'search entries')
