"""Build a double-clickable preview with working local navigation, search and downloads."""
from pathlib import Path
from urllib.parse import urlsplit
import json, os, re, shutil, sys

source=Path("dist").resolve()
dest=Path(sys.argv[1] if len(sys.argv)>1 else "preview").resolve()
if dest==source or dest.is_relative_to(source) or source.is_relative_to(dest):
    raise ValueError("Choose a new directory outside dist")
shutil.copytree(source,dest)
assets=dest/'assets'
js=assets/'site.js'
js.write_text(js.read_text().replace('const sitePath=path=>path;',"""function sitePath(path){
  if(!path.startsWith('/'))return path;
  const url=new URL(path,'https://alephn.org');
  return window.previewBase+url.pathname.slice(1)+(url.pathname.endsWith('/')||url.pathname==='/licenses/arl-1.0'?(url.pathname.endsWith('/')?'':'/')+'index.html':'')+url.search+url.hash;
}"""))
(assets/'local.js').write_text('window.offlineIndex='+(assets/'index.json').read_text()+';\nwindow.offlineLicense='+json.dumps((dest/'licenses/arl-1.0/legalcode.txt').read_text())+';\n')
for path in dest.rglob('*.html'):
    prefix=os.path.relpath(dest,path.parent)+'/'
    def local(m):
        href=urlsplit(m[2])
        target=dest/href.path[1:]
        if target.is_dir():target=target/'index.html'
        if not target.is_file(): raise ValueError(m[2])
        return m[1]+'="'+os.path.relpath(target,path.parent)+('?'+href.query if href.query else '')+('#'+href.fragment if href.fragment else '')+'"'
    revised=path.read_text().replace('<script defer src="/assets/site.js">','<script>window.previewBase="'+prefix+'"</script><script defer src="/assets/local.js"></script><script defer src="/assets/site.js">')
    path.write_text(re.sub(r'(href|src)="(/[^"]*)"',local,revised))
print('Preview ready',dest/'index.html')
