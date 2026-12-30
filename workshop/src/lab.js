// Локальная библиотека. В ZIP попадают только опубликованные примеры, никогда не записи ученика.
const zipBytes = s => new TextEncoder().encode(s);
function bytesOf(path){
  const item=D.files[path];if(!item)throw Error('Нет файла '+path);
  const raw=atob(item[1]),bytes=new Uint8Array(raw.length);
  for(let i=0;i<raw.length;i++)bytes[i]=raw.charCodeAt(i);
  return bytes;
}
function zipFiles(files){
  // ZIP без сжатия: исходные PNG, MP4 и GLB не меняются. UTF-8, ограниченные размеры.
  const tab=Array.from({length:256},(_,c)=>{for(let n=0;n<8;n++)c=c&1?0xedb88320^(c>>>1):c>>>1;return c>>>0});
  const crc=b=>{let v=0xffffffff;for(let i=0;i<b.length;i++)v=tab[(v^b[i])&255]^(v>>>8);return (v^0xffffffff)>>>0};
  if(files.size>65535)throw Error('Слишком много вложений');
  const body=[],index=[];let offset=0,central=0;
  for(const [key,val] of files){
    if(key.includes('\\')||key.split('/').some(s=>!s||s==='.'||s==='..')||key.includes(':'))throw Error('Недопустимый путь');
    const name=zipBytes(key),bytes=typeof val==='string'?bytesOf(val):val;
    if(name.length>65535||offset+bytes.length>0x7fffffff)throw Error('Слишком большой ZIP');
    const check=crc(bytes);
    function record(isDir){
      const head=new Uint8Array(isDir?46:30),v=new DataView(head.buffer);
      let p=0;const short=n=>{v.setUint16(p,n,true);p+=2},long=n=>{v.setUint32(p,n,true);p+=4};
      long(isDir?0x02014b50:0x04034b50);if(isDir)short(20);short(20);short(0x0800);short(0);short(0);short(0x21);
      long(check);long(bytes.length);long(bytes.length);short(name.length);short(0);
      if(isDir){short(0);short(0);short(0);long(0);long(offset)}
      return head;
    }
    body.push(record(false),name,bytes);index.push(record(true),name);offset+=30+name.length+bytes.length;central+=46+name.length;
  }
  const end=new Uint8Array(22),view=new DataView(end.buffer);view.setUint32(0,0x06054b50,true);
  view.setUint16(8,files.size,true);view.setUint16(10,files.size,true);view.setUint32(12,central,true);view.setUint32(16,offset,true);
  return new Blob([...body,...index,end],{type:'application/zip'});
}
function pack(id){
  const route=id.startsWith('route-')?D.routes.find(r=>r.id===id.slice(6)):id===ctx.id?ctx.route:null;
  const entries=new Map(),add=k=>{if(D.files[k])entries.set(k,k);else throw Error('Нет вложения: '+k)};
  const list=id==='all'?ids:route&&id.startsWith('route-')?route.items:[id],programs=new Set();
  const pad=n=>String(n).padStart(2,'0');
  const allowed=k=>!route||(k!=='10.08-ltx'||route.id!=='wan')&&(k!=='10.05'||!route.items.includes('10.06'))&&(k!=='10.06'||!route.items.includes('10.05'));
  if(id==='all')Object.keys(D.files).forEach(add);
  function include(k){
    const g=D.graphs[k];programs.add(k);add(g.path);for(const f of g.inputs)add('assets/'+f);
    const info=D.audit[k];
    return [k+' · '+g.title+' · '+D.verified[k],g.path,g.caption,...info.warnings,...info.packs.map(a=>'Отдельный пакет: '+a),...g.weights.map(f=>'Вес отдельно: '+f),...g.inputs.map(f=>'Вход: '+(f.endsWith('.glb')?'input/3d/':'input/')+f),''];
  }
  for(const key of list){
    const row=D.rows[key];if(!row)throw Error('Неизвестный урок');
    if(row.card)add(row.card);if(row.png)add(row.png);fileKeys(key).forEach(add);
    const graphs=(row.graphs||[]).filter(allowed),more=(row.support||[]).filter(allowed);
    if(key==='02.03'){for(const item of D.cfg)add(item.png);add('book/examples/cfg-01-negative.png')}
    const plate=D.plates[key],movie=D.media[key],shots=D.guides?.[key]||[];
    for(const item of plate?.items||[])add('book/'+item.path);
    for(const clip of movie?.clips||[]){add(clip.file);if(clip.poster)add(clip.poster)}
    for(const x of shots)add(x.file);
    if(['15.15','15.16','15.17','15.18'].includes(key)){
      Object.keys(D.files).filter(f=>f.startsWith('tools/extension/')||/^tools\/api\/15\.1[5-8]\.json$/.test(f)).forEach(add);
      for(const x of ['15.15','15.16','15.17','15.18'])if(D.graphs[x])include(x);
    }
    if(key==='02.05')Object.keys(D.files).filter(x=>x.startsWith('tools/levels/')).forEach(add);
    if(key==='16.09')add('tools/api/16.09.json');
    if(['15.09','15.10','15.11','15.12','15.13','15.19'].includes(key)){
      Object.keys(D.files).filter(f=>f.startsWith('tools/client/')).forEach(add);add('assets/NP-chart.png');
    }
    const pre=row.one.filter(x=>!route||list.includes(x));
    const text=[key+' · '+row.title,flags(key)+' · около '+row.minutes+' мин','',row.idea,'','Задание: '+row.task,'','До начала: '+row.need,
      ...(row.pre.length?['Сначала: '+row.pre.join(', ')]:[]),...(pre.length?['Выберите одну из основ: '+pre.join(', ')]:[]),'',
      ...(row.card?['Карточка, без Run: '+row.card,'']:[]),...graphs.flatMap(include),...(more.length?['Схемы из других уроков для разбора, не новая обязательная ветка:',...more.flatMap(include)]:[]),
      ...(row.png?['PNG с графом: '+row.png]:[]),...row.files.map(path=>'Файл: '+path),...shots.map(g=>g.file+' — '+g.caption),'',
      ...row.examples.flatMap(([label,str])=>[label,str,'']),...row.steps.flatMap(([label,action],i)=>[pad(i+1)+' · '+label,action,'']),...row.tables.flatMap(t=>[...t.map(r=>r.join('   |   ')),'']),
      ...(movie?[movie.title,movie.summary,...movie.clips.map(c=>c.name+' · '+c.file+' · '+c.origin),'']:[]),
      ...(plate?[plate.title,...plate.items.map(c=>'book/'+c.path+' · '+c.label),plate.comment,'']:[]),
      ...(D.notes[key]?['Наблюдение на стенде: '+D.notes[key],'']:[]),'Если не получилось',...row.issues.map(a=>a.join(': ')),'',
      'Проверьте себя: '+row.quiz[0],'','Приёмка: '+row.check,'Самостоятельно: '+row.transfer,'','Ответ для сверки: '+row.quiz[1],''];
    entries.set('lessons/'+key+'.txt',zipBytes(text.join('\n')));
  }
  if(programs.size){
    const classes=[...new Set([...programs].flatMap(k=>D.graphs[k].classes))].sort();
    const out=['Классы нод в схемах этой подборки','Номера выходов начинаются с нуля. Полный каталог — в справочнике START.html.',''];
    for(const name of classes){const spec=D.directory.nodes[name];out.push(name,spec.about,'Проверка: '+spec.tip,'В файлах: '+spec.files.filter(k=>programs.has(k)).join(', '),'')}
    entries.set('NODES.txt',zipBytes(out.join('\n')));
  }
  const title=route&&id.startsWith('route-')?route.title:id==='all'?'материалы учебника':'материалы '+id;
  const intro=['Ночная почта · '+title,'','Распакуйте в пустую папку. Учебные тексты лежат в lessons. Основная навигация и журнал остаются в START.html, с которого скачан архив. Для навигации по другим урокам сохраните этот HTML отдельно.','Редакторские графы: book/workflows. Учебные карточки без Run: book/cards. Экспорты API: tools/api, не путайте их с холстом.','Из assets копируйте только нужные файлы в input своего сервера. Для GLB используйте input/3d. Не затирайте свои версии. Команды Python выполняются из распакованного корня.','Моделей нет. Код из tools просмотрите до запуска. Пакет nightpost_lab предназначен только для отдельной среды. 05.10 при нажатии Run обучает LoRA и записывает файл. Внешние ноды могут скачивать зависимости; проверяйте их отдельно.','','В этот ZIP не входят личные записи. Для переноса журнала используйте экспорт JSON.','',...(route?[route.note,'Если урок предлагает две модели на выбор, проходите только ветку указанного маршрута.','']:[]),...list.map((k,i)=>pad(i+1)+' · '+k+' · '+D.rows[k].title),'',...(programs.size?['Сведения о нодах: NODES.txt. Перед Run откройте соответствующий текст урока и проверьте условия и пометки.']:[])];
  entries.set('README.txt',zipBytes(intro.join('\n')));
  const payload=zipFiles(entries);download(`NightPost-${id==='all'?'materials':id}.zip`,payload);notice('Подготовлен ZIP: '+size(payload.size)+'. Распакуйте в пустую папку.');
}
function packButton(id,label='Все файлы урока · ZIP'){
  return `<button class="packbtn" data-pack="${esc(id)}">${icon('load')}${esc(label)}</button>`;
}
// Медиаблок отрисовывает player.js.
function cfgDesk(){
  return `<section class="cfgdesk"><h3>Смена CFG на одном seed</h3><p class="caption">Выберите значение. Меняется готовый снимок, а не яркость одного и того же PNG. Новое задание в ComfyUI не отправляется.</p><div class="controller" role="group" aria-label="Значения CFG">${D.cfg.map((x,i)=>`<button data-cfg="${i}" aria-label="Показать CFG ${x.cfg}" aria-pressed="${i===2}">${x.cfg}</button>`).join('')}</div><div class="view" id="cfgview" aria-live="polite">${cfgFrame(2)}</div><p class="caption">Подсчёт по всему исходному PNG 832 × 832: в почти белом пикселе все три канала не ниже 254. Маленькое число не гарантирует, что в бликах есть детали.</p><div class="actions">${dl('book/examples/cfg-01-negative.png','Контроль CFG 1 с другим негативом')}</div></section>`;
}
function cfgFrame(i){
  const t=D.cfg[i],desc=[
    'Серый фасад почти сливается с соседними домами. Свет слева виден, отражение на дороге слабое.',
    'Появились полосатый козырёк, свет под ним и отдельные мазки в лужах. Справа видны два стенда.',
    'В кадре крупная треугольная крыша. Несколько тёплых фонарей отражаются в мокрой мостовой.',
    'Под козырьком открывается прилавок. Фонари резче, отражения заметнее, тёмная стена занимает левую часть.',
    'Отражения превратились в яркие полосы. Геометрия крыши сменилась, у витрины появились четыре больших фонаря.',
    'Вывеска светится зелёным. Витрина и блики на полу почти белые, тональные переходы исчезают.'
  ][i];
  return `<img width="832" height="832" src="${data('book/'+t.path)}" alt="${esc(desc)}"><div><strong>CFG ${t.cfg}</strong><p>${esc(desc)}</p><p class="measure">Вклад ветвей: ${t.cfg} × позитив ${t.cfg===1?'+ 0':'− '+(t.cfg-1)} × негатив.<br>Почти белых пикселей: <b>${t.near_white}</b>.</p>${dl(t.png,`Исходный PNG · CFG ${t.cfg}`)}</div>`;
}
function guides(id){
 const group=D.guides?.[id];if(!group)return '';
 return `<details class="disclosure"><summary>Где это на холсте · снимок редактора</summary>${group.map(x=>`<div class="panel"><p>${esc(x.caption)}</p><button class="graph-preview" data-zoom="${esc(x.file.slice(5))}" data-label="${esc(x.caption)}" aria-label="Увеличить снимок редактора"><img src="${data(x.file)}" width="${x.width}" height="${x.height}" alt="${esc(x.caption)}" loading="lazy"></button></div>`).join('')}</details>`;
}
function work(r){
 const docs=fileKeys(r.id),papers=(r.graphs||[]).filter(k=>!(ctx.route?.id==='wan'&&k==='10.08-ltx')),training=r.id==='05.10';
 const asset=docs.some(s=>s.startsWith('assets/')),hasGLB=docs.some(f=>f.endsWith('.glb'));
 const row=papers.map(id=>{
   const g=D.graphs[id],a=D.audit[id],status=D.verified[id];
   const warnings=a.warnings.map(x=>`<p class="caution">${esc(x)}</p>`).join('');
   const badge=a.ran?'measured':'unchecked';
   const metadata=[...a.packs.map(x=>'Расширение: '+x),a.where].filter(Boolean);
   return `<div class="panel"><div class="evidence"><span>${esc(kindLabel[g.tag]||'Пример')}</span><span class="${badge}">${esc(status)}</span></div>${warnings}<div class="actions">${dl(g.path,`Скачать JSON · ${id}`,!training&&a.ran)}${r.png?dl(r.png,'PNG с графом'):''}</div><p>${format(g.caption)}</p>${metadata.length?`<p><b>${metadata.map(esc).join(' · ')}</b></p>`:''}${g.weights.length?`<p><b>Веса отдельно:</b> ${g.weights.map(f=>'<code>'+esc(f)+'</code>').join(' · ')}</p>`:''}${sketch(id)}</div>`;
 }).join('');
 const card=r.card?`<div class="panel"><div class="evidence"><span>Карточка для чтения</span><span>Без Run</span></div><div class="actions">${dl(r.card,`Скачать карточку · ${r.id}`)}</div><p>Откройте JSON в ComfyUI и пройдите пронумерованные разделы. В карточке только заметки. Для практики следуйте шагам урока.</p></div>`:'';
 const refsHere=(r.support||[]).filter(k=>!ctx.route||!['10.05','10.06'].includes(k)||ctx.route.items.includes(k));
 const supp=refsHere.length?`<div class="panel references"><strong>Для разбора</strong> · ${refsHere.map(k=>h(pathOf(k.slice(0,5),ctx.route?.items.includes(k.slice(0,5))?ctx.route:null),esc(k+' · '+D.graphs[k].title))).join(' / ')}</div>`:'';
 const files=docs.length?`<div class="panel"><strong>${asset?'Исходники и материалы':'Материалы к уроку'}</strong>${asset?`<p>Учебные входы NP-… положите в <code>input</code>${hasGLB?', а файлы GLB — в <code>input/3d</code>':''} на сервере и обновите список. Остальное используйте по инструкции.</p>`:''}<div class="stash">${docs.map(x=>dl(x,x.startsWith('tools/api/')?'API · '+x.split('/').pop():x.startsWith('tools/')?x.slice(6):x.startsWith('verification/')?'Замер · '+x.split('/').pop():'')).join('')}</div></div>`:'';
 return `<section class="source" aria-label="Файлы занятия">${row}${card}${supp}${files}${papers.length?`<details><summary>Как открыть · какие ноды внутри</summary><p>Перетащите JSON в новую вкладку ComfyUI. Нажмите значок справа в заголовке «Шаги». Вернитесь по строке пути. До Run проверьте модели, входы и каталог записи. Веса в файлах отсутствуют.</p>${papers.map(k=>`<div class="nodegroup"><b>${esc(k)}</b> ${D.graphs[k].classes.map(t=>'<span>'+esc(t)+'</span>').join('')}</div>`).join('')}</details>`:''}${guides(r.id)}<div class="packrow">${packButton(r.id)}<span class="caption">Включает текст и примеры. Без весов и личных записей.</span></div></section>`;
}
function linkLessons(s){
  return format(s).split(/(<code>.*?<\/code>)/gs).map(part=>part.startsWith('<code>')?part:part.replace(/(^|[^0-9A-Za-z._-])(\d{2}\.\d{2})(?=$|[^0-9A-Za-z_/-])/g,(m,c,k)=>D.rows[k]&&k!==ctx.id?c+h(pathOf(k,ctx.route?.items.includes(k)?ctx.route:null),k,'inline-ref'):m)).join('');
}
function bindExtras(){
 main.addEventListener('play',e=>{if(e.target instanceof HTMLMediaElement)for(const m of $$('main video,main audio'))if(m!==e.target&&!m.paused)m.pause()},true);
 main.addEventListener('click',e=>{
   const el=e.target.closest('button');if(!el)return;
   if(el.dataset.pack){try{pack(el.dataset.pack)}catch(error){notice('Не удалось собрать ZIP. Используйте архив практикума.');console.error(error)}}
   if(el.dataset.cfg!==undefined){const i=+el.dataset.cfg;for(const option of $$('[data-cfg]'))option.setAttribute('aria-pressed',String(option===el));$('#cfgview').innerHTML=cfgFrame(i)}
 });
}