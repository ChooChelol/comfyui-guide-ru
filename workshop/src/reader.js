'use strict';
const $=q=>document.querySelector(q), $$=q=>[...document.querySelectorAll(q)];
const D=JSON.parse($('#payload').textContent);$('#payload').remove();
const main=$('#content'),rail=$('#nav'),pick=$('#chapter'),query=$('#query'),closeSearch=$('#clear'),ids=Object.keys(D.rows),KEY='night-post.course.v1';
const esc=x=>String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const format=x=>esc(x).replace(/`([^`]+)`/g,'<code>$1</code>').replace(/\*\*([^*]+)\*\*/g,'<strong>$1</strong>').replaceAll('\n','<br>');
const norm=x=>String(x).toLocaleLowerCase('ru').replaceAll('ё','е').replace(/[-_–—]+/g,' ').replace(/\s+/g,' ').trim();
const icon=(kind)=>`<svg viewBox="0 0 24 24" aria-hidden="true">${({load:'<path d="M12 3v12m-5-5 5 5 5-5M4 16v4h16v-4"/>',sun:'<circle cx="12" cy="12" r="4"/><path d="M12 2v3m0 14v3M2 12h3m14 0h3M5 5l2 2m10 10 2 2M5 19l2-2M17 7l2-2"/>',moon:'<path d="M19 15A8 8 0 0 1 9 4a8.6 8.6 0 1 0 10 11Z"/>',copy:'<rect x="8" y="8" width="12" height="13" rx="2"/><path d="M4 15V5a1 1 0 0 1 1-1h10"/>',arrow:'<path d="M4 12h16m-7-7 7 7-7 7"/>',check:'<path d="M4 13l5 5L20 6"/>'})[kind]}</svg>`;
const h=(to,label,cls='')=>`<a href="#${esc(to)}" class="${cls}">${label}</a>`;
const size=n=>n>1048576?(n/1048576).toFixed(1)+' МБ':Math.ceil(n/1024)+' КБ';
const data=key=>{let [type,b]=D.files[key];return `data:${type};base64,${b}`};
const human=(n,a,b,c)=>`${n} ${(n%100>=11&&n%100<=14)?c:n%10==1?a:[2,3,4].includes(n%10)?b:c}`;
const count=(n)=>human(n,'урок','урока','уроков');
const dl=(path,label='',primary=false)=>`<button data-load="${esc(path)}" class="${primary?'primary':''}" title="${esc(path)} · ${size(D.files[path][2])}">${icon('load')}<span>${esc(label||path.split('/').pop())}</span></button>`;
const href=id=>D.rows[id]?h(id,`<span class="num">${id}</span> ${esc(D.rows[id].title)}`):esc(id);
const chapter=id=>D.chapters.find(c=>c.id===id.slice(0,2));
const pathOf=(id,route)=>route?`track/${route.id}/${id}`:id;
const fileKeys=id=>[...new Set((D.rows[id]?.graphs||[]).flatMap(g=>D.graphs[g].inputs.map(f=>'assets/'+f)).concat(D.rows[id].files||[]))];
const kindLabel={focus:'Рабочая схема',base:'Стартовая схема',answer:'Пример решения',large:'Нужны дополнительные ресурсы',demo:'Демонстрация',extension:'Своя нода · тестовая копия'};
let msgTimeout;function notice(t){clearTimeout(msgTimeout);$('#status').textContent=t;msgTimeout=setTimeout(()=>$('#status').textContent='',4700)}
function download(name,b){const url=URL.createObjectURL(b),a=document.createElement('a');a.href=url;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),45000)}
function grab(path){const file=D.files[path];if(!file)return notice('Вложение не найдено. Откройте копию в архиве.');const [mime,b]=file;const raw=atob(b),parts=[];for(let i=0;i<raw.length;i+=65536){let a=raw.slice(i,i+65536);const u=new Uint8Array(a.length);for(let z=0;z<a.length;z++)u[z]=a.charCodeAt(z);parts.push(u)}download((path.startsWith('tools/api/')?'API-':'')+path.split('/').pop(),new Blob(parts,{type:mime}));notice('Файл: '+path.split('/').pop()+'. Если браузер не сохранил его, возьмите копию из архива.')}
let db={note:{},steps:{},done:{},last:'',lastRoute:'',blind:{},tone:'',sheet:{}},available=true,storedState=null;
const record=x=>!!x&&typeof x==='object'&&!Array.isArray(x);
function safe(raw){if(!record(raw)||![raw.note,raw.done,raw.steps].every(record))throw Error('Нужен JSON журнала с записями, отметками и шагами.');const o={note:{},steps:{},done:{},last:ids.includes(raw.last)?raw.last:'',tone:['light','dark'].includes(raw.tone)?raw.tone:'',blind:{}};
 o.sheet=asWorksheet(raw.sheet);
 o.lastRoute=D.routes.some(r=>r.id===raw.lastRoute&&r.items.includes(o.last))?raw.lastRoute:'';
 for(const id of ids){const s=raw.steps?.[id],n=raw.note?.[id];if(Array.isArray(s))o.steps[id]=[...new Set(s.filter(i=>Number.isSafeInteger(i)&&i>=0&&i<D.rows[id].steps.length))];if(typeof n==='string'&&n.trim())o.note[id]=n.slice(0,6000).replace(/\r\n?/g,'\n');if(raw.done?.[id]===true)o.done[id]=true}
 if(Array.isArray(raw.blind?.order)&&raw.blind.order.length===3&&raw.blind.order.every(x=>typeof x==='boolean'))o.blind={order:raw.blind.order,votes:(Array.isArray(raw.blind.votes)?raw.blind.votes:[]).slice(0,3).map(n=>['l','r','t'].includes(n)?n:''),reveal:raw.blind.reveal===true};return o}
// Позиция чтения не меняет версию записей. Старый экспорт с last и lastRoute по-прежнему читается.
const POSITION=KEY+'.position', CONFLICT='Журнал изменён в другой вкладке.';
try{storedState=localStorage.getItem(KEY);if(storedState!==null)db=safe(JSON.parse(storedState))}catch{available=false}
if(available)try{
 const pos=JSON.parse(localStorage.getItem(POSITION));
 if(ids.includes(pos?.last)){
  db.last=pos.last;
  db.lastRoute=D.routes.some(r=>r.id===pos.lastRoute&&r.items.includes(pos.last))?pos.lastRoute:'';
 }
}catch{/* Неверная закладка не мешает чтению и выгрузке самого журнала. */}
function remember(id,route){
 db.last=id;db.lastRoute=route?.id||'';
 if(available)try{localStorage.setItem(POSITION,JSON.stringify({last:id,lastRoute:db.lastRoute}))}
 catch{notice('Не удалось сохранить позицию чтения. Сделайте копию журнала.')}
}
function reconcile(current){
 // Сравниваем с состоянием на момент последней записи этой вкладки, а не с пустой формой.
 if(current===null)throw Error(CONFLICT);
 const base=storedState===null?{note:{},steps:{},done:{},sheet:{},blind:{},tone:''}:safe(JSON.parse(storedState));
 const other=safe(JSON.parse(current)),out={...db};
 const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 function choose(old,ours,theirs){
  if(equal(old,theirs)||equal(ours,theirs))return ours;
  if(equal(old,ours))return theirs;
  throw Error(CONFLICT);
 }
 for(const field of ['note','done','steps','sheet']){
  out[field]={};
  for(const key of new Set([...Object.keys(db[field]),...Object.keys(other[field]),...Object.keys(base[field])])){
   const value=choose(base[field][key],db[field][key],other[field][key]);
   if(value!==undefined)out[field][key]=value;
  }
 }
 out.tone=choose(base.tone,db.tone,other.tone);
 const marked=x=>x?.votes?.some(Boolean)||x?.reveal;
 if(marked(base.blind)||marked(other.blind)){
  out.blind=choose(base.blind,!marked(base.blind)&&!marked(db.blind)?{}:db.blind,other.blind);
 }
 return out;
}
function showMerged(old){
 if(old.tone!==db.tone)applyTheme();
 const id=ctx.id;
 if(!id)return;
 if($('#memo')&&old.note[id]!==db.note[id])$('#memo').value=db.note[id]||'';
 if(id==='02.03'){
  for(const el of main.querySelectorAll('[data-cfg-note]')){
   const k=el.dataset.cfgNote;if(old.sheet[k]!==db.sheet[k])el.value=db.sheet[k]||'';
  }
  if($('#sheet-count'))$('#sheet-count').textContent=completeCells()+' из 6';
 }
 if(id==='02.09'&&$('#blind')&&JSON.stringify(old.blind)!==JSON.stringify(db.blind))$('#blind').innerHTML=blind(D.plates[id]);
 for(const el of main.querySelectorAll('[data-step]'))el.checked=(db.steps[id]||[]).includes(+el.dataset.step);
 if($('#stepcount'))$('#stepcount').textContent=`Отмечено: ${db.steps[id]?.length||0} из ${D.rows[id].steps.length}`;
 if($('#complete')){$('#complete').textContent=doneLabel(id);$('#complete').setAttribute('aria-pressed',String(!!db.done[id]))}
 nav();
}
function save(){
 let old=null;
 if(available)try{
  const current=localStorage.getItem(KEY);
  if(current!==storedState){old=db;db=reconcile(current)}
  const next=JSON.stringify(db);if(next!==current)localStorage.setItem(KEY,next);storedState=next;
 }catch(e){
  available=false;notice((e.message===CONFLICT?CONFLICT:'Хранилище недоступно.')+' Экспортируйте журнал перед закрытием.');
 }
 if(old&&old!==db)showMerged(old);
 if($('#saved'))$('#saved').textContent=available?'На этом устройстве · можно выгрузить в «Журнале»':'Изменения только до закрытия страницы. Выгрузите «Журнал».';
}
function applyTheme(){const tone=db.tone||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light');document.documentElement.dataset.tone=tone;$('#theme').innerHTML=icon(tone==='dark'?'sun':'moon');$('#theme').title=tone==='dark'?'Светлая тема':'Тёмная тема'}applyTheme();$('#theme').onclick=()=>{db.tone=document.documentElement.dataset.tone==='dark'?'light':'dark';applyTheme();save()};
const index=ids.map(id=>{let x=D.rows[id];return{id,title:norm(x.title),terms:norm([id,x.title,x.task,x.check,x.need,x.idea,...x.steps.flat(),...x.issues.flat(),...(x.graphs||[]).flatMap(k=>D.graphs[k].classes),...x.examples.flat(),...x.tables.flat(2),...(x.graphs||[]).flatMap(k=>[...D.graphs[k].weights,...D.audit[k].packs]),...fileKeys(id),...x.quiz,x.transfer,D.notes[id]||''].join(' '))}});
let ctx={id:'',page:'',route:null},lastRail='',filter='all';const visibleCount=()=>ids.filter(x=>db.done[x]).length;
function progress(){const n=visibleCount();return `<div class="track"><span>Пройдено</span><strong>${n} из ${ids.length}</strong></div><div class="meter"><i style="width:${100*n/ids.length}%"></i></div>`}
function nav(){let {page,id,route}=ctx;const ch=id?chapter(id):D.chapters.find(x=>page==='c/'+x.id),mode=route?'r/'+route.id:ch?'c/'+ch.id:'all';const tag=(i,name,to,sel)=>h(to,`<span class="num">${i}</span><span class="readtitle">${esc(name)}</span>`,sel?'sel':'');let items=progress();
 if(route||ch){items+=h(route?'routes':'lessons',route?'← Все маршруты':'← Все главы','up');items+=`<div class="railhead">${esc(route?route.title:ch.id+' · '+ch.title)}</div>`;let group='';for(const k of (route||ch).items){const groupName=route?chapter(k).title:ch.groups.find(g=>g.items.includes(k)).title;if(group!==groupName){items+=`<div class="railhead">${esc(groupName)}</div>`;group=groupName}items+=tag((db.done[k]?'✓ ':'')+k,D.rows[k].title,pathOf(k,route),k===id)}}
 else{for(const c of D.chapters){if(D.parts.some(p=>p[0]===c.id))items+=`<div class="railhead">${esc(c.part)}</div>`;items+=tag(c.id,c.title,'c/'+c.id,false)}}
 const prev=rail.scrollTop;rail.innerHTML=items;const on=rail.querySelector('.sel');if(on)on.setAttribute('aria-current','page');rail.scrollTop=mode===lastRail?prev:0;if(on){if(on.offsetTop+on.offsetHeight>rail.scrollTop+rail.clientHeight)rail.scrollTop=on.offsetTop-rail.clientHeight/2;else if(on.offsetTop<rail.scrollTop)rail.scrollTop=Math.max(0,on.offsetTop-96)}lastRail=mode;window.fitRail?.();
 const opts=D.chapters.map(x=>`<option value="c/${x.id}">${esc(x.id+' · '+x.title)}</option>`).join('');pick.innerHTML='<option value="home">Начало практикума</option><option value="lessons">Все уроки</option>'+(route||ch?'<optgroup label="'+esc(route?route.title:ch.title)+'">'+(route||ch).items.map(k=>`<option value="${pathOf(k,route)}">${esc(k+' · '+D.rows[k].title)}</option>`).join('')+'</optgroup>':'')+'<optgroup label="Главы">'+opts+'</optgroup><option value="routes">Маршруты</option><option value="reference">Справочник</option><option value="journal">Журнал</option>';pick.value=id?pathOf(id,route):page;if(pick.selectedIndex===-1)pick.selectedIndex=0;if(id&&pick.selectedOptions[0])pick.selectedOptions[0].textContent='Урок '+id+' · сейчас';
 for(let t of $$('.tabs a')){const active=route?'routes':ch?'lessons':page==='nodes'?'reference':page;t.removeAttribute('aria-current');if(t.hash.slice(1)===active)t.setAttribute('aria-current','page')}
}
function home(){const start=db.last||'00.03',fil='book/plates/00.06-2.webp';return `<div class="page"><section class="hero"><div class="intro"><span class="over">ComfyUI   /   Практикум</span><h1>Ночная почта</h1><p>От первого PNG без моделей до ролика со звуком, 3D-сумки и собственной ноды на Python.</p><div class="actions">${h(db.lastRoute?'track/'+db.lastRoute+'/'+start:start,(db.last?'Продолжить · ':'Начать · ')+start+icon('arrow'),'btn primary')}${h('lessons','Все уроки','btn')}</div><span class="progress">${human(D.chapters.length,'глава','главы','глав')} · ${count(ids.length)} · ${human(D.routes.length,'маршрут','маршрута','маршрутов')}</span></div><figure class="cover"><img src="${data(fil)}" width="832" height="832" alt="Ночной киоск с полосатым навесом, тёплыми фонарями и отражениями в лужах"><figcaption>${h('00.06','Кадр из 00.06 ↗')}<span>SDXL · 832 × 832</span></figcaption></figure></section>
 <section class="sectionline"><div class="split"><h2>С чего начать</h2>${h('routes','Выбрать маршрут →','btn')}</div>${[
 ['00.01','Пока нет ComfyUI','Выберите установку для своей системы и найдите адрес сервера.',''],['00.03','Уже открыт редактор','Получите одноцветный PNG без весов. Нужны всего три ноды.',''],['00.06','Есть полный SDXL','Первая открытка. В редакторе откройте JSON или перетащите PNG с графом.','00.06-2'],['02.03','Хочу увидеть разницу между настройками','Шесть настоящих кадров: сравните CFG от 1 до 20 на одном seed.','02.03-6'],['03.01','Нужен свой персонаж','Проверьте четыре приметы Миры в трёх вариантах одной сцены.','03.01-1'],['10.01','Хочу собрать клип без видеомодели','Разложите движение посылки на кадры, затем добавьте шум дождя и один удар.',''],['12.01','Хочу повернуть предмет','Загрузите учебную сумку и получите цвет, маску и нормали без нейросети.','12.01-1'],['15.08','Хочу управлять графом из Python','Разберите два вида JSON. Получите результат через локальный API.','']].filter(v=>D.rows[v[0]]).map(([k,t,u,img])=>h(k,`${img?`<img alt="" width="84" height="76" loading="lazy" src="${data('book/plates/'+img+'.webp')}">`:''}<span><span class="num inline">${k}</span><strong>${t}</strong><p>${u}</p></span><span aria-hidden="true">→</span>`,'entry')).join('')}</section>
 <section class="sectionline"><h2>Файлы практикума</h2><p>Для ${D.tally.workflow_lessons||ids.length-D.tally.cards} тем подготовлены редактируемые схемы, для остальных — карточки без Run. ${D.tally.ran} из ${D.tally.workflows} схем дали результат на стенде. У каждой указаны условия проверки.</p><div class="actions">${packButton('all','Скачать все материалы · ZIP')}${h('nodes','Найти ноду','btn')}${h('reference','О проверках','btn')}</div><p class="caption">В архиве будут графы, исходники, программы, замеры и текстовые уроки. Этот HTML и ваш журнал сохраняйте отдельно.</p></section><section class="sectionline"><h2>Как пользоваться</h2><p>Читать и сравнивать примеры можно без интернета. В уроке скачайте редакторский JSON и перетащите в новую вкладку ComfyUI. Внутри схемы над нодами есть разделы «Шаги»: нажмите значок справа в заголовке. Назад — через строку пути.</p><p>Учебные файлы <code>NP-…</code> положите в <code>input</code> своей копии сервера, файлы GLB — в <code>input/3d</code>. Обновите список и проверьте виджеты. Установленные веса выбирайте в загрузчиках. Веса не встроены. Код учебного расширения входит в материалы, но не устанавливается автоматически.</p><p>Выполненный граф означает, что исходная схема дала результат на стенде. Уроки с дополнительной установкой, собственным материалом или программированием содержат отдельные указания. Цифры времени — ориентир на занятие без загрузок и ожидания очереди.</p></section></div>`}
function chapterView(c){return `<div class="reading"><div class="eyebrow">${h('lessons','Все главы')} / ${c.id} · ${count(c.items.length)}</div><h1>${esc(c.title)}</h1><p class="lead">${esc(c.goal)}</p><p class="meta">${format(c.note)}</p><div class="actions sectionline">${h(c.items.find(k=>!db.done[k])||c.items[0],'Перейти к уроку '+(c.items.find(k=>!db.done[k])||c.items[0])+icon('arrow'),'btn primary')}</div>${c.groups.map(g=>`<section class="sectionline"><h2>${esc(g.title)}</h2>${lessonlist(g.items)}</section>`).join('')}</div>`}
function lessonlist(keys,r){return `<div class="lessonlist">${keys.map(i=>h(pathOf(i,r),`<span class="num">${i}</span><span class="free">${esc(D.rows[i].title)}</span><span class="last">${db.done[i]?'✓ Готово':D.rows[i].minutes+' мин'}</span>`)).join('')}</div>`}
function chapterList(){return `<div class="reading"><div class="eyebrow">${count(ids.length)}</div><h1>Все уроки</h1>${filters()}<div id="matches">${filteredList()}</div></div>`}
function filters(){return `<div class="formline"><label for="filter">Показать</label><select id="filter">${[['all','Весь практикум'],['bare','Без весов на всём пути'],['simple','Без сторонних нод на всём пути'],['run','С проверенным запуском JSON'],['listed','С вычислительной схемой'],['card','Карточки без Run'],['required','Шаблоны с отсутствующими весами'],['offline','Без весов · проверен запуск'],['unread','Ещё не пройдены'],['A','Сравнения'],['P','Проекты'],['D','Диагностика']].map(([v,t])=>`<option value="${v}" ${v===filter?'selected':''}>${t}</option>`).join('')}</select></div>`}
function fits(k){let r=D.rows[k];return(filter==='all'||filter==='bare'&&r.zero||filter==='simple'&&r.simple||filter==='unread'&&!db.done[k]||filter==='run'&&r.graphs?.some(id=>D.verified[id]?.startsWith('запуск'))||filter==='listed'&&r.graphs?.length||filter==='card'&&r.card||filter==='required'&&r.graphs?.some(k=>D.audit[k].missing.length)||filter==='offline'&&r.zero&&r.graphs?.some(k=>D.audit[k].ran&&D.graphs[k].weights.length===0)||r.kind===filter)}
function filteredList(){let html='';for(const ch of D.chapters){const sub=ch.items.filter(fits);if(sub.length)html+=`<section class="sectionline"><h2>${h('c/'+ch.id,esc(ch.id+' · '+ch.title))}</h2><p class="meta">${esc(ch.goal)}</p>${lessonlist(sub)}</section>`}return html||'<p class="empty">Все уроки этого набора уже отмечены. Выберите другой фильтр.</p>'}
function routes(){return `<div class="reading"><div class="eyebrow">Путь к конкретной работе</div><h1>Маршруты</h1><p class="lead">Откройте задачу и двигайтесь по списку. Внутри маршрута кнопка «Дальше» учитывает выбранную ветку.</p>${D.routes.map((r,i)=>h('r/'+r.id,`<span class="num">R${String(i+1).padStart(2,'0')}</span><span><strong>${esc(r.title)}</strong><p>${esc(r.note)}</p><p>${count(r.items.length)} · ${esc(r.assets.join(' · '))}</p></span><span>→</span>`,'listitem')).join('')}</div>`}
function routeView(r){const k=r.items.find(id=>!db.done[id])||r.items[0];return `<div class="reading"><div class="eyebrow">${h('routes','Маршруты')} / ${count(r.items.length)}</div><h1>${esc(r.title)}</h1><p class="lead">${format(r.note)}</p><div class="actions">${h(pathOf(k,r),'Начать с '+k+icon('arrow'),'btn primary')}${packButton('route-'+r.id,'Материалы маршрута · ZIP')}</div>${D.chapters.filter(c=>c.items.some(i=>r.items.includes(i))).map(c=>`<section class="sectionline"><h2>${esc(c.title)}</h2>${lessonlist(r.items.filter(i=>i.startsWith(c.id+'.')),r)}</section>`).join('')}</div>`}
function searchResults(q){let needles=norm(q).split(' ').filter(Boolean);let hits=index.filter(x=>needles.every(word=>x.terms.includes(word))).sort((a,b)=>{const score=x=>x.id===q?100:x.id.startsWith(q)?50:x.title.includes(norm(q))?20:1;return score(b)-score(a)});return `<div class="reading"><div class="eyebrow">Поиск по тексту и нодам</div><h1>«${esc(q)}»</h1><p class="meta" aria-live="polite">${hits.length?count(hits.length):'Ничего не найдено. Попробуйте номер темы или имя класса, например KSampler.'}</p><div class="actions" style="margin:16px 0"><button data-clear>Закрыть поиск</button></div>${lessonlist(hits.map(x=>x.id))}</div>`}
function info(){const tab=(head,items)=>`<section class="sectionline"><h2>${head}</h2>${items.map(([t,d,ks])=>`<details class="disclosure"><summary>${esc(t)}</summary><p>${format(d)}</p><div class="subnav">${ks.map(href).join(' ')}</div></details>`).join('')}</section>`;return `<div class="reading"><h1>Справочник</h1><p class="lead">Найдите симптом или термин. Внутри — первая проверка и подходящие уроки.</p><div class="actions">${h('nodes','Ноды в уроках · '+Object.keys(D.directory.nodes).length+icon('arrow'),'btn primary')}</div>${tab('Если что-то пошло не так',D.issues)}${tab('Слова и обозначения',D.glossary)}<section class="sectionline"><h2>Чему доверять в примерах</h2><p>Стенд: локальный ComfyUI 0.46.0, RTX 4070, 12 ГБ. Часть экспериментов требует других весов. «Запуск подтверждён» относится к вычислительному графу со стартовыми полями, а не к каждому ответвлению задания. Проверка загрузки JSON сама по себе не подтверждает генерацию. Пример решения лучше открывать после попытки.</p><p>Время у заголовка — ориентир на ручную практику. Время под изображением — наблюдение на стенде, без времени ожидания очереди. Изображения в просмотре сжаты, для сравнения пикселей используйте исходные PNG, а не скриншоты или WebP.</p></section>${refs(D.links.map((_,i)=>i))}</div>`}
function refs(ref){return `<details class="disclosure"><summary>Официальная документация · нужна сеть</summary><ul class="safelinks">${ref.map(i=>`<li><a target="_blank" rel="noopener noreferrer" href="${esc(D.docs+D.links[i][1])}">${esc(D.links[i][0])} ↗</a></li>`).join('')}</ul></details>`}
function photo(f,desc,blind=false){return `<figure><button class="photo" data-zoom="${esc(f.path)}" data-label="${esc(desc)}" aria-label="Увеличить: ${esc(desc)}"><img loading="lazy" width="${f.width}" height="${f.height}" src="${data('book/'+f.path)}" alt="${esc(desc)}"></button>${blind?'':`<figcaption>${esc(desc)}${f.topic==='02.02'&&f.ms?` <span>${(f.ms/1000).toLocaleString('ru-RU')} с</span>`:''}</figcaption>`}</figure>`}
function blind(g){const b=db.blind;if(!b.order){b.order=Array.from({length:3},()=>Math.random()<.5);if(b.order.every(k=>k===b.order[0]))b.order[1]=!b.order[0];b.votes=[];b.reveal=false}
 let trs='',score={3:0,7:0,t:0};for(let k=0;k<3;k++){
  const pair=g.items.slice(2*k,2*k+2);if(b.order[k])pair.reverse();let v=b.votes[k];let cap=j=>b.reveal?pair[j].label:`Пара ${k+1} · ${j?'справа':'слева'}`;
  if(b.reveal&&v){let q=v==='t'?'t':pair[v==='l'?0:1].label.split(' ').pop();score[q]++}
  trs+=`<div class="figs pair">${pair.map((f,j)=>photo(f,cap(j),!b.reveal)).join('')}</div><fieldset class="votes"><legend>Пара ${k+1}. Что лучше сохраняет крышу и свет?</legend>${[['l','Слева'],['r','Справа'],['t','Ничья']].map(([value,label])=>`<label><input type="radio" name="vote${k}" value="${value}" data-vote="${k}" ${v===value?'checked':''} ${b.reveal?'disabled':''}>${label}</label>`).join('')}</fieldset>`;
 }
 return `<h2>${esc(g.title)}</h2><p class="caption">Одинаковый seed внутри каждой пары. Условия откроются после трёх оценок.</p>${trs}<div class="actions">${b.reveal?`<b>CFG 3: ${score[3]}. CFG 7: ${score[7]}. Ничьих: ${score.t}.</b><button data-remix>Перемешать заново</button>`:`<button id="reveal" class="primary" ${b.votes.filter(Boolean).length!==3?'disabled':''}>Показать ключ</button>`}</div>${b.reveal?`<p>${esc(g.comment)}</p>`:''}`}
function gallery(id){const g=D.plates[id];if(!g)return '';if(id==='02.09')return `<section class="gallery sectionline" id="blind">${blind(g)}</section>`;
 const pair=g.items.length%2===0&&g.items.length!==6;return `<section class="gallery sectionline"><h2>${esc(g.title)}</h2><p class="caption">Нажмите на кадр, чтобы увеличить. ${id==='00.03'||id==='00.04'?'Обе учебные пробы сохранены без потерь.':'Для точных измерений используйте свои исходные файлы, не миниатюры.'}</p><div class="figs ${id==='00.03'?'probe ':''}${g.items.length===1?'single':pair?'pair':''}">${g.items.map(f=>photo(f,f.label)).join('')}</div>${g.items.length>1&&g.items.every(f=>f.width===f.height)?`<details class="disclosure" id="compare"><summary>Наложить два кадра и сравнить</summary><div class="actions">${['A','B'].map((l,i)=>`<label>${l} <select class="cmp" aria-label="Кадр ${l}">${g.items.map((f,j)=>`<option value="${j}" ${j===(i?g.items.length-1:0)?'selected':''}>${esc(f.label)}</option>`).join('')}</select></label>`).join('')}</div><div id="stack"></div><label class="ranger">Граница A / B<input type="range" min="0" max="100" value="50" id="wipe"></label></details>`:''}${id==='02.03'&&D.cfg?formLab():''}<details class="disclosure"><summary>Разбор контрольной серии</summary><p>${format(g.comment)}</p></details></section>`}
function redrawStack(){const stack=$('#stack');if(!stack)return;const [a,b]=$$('.cmp').map(s=>D.plates[ctx.id].items[Number(s.value)]);stack.innerHTML=`<div class="swapper"><img alt="${esc(b.label)}" src="${data('book/'+b.path)}"><img id="before" alt="${esc(a.label)}" src="${data('book/'+a.path)}"><span aria-hidden="true"></span></div>`;moveWipe()}
function moveWipe(){const w=$('#wipe'),top=$('#before'),divider=$('.swapper span');if(!w||!top||!divider)return;const n=+w.value;top.style.clipPath=`inset(0 ${100-n}% 0 0)`;divider.style.left=n+'%'}
function levels(){return `<section class="sectionline"><h2>Положение на шкале сигм</h2><p class="caption">Дискретная шкала типового SDXL. Расчёт на CPU из библиотеки ComfyUI, не извлечение из конкретного чекпойнта.</p><label class="ranger">Точка <output id="sigval">12 из 24</output><input id="sig" type="range" min="0" max="24" value="12"></label><div class="levels" id="sigmas"></div></section>`}
function updateSigma(){let i=Number($('#sig').value);$('#sigval').textContent=i+' из 24';$('#sigmas').innerHTML=['normal','karras','exponential'].map(t=>`<div class="row"><span class="num">${t}</span><span class="levelbar"><i style="width:${100*D.levels[t][i]/D.levels[t][0]}%"></i></span><span class="mono">${D.levels[t][i].toFixed(4)}</span></div>`).join('')}
function flags(id){const r=D.rows[id];return [D.formats[r.kind],...[...r.res].map(x=>D.resources[x])].map(esc).join(' · ')}
function doneLabel(id){return db.done[id]?'✓ Пройдено · снять отметку':'Отметить пройденным'}
function lesson(id,route){const r=D.rows[id],ch=chapter(id),keys=(route?.items||D.study_order),n=keys.indexOf(id);const go=(j,sym,label,cls)=>keys[j]?h(pathOf(keys[j],route),`<small>${label} · ${keys[j]}</small>${sym} ${esc(D.rows[keys[j]].title)}`,cls):'';
 const prereq=(v,txt)=>v.length?`<div class="subnav">${txt} ${v.map(k=>h(pathOf(k,route&&keys.includes(k)?route:null),`<b>${k}</b>&nbsp; ${esc(D.rows[k].title)}`)).join(' ')}</div>`:'';
 return `<div class="reading"><div class="readhead"><div class="eyebrow">${route?h('r/'+route.id,esc(route.title)):h('c/'+ch.id,esc(ch.id+' · '+ch.title))} <span>/</span><span class="num">${id}</span><span>· ${r.minutes} мин</span></div><h1>${esc(r.title)}</h1><div class="meta">${flags(id)}</div><p class="lead">${linkLessons(r.idea)}</p></div>${work(r)}<p class="assignment"><b>Задание.</b> ${format(r.task)}</p><p><strong>До начала.</strong> ${linkLessons(r.need)}</p>${prereq(r.pre,'Сначала:')}${prereq(route?r.one.filter(k=>keys.includes(k)):r.one,'Одна из веток:')}
 ${r.examples.length?`<section><h2 class="sectionline">Текст для опыта</h2>${r.examples.map(([n,v],i)=>`<div class="example"><div class="split"><strong>${esc(n)}</strong><button data-copy="${i}">${icon('copy')}Копировать</button></div><pre>${esc(v)}</pre></div>`).join('')}</section>`:''}
 <section class="sectionline"><div class="split"><h2>По шагам</h2><span id="stepcount" class="mini muted">Отмечено: ${(db.steps[id]||[]).length} из ${r.steps.length}</span></div><ol class="steps">${r.steps.map(([t,v],i)=>`<li class="step"><label class="stepbox"><input data-step="${i}" type="checkbox" id="step-${i}" aria-labelledby="label-${i}" ${(db.steps[id]||[]).includes(i)?'checked':''}><span aria-hidden="true">${i+1}</span></label><div><h3><label for="step-${i}" id="label-${i}">${esc(t)}</label></h3><p>${linkLessons(v)}</p></div></li>`).join('')}</ol></section>
 ${r.tables.map((rows,i)=>`<div class="tablebox" tabindex="0" role="region" aria-label="Таблица ${i+1}"><table><thead><tr>${rows[0].map(t=>`<th scope="col">${format(t)}</th>`).join('')}</tr></thead><tbody>${rows.slice(1).map(row=>`<tr>${row.map(t=>`<td>${format(t)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`).join('')}
 ${id==='02.05'&&D.levels?levels():''}${clips(id)}${gallery(id)}${id==='02.03'&&D.cfg?cfgDesk():''}${D.notes[id]?`<div class="notice"><strong>Проверено на стенде.</strong> ${format(D.notes[id])}</div>`:''}
 <section class="sectionline"><h2>Если не получилось</h2>${r.issues.map(([t,v])=>`<details class="disclosure"><summary>${esc(t)}</summary><p>${format(v)}</p></details>`).join('')}</section>
 <section class="sectionline"><h2>Самопроверка</h2><p>${format(r.quiz[0])}</p><details class="disclosure"><summary>Показать ответ</summary><p>${format(r.quiz[1])}</p></details><div class="notice"><p><strong>Основная проверка.</strong> ${format(r.check)}</p><p><strong>Теперь самостоятельно.</strong> ${linkLessons(r.transfer)}</p></div>
 <div class="notebook"><label for="memo">Запись в журнале · ${id}</label><textarea id="memo" aria-describedby="saved" maxlength="6000" placeholder="Что меняли, какой файл получили, что заметили…"></textarea><div class="mini muted" id="saved" role="status">${available?'Локальная запись. Не вводите пароли, токены и личные данные.':'Только до закрытия этой страницы. Выгрузите журнал.'}</div></div><div class="actions"><button class="primary" id="complete" aria-pressed="${!!db.done[id]}">${doneLabel(id)}</button>${h('journal','Мои записи','btn')}<button data-print>Печать</button></div></section>
 <nav class="navpair" aria-label="Ход уроков">${go(n-1,'←','Назад','prev')}${go(n+1,'','Дальше →','next')||h(route?'r/'+route.id:'journal','К итогам →','next')}</nav>${refs(ch.refs)}<div class="foot">${route?'В маршруте: '+(n+1)+' из '+keys.length+' · ':''}${h('lessons','Содержание')}${h('home','Как открыть файлы')}</div></div>`}
function journal(){let picked=ids.filter(k=>db.done[k]||db.steps[k]?.length||db.note[k]?.trim()||k==='02.03'&&hasSheet());return `<div class="reading"><div class="eyebrow">Мой практикум</div><h1>Журнал</h1>${progress()}<p class="lead">Отмеченные шаги, завершённые уроки и ваши наблюдения. ${available?'Данные хранятся в этом браузере. При переносе HTML сохраните журнал отдельно.':'Хранилище недоступно. Экспортируйте журнал перед закрытием страницы.'}</p><div class="actions"><button class="primary" id="backup">${icon('load')}Скачать журнал JSON</button><button id="report">Тетрадь Markdown</button></div><details class="disclosure"><summary>Перенести журнал из другого файла</summary><p>Загрузите сохранённый JSON. Существующие заметки не заменяются. Совпадающие отметки объединяются.</p><label class="download">Файл журнала<input id="restore" aria-describedby="problem" type="file" accept=".json,application/json"></label><p class="local" id="problem" role="alert"></p></details>${picked.length?picked.map(k=>`<article class="sectionline"><div class="eyebrow">${db.done[k]?'✓ Пройдено':'В работе'} · шагов: ${db.steps[k]?.length||0} из ${D.rows[k].steps.length}</div><h2>${href(k)}</h2><p>${esc(db.note[k]||'').replaceAll('\n','<br>')}</p>${k==='02.03'&&hasSheet()?journalSheet():''}</article>`).join(''):`<p class="empty">Записей пока нет. Откройте ${href('00.03')} и отметьте первый выполненный шаг.</p>`}</div>`}
function noteExport(){let lines=['# Ночная почта · журнал практикума',''];for(let id of ids){const r=D.rows[id];if(!db.done[id]&&!db.note[id]&&!db.steps[id]?.length&&!(id==='02.03'&&hasSheet()))continue;lines.push('## '+id+' · '+r.title,db.done[id]?'Пройдено':'В работе','',...r.steps.map(([t],i)=>'- ['+((db.steps[id]||[]).includes(i)?'x':' ')+'] '+t),'','Мой вывод:','',...(db.note[id]||'—').split(/\r\n?|\n/).map(s=>'    '+s),'',...(id==='02.03'&&hasSheet()?[...protocolLines().map(s=>'    '+s),'']:[]),'Проверка: '+r.check,'')}download('NightPost-journal.md',new Blob([lines.join('\n')],{type:'text/markdown;charset=utf-8'}))}
async function restore(f){try{if(!f||f.size>5000000)throw Error('Выберите JSON журнала размером до 5 МБ.');let raw=JSON.parse(await f.text());if(raw?.format!=='nightpost/v1'||!raw?.state?.note||!raw.state.done||!raw.state.steps)throw Error('Нужен JSON из раздела «Журнал», не JSON графа.');const parsed=safe(raw.state);let kept=0;for(let id of ids){if(parsed.note[id]){if(!db.note[id]?.trim())db.note[id]=parsed.note[id];else if(db.note[id]!==parsed.note[id])kept++}if(parsed.done[id])db.done[id]=true;if(parsed.steps[id])db.steps[id]=[...new Set([...(db.steps[id]||[]),...parsed.steps[id]])]}for(const [k,v] of Object.entries(parsed.sheet)){if(!v.trim())continue;if(!db.sheet[k]?.trim())db.sheet[k]=v;else if(db.sheet[k]!==v)kept++}if(!db.blind.order&&parsed.blind.order)db.blind=parsed.blind;if(!db.last){db.last=parsed.last;db.lastRoute=parsed.lastRoute}save();nav();main.innerHTML=journal();notice(kept?'Импорт завершён. Оставлены местные заметки при конфликтах: '+kept:'Журнал восстановлен.')}catch(e){if($('#restore'))$('#restore').setAttribute('aria-invalid','true');if($('#problem'))$('#problem').textContent=e instanceof SyntaxError?'JSON не читается. Выберите исходный файл журнала.':e.message}}
let lastPage='',searchOrigin='home',activeQ='';const canonical=()=>location.hash.slice(1)||'home';
function draw(typing=false){let page=canonical();if(lastPage&&lastPage!==page){clearTimeout(msgTimeout);$('#status').textContent=''}let id='',route=null,content='',title='',pieces=page.split('/');const c=D.chapters.find(x=>page==='c/'+x.id);if(['r','track'].includes(pieces[0]))route=D.routes.find(r=>r.id===pieces[1])||null;
 const wireTarget=pieces.length===3&&pieces[0]==='wire'&&Object.hasOwn(D.wires,pieces[1])&&D.wires[pieces[1]].some(n=>n.key===pieces[2]);
 if(wireTarget)id=D.graphs[pieces[1]].topic;else if(ids.includes(page))id=page;else if(pieces[0]==='track'&&route?.items.includes(pieces[2]))id=pieces[2];
 ctx={page,id,route};document.body.dataset.page=page==='home'?'home':'content';activeQ=page.startsWith('find?')?new URLSearchParams(page.slice(5)).get('q')||'':'';if(activeQ)searchOrigin=history.state?.from||'home';
 if(!typing)query.value=activeQ;closeSearch.hidden=!activeQ;$('.search kbd').hidden=!!activeQ;
 if(id){remember(id,route);title=id+' · '+D.rows[id].title;content=lesson(id,route)}else if(c){title=c.title;content=chapterView(c)}else if(route){title=route.title;content=routeView(route)}else if(page==='home'){content=home()}else if(page==='lessons'){title='Все уроки';content=chapterList()}else if(page==='routes'){title='Маршруты';content=routes()}else if(page==='reference'){title='Справочник';content=info()}else if(page==='nodes'){title='Ноды в уроках';content=nodeMap()}else if(page==='journal'){title='Журнал';content=journal()}else if(activeQ){title='Поиск';content=searchResults(activeQ)}else{content=`<h1>Такой страницы нет</h1><p>${h('lessons','Вернуться к урокам')}</p>`}
 document.title=(title?title+' · ':'')+'Ночная почта';for(const el of main.querySelectorAll('audio,video'))el.pause();main.innerHTML=content;nav();if($('#sig'))updateSigma();if($('#compare'))redrawStack();lastPage=page;startPlayers();startWires();if(page==='nodes')findNodes();if(wireTarget)showRouteWire(pieces[1],pieces[2]);
 // В HTML первая новая строка после открывающего textarea отбрасывается парсером.
 if($('#memo'))$('#memo').value=db.note[id]||'';
 if($('#cfg-range'))$('#cfg-range').value=db.sheet.range||'';
 if(!typing&&location.hash){main.focus({preventScroll:true})}scrollTo(0,0)
}
if('scrollRestoration' in history)history.scrollRestoration='manual';
function search(){const q=query.value.trim();if(!q){clear();return}const replace=canonical().startsWith('find?');searchOrigin=replace?(history.state?.from||searchOrigin||'home'):canonical();const key='find?'+new URLSearchParams({q});try{history[replace?'replaceState':'pushState']({from:searchOrigin},'','#'+key);draw(true)}catch{location.hash=key}}
function clear(){query.value='';if(activeQ){const target=history.state?.from||searchOrigin||'home';try{history.replaceState(null,'','#'+target);draw(true)}catch{location.hash=target}}query.focus({preventScroll:true})}
query.addEventListener('input',e=>{if(!e.isComposing)search()});query.addEventListener('compositionend',search);closeSearch.onclick=clear;
window.addEventListener('hashchange',()=>{if(canonical()!==lastPage)draw()});
$('#jump').onclick=()=>{if(pick.value===canonical()){main.focus({preventScroll:true});main.scrollIntoView({block:'start'})}else if(pick.value)location.hash=pick.value};
$('.skip').onclick=e=>{e.preventDefault();main.focus();main.scrollIntoView({block:'start'})};
document.addEventListener('keydown',e=>{if(e.isComposing||e.metaKey||e.ctrlKey||$('#large').open)return;const input=/^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName);if(e.key==='/'&&!input){e.preventDefault();query.focus();query.select()}else if(e.key==='Escape'&&(e.target===query||activeQ)){e.preventDefault();clear()}});
main.addEventListener('click',async e=>{const b=e.target.closest('button');if(!b)return;const t=b.dataset,id=ctx.id;
 if(t.load)grab(t.load);else if(t.clear!==undefined)clear();else if(t.print!==undefined)window.print();else if(t.copy!==undefined){const str=D.rows[id].examples[+t.copy][1];try{await navigator.clipboard.writeText(str);notice('Скопировано')}catch{let range=document.createRange();range.selectNodeContents(b.closest('.example').querySelector('pre'));getSelection().removeAllRanges();getSelection().addRange(range);notice('Текст выделен. Скопируйте его с клавиатуры.')}}
 else if(t.zoom){showImage('book/'+t.zoom,t.label)}
 else if(b.id==='backup')download('NightPost-journal.json',new Blob([JSON.stringify({format:'nightpost/v1',state:db},null,2)],{type:'application/json'}));else if(b.id==='report')noteExport();
 else if(b.id==='complete'){db.done[id]=!db.done[id];save();b.textContent=doneLabel(id);b.setAttribute('aria-pressed',String(db.done[id]));nav();notice(db.done[id]?'Урок '+id+' отмечен':'Отметка снята')}
 else if(b.id==='reveal'||t.remix!==undefined){if(t.remix!==undefined)db.blind={};else if(db.blind.votes.filter(Boolean).length===3)db.blind.reveal=true;else return;save();$('#blind').innerHTML=blind(D.plates[id]);notice(db.blind.reveal?'Ключ раскрыт':'Пары перемешаны')}
});
main.addEventListener('change',e=>{const a=e.target,id=ctx.id;if(a.dataset.step!==undefined){let s=new Set(db.steps[id]||[]);a.checked?s.add(+a.dataset.step):s.delete(+a.dataset.step);db.steps[id]=[...s];save();$('#stepcount').textContent=`Отмечено: ${s.size} из ${D.rows[id].steps.length}`}
 else if(a.dataset.vote!==undefined){db.blind.votes[+a.dataset.vote]=a.value;$('#reveal').disabled=db.blind.votes.filter(Boolean).length!==3;save()}
 else if(a.id==='restore'){a.removeAttribute('aria-invalid');$('#problem').textContent='';restore(a.files[0])}else if(a.id==='filter'){filter=a.value;$('#matches').innerHTML=filteredList()}else if(a.classList.contains('cmp'))redrawStack()});
main.addEventListener('input',e=>{const a=e.target;if(a.id==='memo'){db.note[ctx.id]=a.value;save()}else if(a.id==='wipe')moveWipe();else if(a.id==='sig')updateSigma()});
function zoomTo(actual,anchor){
  const dialog=$('#large'),windowEl=$('#zoom-window'),img=$('#image'),button=$('#zoom-fit');
  const box=img.getBoundingClientRect();const ax=anchor?Math.min(1,Math.max(0,(anchor.clientX-box.x)/Math.max(1,box.width))):.5,ay=anchor?Math.min(1,Math.max(0,(anchor.clientY-box.y)/Math.max(1,box.height))):.5;
  dialog.toggleAttribute('data-actual',actual);button.textContent=actual?'Вписать':'1 : 1';button.setAttribute('aria-pressed',String(actual));button.title=actual?'Показать целиком':'Оригинальный размер картинки';
  if(actual){
    // Центрируем ту область, на которую указал читатель, вместо привязки к углу.
    windowEl.scrollLeft=ax*img.clientWidth-windowEl.clientWidth*.5;windowEl.scrollTop=ay*img.clientHeight-windowEl.clientHeight*.5;
    windowEl.focus({preventScroll:true});
  }else{windowEl.scrollLeft=0;windowEl.scrollTop=0}
}
function showImage(path,label){
  const img=$('#image');img.src=data(path);img.alt=label;$('#shown').textContent=label;zoomTo(false);$('#large').showModal();
}
function zoomControls(){
  const large=$('#large'),box=$('#zoom-window');
  $('#zoom-fit').onclick=()=>zoomTo(!large.hasAttribute('data-actual'));
  $('#image').onclick=e=>zoomTo(!large.hasAttribute('data-actual'),e);
  box.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();zoomTo(!large.hasAttribute('data-actual'))}};
  $('#close').onclick=()=>large.close();large.addEventListener('click',e=>{if(e.target===large)large.close()});large.addEventListener('close',()=>{if(!large.open){zoomTo(false);$('#image').removeAttribute('src')}});
}
zoomControls();bindExtras();bindSheet();draw();