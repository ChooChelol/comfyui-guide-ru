// Термины и симптомы собраны отдельно. Здесь собраны классы ровно из отгружаемых редакторских схем.
function nodeMap(){
 const d=D.directory,classes=Object.keys(d.nodes);
 return `<div class="reading catalog"><div class="eyebrow">${h('reference','← Справочник')}</div><h1>Ноды в уроках</h1><p class="lead">Найдите ноду по классу или действию. Откройте описание, чтобы увидеть выходы, первую проверку и схему с этой нодой.</p><div class="finder"><label>Класс, роль или пакет<input id="node-search" type="search" placeholder="Например, маска или KSampler" autocomplete="off" spellcheck="false"></label><label>Раздел<select id="node-fam"><option value="">Все разделы</option>${d.menu.map(g=>`<option>${esc(g)}</option>`).join('')}</select></label></div><p class="caption" role="status" id="node-found">Найдено: ${classes.length}</p><div class="node-index">${d.menu.map(g=>`<section class="sectionline"><h2>${esc(g)}</h2>${classes.filter(n=>d.nodes[n].group===g).map(n=>`<details data-node="${esc(n)}" class="disclosure"><summary><span class="node-class">${esc(n)}</span><span class="node-total">${human(d.nodes[n].files.length,'схема','схемы','схем')}</span></summary><div class="class-explain"></div></details>`).join('')}</section>`).join('')}</div><p class="empty" id="node-none" hidden>Нет совпадений. Сократите запрос или выберите «Все разделы».</p></div>`;
}
function oneEntry(name){
 const spec=D.directory.nodes[name];
 const outputs=spec.outputs.map(([t,l],j)=>`<span><code>[${j}] ${esc(l)}</code>${l===t?'':' · '+esc(t)}</span>`).join('');
 const items=spec.files.map(k=>{
   const graph=D.graphs[k],first=D.wires[k].find(n=>n.kind===name);
   return h('wire/'+k+'/'+first.key,`<span class="num">${esc(k)}</span> <span>${esc(D.rows[graph.topic].title)}</span>`,'entry-node');
 }).join('');
 return `<p>${esc(spec.about)}</p><p><strong>Проверка.</strong> ${esc(spec.tip)}</p><p class="caption">${spec.pack?'Отдельный пакет: <code>'+esc(spec.pack)+'</code>. Сверьте версию перед запуском.':'Встроенная нода на стенде курса.'}</p><div class="ports"><strong>${outputs?'Выходы':'Нет выходных портов для следующей ноды'}</strong>${outputs}</div><p class="mini">Перейти к этой ноде в схеме</p><div class="jump-list">${items}</div>`;
}
function findNodes(){
 const map=main.querySelector('.node-index');if(!map)return;
 const input=$('#node-search'),menu=$('#node-fam');
 const rows=[...map.querySelectorAll('details')].map(e=>{const n=e.dataset.node,v=D.directory.nodes[n];return [e,v.group,norm([n,v.about,v.tip,v.pack,v.outputs.flat().join(' '),v.files.join(' ')].join(' '))]});
 function filter(){
   let total=0;const words=norm(input.value).split(' ').filter(Boolean);
   for(const [e,g,s] of rows){const ok=(!menu.value||g===menu.value)&&words.every(w=>s.includes(w));e.hidden=!ok;if(ok)total++}
   for(const e of map.querySelectorAll('section'))e.hidden=!e.querySelector('details:not([hidden])');
   $('#node-found').textContent='Найдено: '+total;$('#node-none').hidden=!!total;
 }
 for(const [el] of rows){const root=el.querySelector('.class-explain');el.addEventListener('toggle',()=>{if(el.open&&!root.children.length)root.innerHTML=oneEntry(el.dataset.node)})}
 input.addEventListener('input',filter);menu.addEventListener('change',filter);
 const cache=history.state?.nodeFilter;
 if(cache){input.value=cache.q||'';menu.value=cache.section||'';filter();const el=rows.find(([e])=>e.dataset.node===cache.name)?.[0];if(el&&!el.hidden){el.open=true;const m=el.querySelector('.class-explain');m.innerHTML=oneEntry(el.dataset.node);requestAnimationFrame(()=>{if(!el.isConnected)return;const from=[...el.querySelectorAll('a')].find(a=>a.hash===cache.link)||el.querySelector('summary');from.focus({preventScroll:true});from.scrollIntoView({block:'center'})})}}
 map.addEventListener('click',e=>{const a=e.target.closest('a.entry-node');if(!a)return;try{history.replaceState({nodeFilter:{q:input.value,section:menu.value,name:a.closest('details').dataset.node,link:a.hash}},'')}catch{}});
}
function showRouteWire(file,key){
 const target=[...main.querySelectorAll('details.trace')].find(x=>x.dataset.graph===file);if(!target)return;
 const select=target.querySelector('select');if(!D.wires[file].some(n=>n.key===key))return;
 target.open=true;select.value=key;select.dispatchEvent(new Event('change',{bubbles:true}));
 requestAnimationFrame(()=>{if(!target.isConnected)return;const node=target.querySelector('.focusnode');node.focus({preventScroll:true});node.scrollIntoView({block:'center'})});
}
