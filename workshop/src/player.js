// Мини-монтажка. Работает только с короткими проверенными файлами из книги, CFR, начало в нуле.
function meterIcon(kind){
  const shape={play:'<path d="M6 4l13 8L6 20z" fill="currentColor" stroke="none"/>',pause:'<path d="M8 5v14m8-14v14" stroke-width="4"/>',back:'<path d="M5 5v14M19 5L8 12l11 7z"/>',next:'<path d="M19 5v14M5 5l11 7-11 7z"/>',mute:'<path d="M4 9h4l5-4v14l-5-4H4zM17 10l5 5m0-5l-5 5"/>',audio:'<path d="M3 9h4l5-4v14l-5-4H3zM16 9a5 5 0 010 6m3-9a9 9 0 010 12"/>',screen:'<path d="M4 10V4h6m4 0h6v6m0 4v6h-6m-4 0H4v-6"/>',small:'<path d="M9 4v5H4m11-5v5h5m-5 11v-5h5M9 20v-5H4"/>',repeat:'<path d="M4 12V9a3 3 0 013-3h12l-3-3m4 9v3a3 3 0 01-3 3H5l3 3M16 9l3-3M8 15l-3 3"/>'};
  return `<svg viewBox="0 0 24 24" aria-hidden="true">${shape[kind]}</svg>`;
}
function stamp(seconds){return Number(seconds).toFixed(2).replace('.',',')+' с'}
function waveform(x){
  if(!x.peaks)return '';
  const bars=x.peaks.map((v,i)=>{const a=Math.min(48,v*48);return `<rect x="${i*4}" y="${(50-a).toFixed(2)}" width="3" height="${(2*a).toFixed(2)}" rx="1"/>`}).join('');
  return `<svg class="peaks" viewBox="0 0 400 100" preserveAspectRatio="none" aria-hidden="true">${bars}</svg>`;
}
function clips(id){
  const group=D.media[id];if(!group)return '';
  const hasVideo=group.clips.some(x=>x.frames),hasSound=group.clips.some(x=>x.peaks);
  const help=[hasVideo?'Поставьте на паузу. Кнопки рядом с пуском листают по кадру, стрелки на шкале делают то же. Отсчёт с нуля.':'',hasSound?'Столбики показывают пики звука на общей шкале. Начните с тихой громкости.':''].filter(Boolean).join(' ');
  return `<section class="clipset sectionline"><h2>${esc(group.title)}</h2><p id="sound-note" class="caption">${esc(group.summary)}</p><p class="mixer-help" id="play-tips">${help}</p><div class="clips">${group.clips.map((x,i)=>{
    const tag=x.kind==='video'?'video':'audio',video=tag==='video',poster=video?` playsinline poster="${data(x.poster)}"${x.width===x.height?' data-square':''}`:'';
    const b=(op,label,glyph=op,pressed=false)=>`<button type="button" class="${op}" data-op="${op}" title="${esc(label)}" aria-label="${esc(label)} · ${esc(x.name)}"${pressed?' aria-pressed="false"':''}>${op==='rate'?'1×':meterIcon(glyph)}</button>`;
    const canFull=video&&document.fullscreenEnabled&&document.documentElement.requestFullscreen;
    const player=`<div class="player" role="group" aria-label="${esc(x.name)}" data-clip="${i}">
      <${tag} aria-label="${esc(x.name)}" aria-describedby="sound-note" preload="metadata"${poster} src="${data(x.file)}">Используйте кнопку загрузки файла.</${tag}>
      <div class="trackbar"><div class="clockrow"><strong class="counter"></strong><span class="timer"></span></div>
      <div class="scrub ${x.peaks?'wave':''}">${waveform(x)}<span aria-hidden="true" class="pointer"></span><input type="range" min="0" max="${video?x.frames-1:Math.round(x.seconds*100)}" step="1" value="0" aria-label="${video?'Индекс кадра':'Положение звука'} · ${esc(x.name)}" aria-describedby="play-tips"></div>
      <div class="deck"><div class="transport">${b('play','Воспроизвести')}${video?b('back','Предыдущий кадр')+b('next','Следующий кадр'):b('repeat','Повторять','repeat',true)}</div><div class="modes">${b('rate','Скорость 1×. Сменить скорость')}${x.peaks?b('sound','Выключить звук','audio'):''}${canFull?b('screen','На весь экран'):''}</div></div><p class="play-error" role="status"></p></div></div>`;
    return `<figure>${player}<figcaption>${esc(x.name)}</figcaption><div class="clipgrab"><span>${esc(x.origin)}</span>${dl(x.file,'Скачать '+x.file.split('.').pop().toUpperCase())}</div></figure>`;
  }).join('')}</div></section>`;
}
function startPlayers(){
  for(const box of main.querySelectorAll('.player[data-clip]')){
    const clip=D.media[ctx.id].clips[+box.dataset.clip],pick=s=>box.querySelector(s),media=pick('video,audio'),slider=pick('input'),bar=pick('.scrub'),counter=pick('.counter'),timer=pick('.timer'),error=pick('.play-error');
    const frameRate=clip.fps||100,limit=+slider.max,video=!!clip.frames;
    let raf=0,displayed=-1,queued=null;
    const button=(op,label,icon)=>{const b=pick('[data-op='+op+']');if(!b)return;b.title=label;b.setAttribute('aria-label',label+' · '+clip.name);if(icon)b.innerHTML=meterIcon(icon)};
    function update(force=false){
      const position=Math.min(clip.seconds,media.currentTime||0);
      const index=queued??Math.min(limit,Math.max(0,Math.floor(position*frameRate+.0001)));
      const end=media.ended&&queued===null;
      if(!force&&!end&&displayed===index)return;
      displayed=index;slider.value=String(index);
      const at=end?clip.seconds:index/frameRate;
      const time=stamp(at)+' / '+stamp(clip.seconds);
      counter.textContent=video?'Кадр '+index+' / '+limit:'Пик '+(Math.max(...clip.peaks)*100).toFixed(1).replace('.',',')+' %';
      timer.textContent=time;slider.setAttribute('aria-valuetext',(video?'Кадр '+index+' из 0–'+limit+', ':'')+time);
      // Форма звука занимает N/FPS секунд. Метка кадра k стоит в k/FPS, а не k/(N−1).
      bar.style.setProperty('--pos',(end?100:100*at/clip.seconds)+'%');
    }
    function tick(){update();if(media.isConnected&&!media.paused&&!media.ended)raf=requestAnimationFrame(tick)}
    function failure(){error.textContent='Не удалось воспроизвести. Скачайте файл под плеером и откройте его локально.'}
    function applySeek(){
      if(queued===null||media.readyState<1)return;
      const index=queued;queued=null;
      // Позиция чуть внутри выбранного кадра, а не до границы из-за округления времени в браузере.
      try{media.currentTime=index===0?0:(index+(video ? .05 : 0))/frameRate}catch{failure()}
    }
    function jump(i){media.pause();queued=Math.max(0,Math.min(limit,Math.round(i)));update(true);applySeek()}
    async function toggle(){
      if(!media.paused){media.pause();return}
      if(media.ended)jump(0);error.textContent='';
      try{await media.play()}catch(e){if(e.name!=='AbortError')failure()}
    }
    slider.addEventListener('input',()=>jump(+slider.value));
    media.addEventListener('loadedmetadata',applySeek);
    media.addEventListener('seeked',()=>update(true));
    media.addEventListener('timeupdate',()=>update());
    media.addEventListener('error',failure);
    media.addEventListener('play',()=>{cancelAnimationFrame(raf);button('play','Пауза','pause');tick()});
    for(const ev of ['pause','ended'])media.addEventListener(ev,()=>{cancelAnimationFrame(raf);button('play','Воспроизвести','play');update(true)});
    const syncSound=()=>button('sound',media.muted?'Включить звук':'Выключить звук',media.muted?'mute':'audio');
    media.addEventListener('volumechange',syncSound);
    box.addEventListener('fullscreenchange',()=>button('screen',document.fullscreenElement?'Выйти из полноэкранного режима':'На весь экран',document.fullscreenElement?'small':'screen'));
    if(video)media.addEventListener('click',toggle);
    box.addEventListener('click',async e=>{
      const btn=e.target.closest('button');if(!btn)return;
      switch(btn.dataset.op){
        case 'play':await toggle();break;
        case 'back':jump(+slider.value-1);break;
        case 'next':jump(+slider.value+1);break;
        case 'repeat':media.loop=!media.loop;btn.setAttribute('aria-pressed',String(media.loop));break;
        case 'sound':media.muted=!media.muted;syncSound();break;
        case 'screen':try{if(document.fullscreenElement)await document.exitFullscreen();else await box.requestFullscreen()}catch{error.textContent='Браузер заблокировал полноэкранный режим. Откройте скачанный ролик.'}break;
        case 'rate':{
          const speeds=[1,.5,.25];media.playbackRate=speeds[(speeds.indexOf(media.playbackRate)+1)%speeds.length];
          btn.textContent=String(media.playbackRate).replace('.',',')+'×';button('rate','Скорость '+btn.textContent+'. Сменить скорость');break;
        }
      }
    });
    update(true);if(media.error)failure();
  }
}