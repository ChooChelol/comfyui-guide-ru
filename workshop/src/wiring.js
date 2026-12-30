// Локальная трассировка. Из самой книги нельзя поставить задание в очередь.
function nodeText(n){return '№ '+n.key+' · '+n.kind}
function showValue(k,value){
  if(k==='color'&&Number.isInteger(value)&&value>=0&&value<=16777215)return '#'+value.toString(16).padStart(6,'0').toUpperCase()+' · '+value;
  if(value==='')return '«» (пусто)';
  return String(value);
}
function viewStart(id){
  const nodes=D.wires[id];
  const prefer={'00.03':'EmptyImage','00.04':'EmptyImage','10.14':'ImageFromBatch','15.16':'NPMaskedInvert','05.10':'TrainLoraNode','15.02-fold':'ImageScale','15.07-checked':'ComfySwitchNode'};
  return (nodes.find(n=>n.kind===(prefer[id]||'KSampler'))||nodes.find(n=>n.in.length&&n.out.length)||nodes[0]).key;
}
function sketch(id){
  const nodes=D.wires[id],first=viewStart(id);
  return `<details class="trace" data-graph="${esc(id)}"><summary>Проследить связи · ${esc(id)} · ${human(nodes.length,'нода','ноды','нод')}</summary>
    <div class="wirebody"><p class="wire-help">Выберите ноду или нажмите на её соседа. Стрелка показывает ход данных. Число в квадратных скобках — номер выхода с нуля. Это разбор исходной схемы без запуска.</p>
    <div class="wiretools"><select aria-label="Выбрать ноду · ${esc(id)}">${nodes.map(n=>`<option value="${esc(n.key)}"${n.key===first?' selected':''}>${esc(nodeText(n)+' · '+n.title)}</option>`).join('')}</select><button type="button" data-wire-prev aria-label="Вернуться к предыдущей ноде · ${esc(id)}" disabled>Назад</button></div><div class="tracer"></div></div></details>`;
}
function circuit(nodes,key){
  const sel=nodes.find(x=>x.key===key);if(!sel)return '';
  const inbound=[],outbound=[];
  function link(from,to,port,slot,back){
    const [label,type]=from.out[slot],dest=back?from:to;
    const source=(label===type?label:label+' · '+type)+' ['+slot+']';
    return `<button type="button" class="pin" data-wire="${esc(dest.key)}" aria-label="Перейти: ${esc(nodeText(dest))} · ${esc(source)} → ${esc(port)}"><span class="nodeid">${esc(nodeText(dest))}</span><span class="socket">${esc(source)}</span> <span class="from">→ ${esc(port)}</span></button>`;
  }
  for(const [name,source,j] of sel.in)inbound.push(link(nodes.find(n=>n.key===source),sel,name,j,true));
  for(const n of nodes)for(const [name,source,j] of n.in)if(source===sel.key)outbound.push(link(sel,n,name,j,false));
  const arrow=yes=>`<div class="arrow" aria-hidden="true">${yes?'<svg viewBox="0 0 24 20"><path d="M0 10h22m-6-5 6 5-6 5"/></svg>':''}</div>`;
  const pins=(cap,list,empty)=>`<div class="pincol"><strong>${cap}</strong>${list.length?list.join(''):`<span class="none">${empty}</span>`}</div>`;
  const current=`<div class="focusnode" tabindex="-1" role="group" aria-label="${esc(nodeText(sel))}"><span class="selected-key">${esc(nodeText(sel))}</span><span class="node-role">${esc(sel.title)}</span>${sel.group?`<span class="node-role">Внутри «${esc(sel.group)}»</span>`:''}</div>`;
  const params=sel.set.length?`<b class="set-head">Поля без входного провода</b><dl class="settings">${sel.set.map(([name,value])=>`<dt>${esc(name)}</dt><dd>${esc(showValue(name,value))}</dd>`).join('')}</dl>`:'<p class="trace-foot">Отдельных настроенных полей нет.</p>';
  const hidden=['Load3D','Load3DAdvanced'].includes(sel.kind)?'<p class="trace-foot">Состояние камеры и снимки вычисляет редактор. Служебные кнопки загрузки не показаны.</p>':'';
  const ref=D.directory.nodes[sel.kind];
  const explain=`<div class="node-note"><p>${esc(ref.about)}</p><p><strong>Проверка.</strong> ${esc(ref.tip)}</p></div>`;
  return `<div class="schematic">${pins('Откуда',inbound,'Нет входящих проводов')}${arrow(inbound.length)}${current}${arrow(outbound.length)}${pins('Куда',outbound,'Нет исходящих проводов')}</div>${explain}${params}${hidden}`;
}
function startWires(){
  for(const el of main.querySelectorAll('details.trace')){
    const nodes=D.wires[el.dataset.graph],select=el.querySelector('select'),prev=el.querySelector('[data-wire-prev]'),canvas=el.querySelector('.tracer');
    let last=select.value;const trail=[];
    function drawWire(key,focus,back=false){
      if(!back&&last!==key)trail.push(last);if(trail.length>128)trail.shift();
      select.value=last=key;prev.disabled=!trail.length;canvas.innerHTML=circuit(nodes,key);
      if(focus){const n=canvas.querySelector('.focusnode');n.focus({preventScroll:true});n.scrollIntoView({block:'center',behavior:'instant'})}
    }
    function initial(){if(el.open&&!canvas.children.length)drawWire(last,false)}
    el.addEventListener('toggle',initial);initial();
    select.addEventListener('change',()=>drawWire(select.value,false));
    prev.addEventListener('click',()=>{if(trail.length)drawWire(trail.pop(),true,true)});
    canvas.addEventListener('click',e=>{const b=e.target.closest('[data-wire]');if(b)drawWire(b.dataset.wire,true)});
  }
}