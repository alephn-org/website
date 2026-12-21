'use strict';
const $ = (s, n = document) => n.querySelector(s);
const $$ = (s, n = document) => [...n.querySelectorAll(s)];
const menu = $('.hamb');
function setNav(open) {
  menu.setAttribute('aria-expanded', String(open));
  $('#nav').classList.toggle('open',open);
}
menu.addEventListener('click', () => setNav(menu.getAttribute('aria-expanded') !== 'true'));
document.addEventListener('click',e=>{if(!e.target.closest('.mast'))setNav(false)});
const dialog = $('#search');
const sitePath=path=>path;
let documents;
async function library() {
  if(window.offlineIndex)return window.offlineIndex;
  if(!documents) {
    documents = fetch('/assets/index.json').then(x=>{if(!x.ok) throw new Error('Index unavailable'); return x.json()});
  }
  try { return await documents } catch(err) { documents=null; throw err }
}
function makeElement(tag, text) {
  const el = document.createElement(tag);
  el.textContent = text;
  return el;
}
async function results(parent) {
  const out = $('.results',parent),input = $('input',parent);
  try {
    const items = await library();
    const query = input.value.trim().toLowerCase();
    const words = query.split(/\s+/);
    const rank = x => {
      const f = [x.title,x.type,x.description,x.body].map(str=>str.toLowerCase());
      const weights = words.map(w=>f.findIndex(t=>t.includes(w)));
      return weights.includes(-1) ? -1 : (f[0].split(' · ')[0]===query?100:0) + weights.reduce((v,s)=>v + [12,9,4,1][s],0);
    };
    const found = query ? items.map(x=>[rank(x),x]).filter(pair=>pair[0]>=0).sort((a,b)=>b[0]-a[0]).map(pair=>pair[1]) : items.filter(x=>!x.url.includes('#'));
    
    out.replaceChildren();
    for(const item of found) {
      const a = document.createElement('a');
      a.href=sitePath(item.url);
      a.append(makeElement('small',item.type),makeElement('strong',item.title),makeElement('span',item.description));
      a.addEventListener('click',()=>{if(dialog.open)dialog.close()});
      out.append(a);
    }
    if(!found.length)out.append(makeElement('p','No matching documents. Try “Safety” or “Section 5”.'));
  } catch {
    out.textContent='Search is unavailable. ';
    const a=makeElement('a','Open the license');a.href=sitePath('/licenses/arl-1.0');out.append(a);
  }
}
function openSearch() {
  setNav(false);
  if(!dialog.open)dialog.showModal();
  const input = $('input',dialog);
  input.focus();input.select();results(dialog);
}
$('.searchBtn').addEventListener('click',ev=>{if(!ev.metaKey&&!ev.ctrlKey){ev.preventDefault();openSearch()}});
$('.x').onclick=()=>dialog.close();
dialog.addEventListener('click',ev=>{if(ev.target===dialog) dialog.close()});
document.addEventListener('keydown',ev=>{
  if(ev.key==='Escape') setNav(false);
  if((ev.ctrlKey || ev.metaKey)&&ev.key.toLowerCase()==='k'){ev.preventDefault();openSearch()}
});
for(const el of $$('.directory, #search')) {
  const input = $('input',el);
  input.addEventListener('input',()=>results(el));
  input.addEventListener('keydown',e=>{if(e.key==='Enter') $('.results a',el)?.click()});
  if(el!==dialog)results(el);
}
const toc = $('.toc');
if(toc) {
  const narrow=matchMedia('(max-width:875px)');
  const collapse=()=>{toc.open=!narrow.matches};collapse();narrow.addEventListener('change',collapse);
  const links = $$('a',toc);
  const sections= links.map(link=>document.getElementById(link.hash.slice(1)));
  function highlight() {
    let active=0;
    for(let i=0;i<sections.length;i++)if(sections[i].getBoundingClientRect().top <= 120)active=i;
    links.forEach((el,i)=>{el.classList.toggle('current',i===active);if(i===active)el.setAttribute('aria-current','location');else el.removeAttribute('aria-current')});
  }
  window.addEventListener('scroll',highlight,{passive:true});highlight();
  toc.addEventListener('click',ev=>{if(ev.target.closest('a')&&narrow.matches)toc.open=false});
}
let messageTimer;
function say(text){
  $('#toast').textContent=text;clearTimeout(messageTimer);
  messageTimer=setTimeout(()=>$('#toast').textContent='',2700);
}
function save(name,value){
  const object=URL.createObjectURL(new Blob([value],{type:'text/plain;charset=utf-8'}));
  const tag=document.createElement('a');tag.href=object;tag.download=name;
  document.body.append(tag);tag.click();tag.remove();setTimeout(()=>URL.revokeObjectURL(object),2000);
}
async function copy(value){
  try {await navigator.clipboard.writeText(value);say('Copied to clipboard')}
  catch {
    const field=document.createElement('textarea');field.value=value;document.body.append(field);field.select();
    try { if(!document.execCommand('copy'))throw new Error('Copy failed');say('Copied to clipboard') }
    catch{say('Select the text to copy it manually.')}
    field.remove();
  }
}
for(const btn of $$('[data-copy]')){
  btn.type='button';
  btn.onclick=async()=>{
    let value;
    if(btn.dataset.copy==='license'){
      if(window.offlineLicense)value=window.offlineLicense;
      else try{const res=await fetch('/licenses/arl-1.0/legalcode.txt');if(!res.ok)throw new Error();value=await res.text();if(!value.startsWith('AlephN Reciprocal License'))throw new Error()}
      catch{say('Use Download TXT to get the complete text.');return}
    }else{
      if(btn.form&&!btn.form.reportValidity())return;
      value=$(btn.dataset.copy).textContent;
    }
    await copy(value);
  };
}
const builder=$('#builder');
if(builder) {
  const template=$('#noticeText').textContent;
  builder.elements.year.defaultValue=String(new Date().getFullYear());
  const update=()=>{
    const year=builder.elements.year.value;
    const owner=builder.elements.holder.value.trim();
    builder.elements.holder.setCustomValidity(owner?'':'Enter the copyright holder.');
    $('#noticeText').textContent=template.replace('[yyyy]',()=>year||'[yyyy]').replace('[name]',()=>owner||'[name]');
  };
  builder.oninput=update;
  update();builder.onsubmit=e=>{e.preventDefault();save('NOTICE.txt',$('#noticeText').textContent+'\n')};
}
for(const form of $$('form[data-file]')){
  form.onsubmit=e=>{
    e.preventDefault();
    const record=['# AlephN '+(form.dataset.file.startsWith('exception')?'Section 5 review':'document review'),new Date().toISOString().slice(0,10),'Reference: '+(form.dataset.file.startsWith('exception')?'https://alephn.org/licenses/arl-1.0#section-5':'https://alephn.org/rfc/')];
    for(const [k,v] of new FormData(form)){
      record.push('## '+k,v.trim().replace(/</g,'&lt;').replace(/>/g,'&gt;')||'No entry');
    }
    save(form.dataset.file,record.join('\n\n')+'\n');
  };
}
