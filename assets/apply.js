(() => {
  const area=document.querySelector('.install');
  if(!area)return;
  const command=document.getElementById('arlCommand');
  const prefixes={
    unix:'curl -fsSL https://alephn.org/arl.sh | sh -s -- ',
    windows:'& ([scriptblock]::Create((curl.exe -fsSL https://alephn.org/arl.ps1 | Out-String))) '
  };
  let os='unix',action='new-md';
  function paint(){
    for(const b of area.querySelectorAll('button[data-os],button[data-action]'))
      b.setAttribute('aria-pressed',String(b.dataset.os===os || b.dataset.action===action));
    command.textContent=prefixes[os]+action;
    const note=document.getElementById('mode-help');
    note.classList.toggle('warning',action==='replace');
    note.textContent=action==='replace'
      ?'Check the filename and your rights first. Type REPLACE to save a backup and apply ARL 1.0.'
      :'Creates '+(action==='new-md'?'LICENSE.md':'LICENSE')+' only if the project has no existing license.';
  }
  area.addEventListener('click',e=>{
    const {os:system,action:operation}=e.target.dataset;
    if(!system&&!operation)return;
    os=system||os;
    action=operation||action;
    paint();
  });
  paint();
})();
