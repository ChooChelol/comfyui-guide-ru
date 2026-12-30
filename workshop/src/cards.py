"""The remaining reading, diagnosis and application lessons have a dedicated read-only workflow.
These aren't in the executable workflow totals. No API prompt and no hidden execution.
"""
from graphs import *

def prep(id,row):
    subject=TOP[id];need=' · '.join(C['resources'][r] for r in subject['res']);sheets=[]
    def push(title,paragraph):
        paragraph=paragraph.strip()
        while len(paragraph)>565:
            j=paragraph.rfind('. ',160,550)+1
            if j<195:j=paragraph.rfind(' ',125,543)
            if j<135:j=520
            sheets.append((title,paragraph[:j].strip()));title='Продолжение';paragraph=paragraph[j:].strip()
        if paragraph:sheets.append((title,paragraph))
    push('Как устроено',row['idea']);push('До начала',row['need'])
    if row.get('pause'):push('Остановитесь и предположите',row['pause'])
    for i,(label,action) in enumerate(row['steps'],1):push(f'{i:02}   /   '+label,action)
    for i,(symptom,hint) in enumerate(row['issues'],1):push('Проверка   /   '+str(i),'**'+symptom+'.** '+hint)
    push('Ваш ответ',row['quiz'][0]+' Завершите свою проверку, прежде чем читать разбор.')
    push('Сверка',row['quiz'][1]);push('Новый пример',row['transfer'])
    n=math.ceil(len(sheets)/4);assert n<=6,(id,n);pages=[];portals=[]
    for i in range(n):
        parts=sheets[i*4:i*4+4];children=[]
        for j,(label,desc) in enumerate(parts):
            short=label if len(label)<=51 else label[:49]+'…'
            if short!=label:desc='**'+label.split('   /   ')[-1]+'.** '+desc
            children.append(note(1100+i*4+j,j%2*596,j//2*411,565,354,short,'### '+desc.replace('\n',' '),[0,1,3,2][j]))
        sg=page('cards/'+id+'/'+str(i),f'{id}   /   {i+1} из {n}',children);pages.append(sg);portals.append(portal(910+i,i%2*565,472+i//2*129,519,f'{i+1:02}    /    '+parts[0][0][:39]+'     ↗',sg,[0,1,3,2][i%4]))
    ordered=' · '.join(subject['pre']) or 'Можно начать здесь'
    if subject['one']:ordered+=' · одна из: '+', '.join(subject['one'])
    main=[note(901,0,0,1084,116,f"Ночная почта    /    {id}    /    Карточка без запуска",'## '+id+' · '+subject['title']+'\n\n### Читайте без Run. Откройте блоки по номерам значком справа. Назад — через навигацию холста.',0),note(902,0,180,520,226,'Задание    /    '+need,'### '+subject['task']+'\n\n**Сначала:** '+ordered,1),note(903,566,180,518,226,'Как проверить работу','### '+subject['check']+'\n\nПримеры файлов и команды — в `START.html`, раздел '+id+'.',3)]
    return editor_graph('cards/'+id,main+portals,[],[],pages,.87,[125,173])

def generate(check=False,partial=False):
    rows=lessons(partial);computed={v['topic'] for v in read(SRC/'inventory.json').values()};cards={}
    for id,row in rows.items():
        if id in computed:continue
        graph=prep(id,row);p=store(OUT/'cards'/id[:2]/(id+'.json'),graph,check);cards[id]=dict(path=p.relative_to(ROOT).as_posix(),sha256=digest(p),pages=len(graph['definitions']['subgraphs']))
    assert computed|set(cards)==set(rows) and not computed&set(cards)
    store(SRC/'cards.json',cards,check);print('Reading cards',len(cards),'subpages',sum(c['pages'] for c in cards.values()));return cards
if __name__=='__main__':generate('--check' in sys.argv,'--partial' in sys.argv)
