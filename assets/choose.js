'use strict';
(() => {
  const find=id=>document.getElementById(id);
  const el=(tag,txt,cl)=>{
    const n=document.createElement(tag);
    if(txt!==undefined)n.textContent=txt;
    if(cl)n.className=cl;
    return n;
  };
  function act(txt,fn,cl=''){
    const b=el('button',txt,cl);
    b.type='button';
    b.onclick=fn;
    return b;
  }
  const anchor=(txt,href,cl='textlink')=>{
    const a=el('a',txt,cl);
    a.href=href.startsWith('/')?sitePath(href):href;
    return a;
  };
  const labels={commercial:'Commercial use',source:'Source obligations',network:'Network services',patent:'Patent grant',distribution:'Distribution'};
  const origins={OSI:'OSI directory',SPDX:'SPDX addition',Other:'Content & data',Service:'Service terms · No OSI approval',AlephN:'AlephN · No OSI approval'};
  const map=new Map(catalog.map(o=>[o.id,o]));
  const params=new URLSearchParams(location.search);
  const unique=ids=>[...new Set(ids.filter(id=>map.has(id)))].slice(0,4);
  let selected=unique((params.get('compare')||'').split(','));
  let page=0;
  const views=['tree','catalog','compare'];
  let current='tree';
  const historical=new Set(['Legacy','Retired','Superseded','Project-specific']);
  const allLeaves=[...document.querySelectorAll('.leaf')];
  const examplesById=new Map(allLeaves.map(a=>[a.dataset.id,a.dataset.example]));
  const picker=find('licenseDetail');
  const oldPaths=[
    ['MIT','Apache-2.0','MPL-2.0','LGPL-3.0-only','GPL-3.0-only'],
    ['AGPL-3.0-only','GPL-3.0-only','Apache-2.0'],
    ['ARL-1.0','AGPL-3.0-only','Apache-2.0'],
    ['CC-BY-4.0','CC-BY-SA-4.0','ODbL-1.0','CC0-1.0'],
    ['CERN-OHL-P-2.0','CERN-OHL-W-2.0','CERN-OHL-S-2.0','OFL-1.1']
  ];
  const info=o=>[o.family,o.status===o.family?'':o.status,origins[o.origin]].filter(Boolean).join(' · ');
  function sourceLink(o){return anchor('Read terms ↗',o.url)}
  function updateURL(fragment=location.hash || (selected.length ? '#'+current : '')){
    const url=new URL(location.href);
    url.search='';
    if(current==='tree' && activePanel.id!=='flow-software')url.searchParams.set('material',activePanel.id.slice(5));
    if(current==='catalog' && q.value.trim())url.searchParams.set('q',q.value.trim());
    if(selected.length)url.searchParams.set('compare',selected.join(','));
    url.hash=fragment==='#tree' && current==='catalog'?'#catalog':fragment;
    if(location.protocol!=='file:')history.replaceState(null,'',url);
    return url;
  }
  function showComparison(ids){
    selected=unique(ids);
    refresh();
    showView('compare');
  }
  function matrix(){
    const wrap=find('matrix'), list=selected.map(id=>map.get(id));
    wrap.replaceChildren();
    wrap.hidden=!list.length;
    find('nChosen').textContent=' ('+list.length+')';
    find('nChosen').hidden=!list.length;
    find('suggestions').hidden=!!list.length;
    document.querySelector('#compare .tools').hidden=!list.length;
    find('goCompare').hidden=!list.length;
    find('treeCompare').textContent='Compare ('+list.length+'/4)';
    find('basket').hidden=!list.length;
    find('goCompare').textContent='Compare ('+list.length+'/4)';
    const reuse=list.length===3 && ['MIT','Apache-2.0','ARL-1.0'].every(id=>selected.includes(id));
    find('compareNote').textContent=reuse?
      'All three allow eligible developers to sell software without publishing its source. MIT requires notices. Apache 2.0 and ARL include express patent grants with different scopes. ARL also sets eligibility rules for general-purpose AI providers and certain affiliates.':
      list.length?'Check each original text for definitions, exceptions and version terms.':'Choose a comparison below, or add licenses from the tree.';

    if(!list.length)return;
    const table=el('table'),head=table.createTHead().insertRow();
    const first=el('th','Terms');first.scope='col';head.append(first);
    for(const o of list){
      const th=el('th');th.scope='col';
      th.append(el('strong',o.id),el('small',o.name),el('small',info(o)),sourceLink(o),act('Remove',()=>toggle(o.id)));
      head.append(th);
    }
    const body=table.createTBody();
    for(const [key,title] of Object.entries(labels)){
      const tr=body.insertRow(),th=el('th',title);th.scope='row';tr.append(th);
      for(const o of list)tr.insertCell().textContent=o[key];
    }
    wrap.append(table);
  }
  function toggle(id){
    if(selected.includes(id))selected=selected.filter(k=>k!==id);
    else if(selected.length<4)selected.push(id);
    else {say('Remove a selection before adding another.');return}
    refresh();
  }
  const perPage=12, keys=['family','origin','status'];
  const q=find('qLicense');
  function rows(){
    const query=q.value.toLowerCase().trim().split(/\s+/);
    const matches=catalog.filter(o=>keys.every(k=>!find('l'+k).value||o[k]===find('l'+k).value)&&query.every(w=>Object.values(o).join(' ').toLowerCase().includes(w)||(o.id==='ARL-1.0'&&'licenseref-alephn-arl-1.0'.includes(w))));
    const term=q.value.trim().toLowerCase();
    if(term){
      const rank=o=>o.id.toLowerCase()===term?0:o.id.toLowerCase().startsWith(term)?1:o.name.toLowerCase().includes(term)?2:3;
      matches.sort((a,b)=>rank(a)-rank(b));
    }
    const max=Math.ceil(matches.length/perPage);
    page=Math.max(0,Math.min(page,max-1));
    const start=page*perPage, view=matches.slice(start,start+perPage);
    find('nMatch').textContent=(view.length?(start+1)+'–'+(start+view.length):'0')+' of '+matches.length;
    const entries=find('entries');
    entries.replaceChildren();
    if(!matches.length)entries.append(el('p','No matches. Try a shorter term or clear the filters.'));
    for(const o of view){
      const row=el('div',undefined,'entry'),d=el('details'),summary=el('summary');
      summary.append(el('strong',o.id),el('span',o.name),el('small',info(o)));
      const dl=el('dl');
      for(const [key,title] of Object.entries(labels))dl.append(el('dt',title),el('dd',o[key]));
      d.append(summary,dl,sourceLink(o));
      const add=act('',()=>toggle(o.id),'btn');
      add.dataset.pick=o.id;
      row.append(d,add);
      entries.append(row);
    }
    function jump(n){page=n;rows();find('catalog').scrollIntoView()}
    const p=find('pages');
    p.replaceChildren();
    if(max>1){
      const prev=act('← Previous',()=>jump(page-1)),next=act('Next →',()=>jump(page+1));
      prev.disabled=!page;next.disabled=page>=max-1;
      p.append(prev,el('span',(page+1)+' / '+max),next);
    }
    picks();
  }
  function picks(){
    for(const box of ['picked','treePicks']) find(box).replaceChildren(...selected.map(id=>{
      const b=act(id+' ×',()=>toggle(id));
      b.setAttribute('aria-label','Remove '+id);return b;
    }));
    for(const b of document.querySelectorAll('#catalog [data-pick]')){
      const on=selected.includes(b.dataset.pick);
      b.textContent=on?'✓ Added':'+ Add';
      b.setAttribute('aria-pressed',String(on));
      b.setAttribute('aria-label',(on?'Remove ':'Add ')+b.dataset.pick);
    }
  }
  for(const key of keys){
    const filter=find('l'+key);
    for(const text of [...new Set(catalog.map(o=>o[key]))].sort())filter.add(new Option(key==='origin'?origins[text]:text,text));
    filter.onchange=()=>{page=0;rows()};
  }
  q.oninput=()=>{page=0;rows();updateURL('#catalog')};
  q.value=params.get('q')||'';
  find('resetFilters').onclick=()=>{
    q.value='';
    keys.forEach(k=>find('l'+k).value='');
    page=0;rows();updateURL('#catalog');q.focus();
  };
  find('clearCompare').onclick=()=>{selected=[];refresh()};
  find('copyCompare').onclick=()=>{
    const url=updateURL('#compare');
    copy(location.protocol==='file:'?'https://alephn.org/licenses/choose/'+url.search+url.hash:url.href);
  };
  find('downloadCompare').onclick=()=>{
    const columns=['id','name','family','status','origin',...Object.keys(labels),'url'];
    const records=selected.map(id=>columns.map(k=>k==='url'?new URL(map.get(id).url,'https://alephn.org').href:map.get(id)[k]));
    save('license-comparison.csv',[columns,...records].map(row=>row.map(x=>'"'+x.replaceAll('"','""')+'"').join(',')).join('\r\n')+'\r\n');
  };
  function controls(id){
    const active=selected.includes(id);
    const b=act(active?'Remove from comparison':'Add to comparison',()=>{
      if(!selected.includes(id)&&selected.length===4){say('Remove a selection first.');return}
      toggle(id);
      picker.close();
    },'btn primary');
    if(selected.length===4&&!active){b.disabled=true;b.textContent='Four licenses selected'}
    return b;
  }
  function describe(id){
    const o=map.get(id);
    if(!o)return;
    find('detailTitle').textContent=id;
    find('detailName').textContent=o.name;
    const body=find('detailBody'),actions=find('detailActions');
    body.replaceChildren(el('p',info(o),'provenance'));
    if(examplesById.has(id)){
      const scenario=el('div',undefined,'scenario');
      scenario.append(el('strong','When to choose '+id),el('p',examplesById.get(id)));
      body.append(scenario);
    }
    if(historical.has(o.status))body.append(el('p','Check the exact license notice in the original project before relying on this entry.','notice'));

    const dl=el('dl');
    for(const [key,title] of Object.entries(labels))dl.append(el('dt',title),el('dd',o[key]));
    body.append(dl);
    actions.replaceChildren(controls(id),sourceLink(o));
    if(id==='ARL-1.0')actions.append(anchor('Apply ARL','/guide/#apply'));
    picker.showModal();
    body.scrollTop=0;
  }
  find('closeDetail').onclick=()=>picker.close();
  picker.addEventListener('click',event=>{if(event.target===picker){
    const r=picker.getBoundingClientRect();
    if(event.clientX<r.left||event.clientX>r.right||event.clientY<r.top||event.clientY>r.bottom)picker.close();
  }});
  function refresh(){
    matrix();picks();
    for(const button of document.querySelectorAll('[data-select]')){
      const id=button.dataset.select,active=selected.includes(id);
      button.setAttribute('aria-pressed',String(active));
      button.setAttribute('aria-label',(active?'Remove ':'Add ')+id+(active?' from comparison':' to comparison'));
      button.textContent=active?'✓':'+';
      button.closest('.node').classList.toggle('is-picked',active);
    }
    updateURL();
  }
  for(const a of allLeaves){
    const id=a.dataset.id;
    const node=el('div',undefined,'node');
    a.replaceWith(node);
    a.setAttribute('aria-haspopup','dialog');
    a.onclick=event=>{
      if(event.ctrlKey||event.metaKey||event.shiftKey||event.altKey)return;
      event.preventDefault();describe(id);
    };
    const add=act('+',()=>toggle(id),'add-leaf');
    add.dataset.select=id;
    node.append(a,add);
  }
  // Each answer links to its own child. Any visible branch can be explored.
  const panels=[...document.querySelectorAll('.flow-panel')];
  const materialButtons=[...document.querySelectorAll('[data-material]')];
  const reset=find('resetPath');
  let activePanel=panels[0];
  const svgNS='http://www.w3.org/2000/svg';
  const direct=(node,selector)=>node.querySelector(':scope > '+selector);
  const plotOf=panel=>panel.querySelector('.flow-plot');
  function drawTree(){
    const plot=plotOf(activePanel);
    if(current!=='tree'||!plot.clientWidth||activePanel.id==='flow-software')return;
    const layer=plot.querySelector('svg');
    if(window.matchMedia('(max-width: 959px)').matches){layer.replaceChildren();return}
    const rect=plot.getBoundingClientRect();
    const center=element=>{
      const r=element.getBoundingClientRect();
      return {x:r.left+r.width/2-rect.left,y:r.top+r.height/2-rect.top,top:r.top-rect.top};
    };
    const paths=[];
    for(const arm of plot.querySelectorAll('div.choice')){
      const start=center(direct(arm.parentElement,'.question'));
      const target=direct(arm,'.node')||direct(arm,'.decision-point > .question');
      const end=center(target);
      const p=document.createElementNS(svgNS,'path');
      const x=end.x,y=end.top-2;
      p.setAttribute('d','M'+start.x+' '+start.y+'H'+x+'V'+y+'m-4 -6l4 6 4 -6');
      p.setAttribute('class',[...arm.classList].filter(c=>c!=='choice').join(' '));
      paths.push(p);
    }
    layer.replaceChildren(...paths);
  }
  function clearRoute(){
    for(const n of activePanel.querySelectorAll('.on-route,.off-route,.next-step')){
      n.classList.remove('on-route','off-route','next-step');
    }
    for(const b of activePanel.querySelectorAll('.answer,.sw-pick'))b.setAttribute('aria-pressed','false');
    reset.disabled=true;
    find('pathStatus').textContent='';
  }
  function route(arm,focusNext){
    clearRoute();
    const options=[...arm.querySelectorAll(':scope > .node')];
    const target=options[0]||direct(arm,'.decision-point');
    const next=direct(target,'.leaf')||direct(target,'.question');
    for(const item of options.length?options:[target])item.classList.add('next-step');
    const result=direct(target,'.leaf');
    find('pathStatus').textContent=result ?
      'Start with '+options.map(item=>direct(item,'.leaf').dataset.id).join(' or ') :
      next.innerText||next.textContent;
    for(let n=arm;n;n=n.parentElement.closest('.choice')){
      n.classList.add('on-route');
      direct(n,'.answer').setAttribute('aria-pressed','true');
      const other=direct(n.parentElement,n.classList.contains('yes')?'.no':'.yes');
      other.classList.add('off-route');
    }
    for(const b of activePanel.querySelectorAll('.sw-pick')){
      b.setAttribute('aria-pressed',String(!!activePanel.querySelector('.sw-root > .'+b.dataset.branch+'.on-route')));
    }
    reset.disabled=false;
    drawTree();
    if(focusNext){
      next.focus({preventScroll:true});
      next.scrollIntoView({block:activePanel.id==='flow-software'?'center':'nearest',inline:'nearest'});
    }
  }
  reset.onclick=()=>{
    clearRoute();drawTree();
    const first=activePanel.querySelector('.question');
    first.focus({preventScroll:true});
    first.scrollIntoView({block:'nearest'});
  };
  function switchMaterial(material){
    clearRoute();
    for(const b of materialButtons)b.setAttribute('aria-pressed',String(b.dataset.material===material));
    for(const p of panels){
      p.hidden=p.id!=='flow-'+material;
      if(!p.hidden)activePanel=p;
    }
    drawTree();
  }
  for(const panel of panels){
    const plot=plotOf(panel);
    if(panel.id!=='flow-software'){
      const layer=document.createElementNS(svgNS,'svg');
      layer.setAttribute('aria-hidden','true');
      layer.classList.add('flow-lines');
      plot.prepend(layer);
    }
    for(const q of plot.querySelectorAll('.question'))q.tabIndex=-1;
    for(const b of plot.querySelectorAll('.answer'))b.onclick=()=>route(b.parentElement,true);
    if(panel.id==='flow-software'){
      const root=plot.querySelector('.sw-root');
      const buttons=el('div',undefined,'sw-branches');
      buttons.setAttribute('role','group');
      buttons.setAttribute('aria-labelledby','software-q1');
      for(const arm of root.querySelectorAll(':scope > .choice')){
        const answer=direct(arm,'.answer');
        const button=act(answer.textContent,()=>route(arm,true),'sw-pick');
        button.dataset.branch=arm.classList.contains('yes')?'yes':'no';
        button.setAttribute('aria-controls',direct(arm,'.decision-point > .question').id);
        button.setAttribute('aria-pressed','false');
        buttons.append(button);
      }
      root.querySelector('.question').after(buttons);
    }
    for(const leaf of plot.querySelectorAll('.leaf')){
      leaf.addEventListener('click',event=>{
        if(!event.ctrlKey&&!event.metaKey&&!event.shiftKey&&!event.altKey)route(leaf.closest('.choice'),false);
      });
    }
  }
  for(const b of materialButtons)b.onclick=()=>{
    switchMaterial(b.dataset.material);
    updateURL('#tree');
  };
  if('ResizeObserver' in window)new ResizeObserver(drawTree).observe(find('families'));
  window.addEventListener('resize',drawTree);
  if(document.fonts)document.fonts.ready.then(drawTree);
  const requested=materialButtons.find(b=>b.dataset.material===params.get('material'));
  if(requested)switchMaterial(requested.dataset.material);
  function showView(view,move=true){
    current=views.includes(view)?view:'tree';
    for(const v of views)find(v).hidden=v!==current;
    for(const a of document.querySelectorAll('.view-switch a')){
      if(a.dataset.view===current)a.setAttribute('aria-current','page');
      else a.removeAttribute('aria-current');
    }
    if(current==='tree')drawTree();
    if(move){
      updateURL('#'+current);
      document.querySelector('.tree-head').scrollIntoView({block:'start'});
      document.querySelector('.view-switch [aria-current]').focus({preventScroll:true});
    }
  }
  for(const a of document.querySelectorAll('[data-view]'))a.onclick=event=>{
    event.preventDefault();
    showView(a.dataset.view);
    if(a.classList.contains('directory-link'))q.focus({preventScroll:true});
  };
  const examples=document.querySelector('.examples').cloneNode(true);
  find('suggestions').append(examples);
  for(const b of document.querySelectorAll('[data-list]'))b.onclick=()=>showComparison(b.dataset.list.split(','));
  const old=(params.get('path')||'').split('.');
  // Older tree search and wizard links now resolve in the full directory.
  const lookup=params.get('find')||oldPaths[old[0]]?.[old[1]]||'';
  if(lookup)q.value=lookup;
  const hash=location.hash.slice(1);
  showView(lookup && (!hash||hash==='tree')?'catalog':views.includes(hash)?hash:selected.length?'compare':q.value?'catalog':'tree',false);
  rows();refresh();
  if(hash==='sources'){
    find('sources').open=true;
    requestAnimationFrame(()=>find('sources').scrollIntoView());
  }
  window.addEventListener('hashchange',()=>{
    const view=location.hash.slice(1);
    if(views.includes(view))showView(view,false);
  });
})();
