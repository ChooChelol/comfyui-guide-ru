// Личный протокол наблюдений 02.03. Включается только в выгрузки журнала, не в ZIP учебных файлов.
const signs=['Цвет фонаря','Фактура дождя','Блики и пересветы'];
const cfgKeys=()=>['source',...(D.cfg||[]).flatMap(t=>signs.map((_,j)=>t.cfg+'-'+j)),'range'];
const limitField=k=>k==='range'?720:170;
function asWorksheet(source){
  const out={};if(!source||typeof source!=='object')return out;
  for(const key of cfgKeys())if(typeof source[key]==='string'){
    const v=source[key].replace(/\r\n?/g,'\n').slice(0,limitField(key));
    out[key]=key==='range'?v:v.replaceAll('\n',' ');
  }
  return out;
}
function hasSheet(){return Object.values(db.sheet||{}).some(s=>s.trim())}
function completeCells(){return (D.cfg||[]).filter(t=>signs.every((_,j)=>db.sheet?.[t.cfg+'-'+j]?.trim())).length}
function formLab(){
  const get=i=>esc(db.sheet?.[i]||'');
  return `<details class="disclosure worksheet" id="protocol"><summary>Заполнить протокол CFG · <span id="sheet-count">${completeCells()} из 6</span></summary>
    <p>Сначала сделайте свои записи, затем откройте разбор серии. Если предмета нет, так и запишите. Без собственной генерации укажите «Примеры учебника».</p>
    <label for="cfg-source">Что сравниваю · чекпойнт и seed или примеры учебника</label><input id="cfg-source" type="text" maxlength="170" value="${get('source')}" data-cfg-note="source" placeholder="Примеры учебника · seed 271828" autocomplete="off">
    <div class="cfg-logs">${D.cfg.map(t=>`<div class="cfg-row"><button type="button" class="thumb-cfg" data-inspect-cfg="${t.cfg}" aria-label="Увеличить кадр CFG ${t.cfg}"><img loading="lazy" src="${data('book/'+t.path)}" width="84" height="84" alt=""><span>CFG ${t.cfg}</span></button><div class="cfg-values">${signs.map((s,i)=>`<label><span>${esc(s)}</span><input aria-label="CFG ${t.cfg} · ${esc(s)}" type="text" maxlength="170" data-cfg-note="${t.cfg}-${i}" value="${get(t.cfg+'-'+i)}" autocomplete="off"></label>`).join('')}</div></div>`).join('')}</div>
    <label for="cfg-range">Мой диапазон и обоснование</label><textarea id="cfg-range" data-cfg-note="range" maxlength="720" rows="3" placeholder="Ниже этой границы… При следующем усилении… Проверю на другом seed…"></textarea>
    <p class="caption" id="cfg-store">${available?'Сохраняется в вашем журнале.':'Сохраните журнал перед закрытием страницы.'} Количество заполненных строк не оценивает ответ.</p>
    <div class="actions"><button data-cfg-export>${icon('load')}Протокол · TXT</button>${h('journal','В журнал','btn')}</div></details>`;
}
function protocolLines(){
  const val=k=>db.sheet?.[k]?.trim()||'—';
  return ['02.03 · Наблюдения за CFG','Источник: '+val('source'),'Записаны три признака: '+completeCells()+' из 6','',...D.cfg.flatMap(t=>['CFG '+t.cfg,...signs.map((name,i)=>name+': '+val(t.cfg+'-'+i)),'']),'Диапазон и обоснование:',...val('range').split('\n')];
}
function journalSheet(){
  return `<details class="disclosure"><summary>Мой протокол CFG · ${completeCells()} из 6</summary><pre>${esc(protocolLines().join('\n'))}</pre><button data-cfg-export>${icon('load')}Протокол · TXT</button></details>`;
}
function bindSheet(){
  main.addEventListener('input',e=>{
    const field=e.target,key=field.dataset.cfgNote;
    if(key===undefined||ctx.id!=='02.03'||!cfgKeys().includes(key))return;
    db.sheet??={};db.sheet[key]=field.value.slice(0,limitField(key));save();
    $('#sheet-count').textContent=completeCells()+' из 6';
    if(!available)$('#cfg-store').textContent='Хранение недоступно. Скачайте протокол или журнал перед закрытием страницы.';
  });
  main.addEventListener('click',e=>{
    const link=e.target.closest('[data-inspect-cfg]');if(link){
      e.preventDefault();const n=Number(link.dataset.inspectCfg),t=D.cfg.find(t=>t.cfg===n);
      showImage(t.png,'Исходный PNG · CFG '+n);
    }
    if(e.target.closest('[data-cfg-export]'))download('NightPost-CFG.txt',new Blob([protocolLines().join('\n')+'\n'],{type:'text/plain;charset=utf-8'}));
  });
}