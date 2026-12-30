"""Local illustrated course. Build from approved lesson files and fixed, validated artifacts."""
from course import *
from handbook import describe,toolfiles,summaries
from wiring import matrices,texttable
import node_index
import html,base64,mimetypes,collections,copy,zipfile,io,sys,csv

def bundledata(part=None):
    allrows=lessons(bool(part)); ls={k:x for k,x in allrows.items() if not part or k[:2] in part}; selected=set(ls);model=copy.deepcopy(C);model['rows']={k:{**TOP[k],**v} for k,v in ls.items()};model['chapters']=[x for x in CFG if set(x['items'])<=selected];model['routes']=[x for x in C['routes'] if set(x['items'])<=selected];model['glossary']=[(t,d,[i for i in ids if i in selected]) for t,d,ids in C['glossary'] if any(i in selected for i in ids)];model['issues']=[(t,d,[i for i in ids if i in selected]) for t,d,ids in C['issues'] if any(i in selected for i in ids)];model['version']='1.0' if not part else 'Первые главы';model['summary']='Практические уроки с проверками, редактируемыми схемами и наблюдениями.'
    model['study_order']=[k for k in C['study_order'] if k in selected]
    for kind in ['glossary','issues']:
        model[kind]=[(t,d,[i for i in ids.split() if i in selected]) for t,d,ids in C[kind] if any(i in selected for i in ids.split())]
    model.pop('rules',None);model['plates']={k:v for k,v in read(SRC/'plates.json').items() if k in selected}; model['files']={};model['graphs']={};model['verified']={};model['notes']={}
    attach=read(SRC/'extras.json') if (SRC/'extras.json').exists() else {};used=set();inv=read(SRC/'inventory.json');facts=read(CHECK/'results.json') if (CHECK/'results.json').exists() else {}
    def add(ref):
        if ref in used:return
        p=ROOT/ref;assert p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(ROOT),(ref,'missing document asset');b=p.read_bytes();data=base64.b64encode(b).decode();used.add(ref);model['files'][ref]=[{'.png':'image/png','.webp':'image/webp','.wav':'audio/wav','.flac':'audio/flac','.mp4':'video/mp4','.glb':'model/gltf-binary','.json':'application/json','.csv':'text/csv','.txt':'text/plain','.md':'text/markdown','.toml':'text/plain','.py':'text/plain'}.get(p.suffix,'application/octet-stream'),data,len(b)]
    cards=read(SRC/'cards.json');ports=read(SRC/'ports.json');model['audit']={}
    model['guides']={k:g for k,g in read(SRC/'guides.json').items() if k in selected}
    for group in model['guides'].values():
        for entry in group:add(entry['file'])
    model['media']={k:g for k,g in read(SRC/'media.json').items() if k in selected}
    clipinfo=read(SRC/'clip_index.json')
    for group in model['media'].values():
        for clip in group['clips']:
            add(clip['file'])
            meta=clipinfo[clip['file']]
            assert digest(ROOT/clip['file'])==meta['sha256'],clip['file']
            clip.update(meta)
            if clip.get('poster'):add(clip['poster'])
    if '02.03' in selected:
        model['cfg']=read(SRC/'cfg.json')
        for value in model['cfg']:add(value['png'])
        add('book/examples/cfg-01-negative.png')
    for key,v in inv.items():
        id=v['topic']
        if id not in ls:continue
        file='book/workflows/'+id[:2]+'/'+key+'.json';assert digest(ROOT/file)==v['sha256'];add(file);model['graphs'][key]={**v,'path':file};model['rows'][id].setdefault('graphs',[]).append(key)
        fact=facts.get('workflows',{}).get(key)
        assert fact and fact['editor']==v['sha256'] and fact.get('roundtrip'),(key,'нет актуальной проверки графа')
        model['verified'][key]=fact['level'];model['audit'][key]=describe(key,v,fact,ports)
        for fname in v['inputs']:
            assert fname and Path(fname).name==fname and fname.startswith('NP-'),(key,fname)
            add('assets/'+fname)
    model['wires']=matrices(model['graphs'])
    model['directory']=node_index.index(model['wires'],bool(part))
    # Отдельные разборы используют уже изученные схемы. Не выдавать их ещё раз за новые графы.
    support={'00.09':['00.03','00.06'],'04.01':['00.06'],'04.14':['00.06'],'10.04':['10.05','10.06'],'10.07':['10.05','10.06'],'10.08':['10.05'],'14.01':['00.03'],'14.08':['04.10'],'14.13':['00.03'],'14.14':['00.03'],'15.13':['15.10','15.12'],'15.14':['15.08'],'16.01':['00.06','03.01']}
    support.update({'01.11':['15.05'],'02.10':['02.11'],'03.12':['03.09'],
                    '07.02':['07.03'],'07.04':['07.03'],'07.05':['07.03'],'09.08':['07.03','07.05'],
                    '16.07':['05.03']})
    for id,row in model['rows'].items():
        z=attach.get(id,{})
        if z.get('observed'):model['notes'][id]=z['observed']
        row['files']=list(dict.fromkeys(row['files']+z.get('files',[])))
        row['support']=[g for g in support.get(id,[]) if g in model['graphs']]
        if 'tools/pixels.py' in encode(row) and 'tools/pixels.py'not in row['files']:row['files'].append('tools/pixels.py')
        if id in cards:
            card=cards[id];row['card']=card['path'];assert digest(ROOT/row['card'])==card['sha256'];add(row['card'])
        assert bool(row.get('graphs'))!=bool(row.get('card')),id
        linked={n for gid in row.get('graphs',[]) for n in model['graphs'][gid]['inputs']}
        known=set(re.findall(r'NP-[A-Za-z0-9._-]+\.(?:png|wav|mp4|glb|latent)',encode(row)))
        row['files']=list(dict.fromkeys(row['files']+['assets/'+f for f in sorted(known-linked)]))
        if id in ['15.15','15.16','15.17','15.18']:
            row['files']+= [f for f in toolfiles() if f.startswith('tools/extension/') and f not in row['files']]
        for path in row['files']:add(path)
        if (OUT/f'examples/{id}.png').is_file():
            row['png']=f'book/examples/{id}.png';add(row['png'])
        for dep in row['pre']:
            if dep not in ls:raise ValueError((id,dep))
    for group in model['plates'].values():
        for pl in group['items']:add('book/'+pl['path'])
    for n in ('NP-kiosk.png','NP-mira.png','NP-chart.png','NP-panel.png'):
        if (DATA/n).is_file() and any(n in encode(x) for x in ls.values()):add('assets/'+n)
    for k in ['normal','karras','exponential']:
        f=ROOT/'tools/levels'/(k+'.json')
        if f.exists():model.setdefault('levels',{})[k]=read(f)
    if '00.06' in selected: add('book/plates/00.06-2.webp')
    if '03.01' in selected: add('book/plates/03.01-1.webp')
    if '02.03' in selected: add('book/plates/02.03-6.webp')
    if not part:
        for item in toolfiles():add(item)
        for p in sorted(DATA.glob('NP-*')):
            if p.is_file():add('assets/'+p.name)
        for p in ['verification/results.json','verification/templates.json','verification/extension.json','verification/coding.json','verification/volume.json','verification/av.json','verification/llama.json','verification/measurements.json','verification/cards.json','verification/client.json','verification/glb-exports.json','verification/mesh.json','verification/profile.json','verification/png-restore.json','verification/sweep.json','verification/switch.json','verification/cfg.json']:
            add(p)
    model['tally']=dict(lessons=len(ls),workflows=len(model['graphs']),cards=sum(bool(v.get('card'))for v in model['rows'].values()),ran=sum(t['ran'] for t in model['audit'].values()),missing=sum(bool(t['missing'])for t in model['audit'].values()),steps=sum(len(r['steps']) for r in ls.values()),experiments=len([e for e in facts.get('additional',[]) if e['topic'] in model['graphs']]))
    return model

def md(model):
    for k,r in model['rows'].items():
        a=[f'# {k} · {r["title"]}', '', f'[Содержание](../../LESSONS.md) · [Открыть в учебнике](../../START.html#{k}) · ориентир {r["minutes"]} мин', '', r['idea'],'','**Задание.** '+r['task'],'','**До начала.** '+r['need'],'']
        for key,label in (('pre','Сначала'),('one','Выберите одну ветку')):
            if r[key]:a+=['**'+label+':** '+', '.join(f'[{i} — {TOP[i]["title"]}]({i}.md)' for i in r[key]),'']
        if r.get('card'):
            a+=['[Карточка для чтения в ComfyUI](../../'+r['card']+') · без Run. Схема состоит из заметок.','']
        if r['support']:
            a+=['Схемы из других уроков для разбора (не все ветки обязательны): '+', '.join('['+g+']('+g[:5]+'.md)' for g in r['support'])+'.','']
        for gid in r.get('graphs',[]):
            g=model['graphs'][gid];a+=[f'**[Граф {gid} · {g["title"]}](../workflows/{k[:2]}/{gid}.json)** · '+{'focus':'рабочая схема','base':'основа для изменения','answer':'пример для сверки','large':'дополнительные требования','demo':'демонстрация','extension':'нужна учебная нода'}.get(g['tag'],'пример')+' · '+model['verified'].get(gid,'запуск не подтверждён'),'',g['caption'],'']
            audit=model['audit'][gid]
            for warn in audit['warnings']:a+=['> '+warn,'']
            if audit['packs']:a+=['Пакеты: '+', '.join(audit['packs'])+'.','']
            if audit['where']:a+=['Стенд: '+audit['where']+'.','']
            if g['weights']:a+=['Выбрать локальные файлы: '+', '.join('`'+w+'`' for w in g['weights'])+'. Веса не входят в комплект.','']
            for folder,is_glb in [('input',False),('input/3d',True)]:
                files=[f for f in g['inputs'] if f.lower().endswith('.glb')==is_glb]
                if files:a+=[f'В `{folder}` сервера: '+', '.join(f'[{f}](../../assets/{f})' for f in files)+'.','']
            a+=texttable(model['wires'][gid])
        if k in model['guides']:
            for fig in model['guides'][k]:a+=[f"![{fig['caption']}](../../{fig['file']})",'']
        if r.get('png'):a+=[f'[Оригинальные пиксели с редакторским графом в PNG](../examples/{k}.png) · перетащите на холст.','']
        if r['files']:a+=['Дополнительно: '+', '.join(f'[{f}](../../{f})' for f in r['files']),'']
        for i,(title,step) in enumerate(r['steps'],1):a+=[f'## {i}. {title}','',step,'']
        for title,txt in r['examples']:a+=['**'+title+'**','','```text',txt,'```','']
        for rows in r['tables']:
            a+=['| '+' | '.join(rows[0])+' |','|'+'---|'*len(rows[0])]+['| '+' | '.join(row)+' |' for row in rows[1:]]+['']
        if k in model['media']:
            media=model['media'][k];a+=['## '+media['title'],'',media['summary'],'']
            for clip in media['clips']:a+=['- ['+clip['name']+'](../../'+clip['file']+') · '+clip['origin']]
            a+=['']
        if k in model['plates']:
            g=model['plates'][k];a+=['## '+g['title'],''];
            if k=='02.09':a+=['Для опыта без подписей откройте [интерактивное сравнение](../../START.html#02.09). Здесь показан ключ.','']
            for i in g['items']:a+=[f'![{i["label"]}](../{i["path"]})','',i['label']+(' · '+str(i['ms'])+' мс' if k=='02.02' and i.get('ms') else ''),'']
            a += [g['comment'],'']
        if k=='02.03':
            a+=['### Исходные пиксели без сжатия с потерями','','| PNG | Пикселей с R, G и B ≥ 254 |','|---|---:|']
            for t in model['cfg']:a.append(f"| [CFG {t['cfg']}](../../{t['png']}) | {t['near_white']} |")
            a+=['','[Отдельный контроль CFG 1 с другим негативом](../examples/cfg-01-negative.png).','']
        if k in model['notes']:a+=['**Замер на стенде.** '+model['notes'][k],'']
        a+=['## Если не получилось','']
        for t,y in r['issues']:a+=['**'+t+'.** '+y,'']
        a+=['## Самопроверка','',r['quiz'][0],'','<details><summary>Показать ответ</summary>','',r['quiz'][1],'','</details>','','**Сделайте самостоятельно.** '+r['transfer'],'','**Приёмка основного опыта.** '+r['check'],'']
        keys=list(model['rows']);i=keys.index(k);a+=[' · '.join(f'[{prefix} {keys[j]}]({keys[j]}.md)' for j,prefix in ((i-1,'←'),(i+1,'→')) if 0<=j<len(keys)),''];yield k,'\n'.join(a)

def produce(part=None,check=False):
    model=bundledata(part);preview=TMP/'pilot' if part else ROOT;doc=(SRC/'reader.html').read_text('utf8');assert doc.count('@@PAYLOAD@@')==1
    parts=('lab','player','wiring','directory','worksheet')
    concat=lambda ext:'\n'.join((SRC/(name+'.'+ext)).read_text('utf-8') for name in parts)
    doc=doc.replace('@@CODE@@',(SRC/'reader.js').read_text('utf8')).replace('@@LAB@@',concat('js')).replace('@@CSS@@',concat('css'))
    pretext=(SRC/'vendor/pretext.js').read_text('utf8');notice=(SRC/'vendor/pretext-license.txt').read_text('utf8')
    assert '</script' not in (pretext+notice).lower()
    doc=doc.replace('@@PRETEXT@@',pretext).replace('@@NOTICE@@',notice)
    payload=encode(model).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026');html=doc.replace('@@PAYLOAD@@',payload);file=store(preview/'START.html',html,check)
    if not part:
        summaries(model,check)
        store(ROOT/'NODES.md',node_index.md(model),check)
        for k,content in md(model):store(OUT/'lessons'/(k+'.md'),content,check)
    print(encode({'path':str(file),'html_mib':round(file.stat().st_size/1048576,2),'lessons':len(model['rows']),'graphs':len(model['graphs']),'pages':len(model['routes']),'attachments':len(model['files']),'evidence':len(model['verified']),'figures':len(model['plates'])}))
    return model
if __name__=='__main__':produce([i for i in sys.argv[1:] if i.isdigit()] or None,'--check' in sys.argv)