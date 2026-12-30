"""One troubleshooting note per class actually present in the book's computational graphs."""
from course import *
import collections

def definitions():
    out={};group='';groups=[]
    for no,raw in enumerate((SRC/'nodes.psv').read_text('utf-8').splitlines(),1):
        s=raw.strip()
        if not s:continue
        if s.startswith('@'):
            group=s[1:];assert group not in groups;groups.append(group);continue
        fields=s.split('|');assert len(fields)==3,(no,fields[:1]);name,desc,tip=fields
        assert group and name not in out and re.fullmatch('[A-Za-z0-9_]+',name),(no,name)
        assert min(len(desc),len(tip))>22 and not any(m in s for m in ['TODO','TBD','/home/']),name
        out[name]={'group':group,'about':desc,'tip':tip}
    return out,groups

def index(circuits,partial=False):
    defs,sections=definitions();schemas=read(SRC/'ports.json');used=collections.defaultdict(list);counts=collections.Counter()
    for key in sorted(circuits):
        for n in circuits[key]:
            c=n['kind'];counts[c]+=1
            if key not in used[c]:used[c].append(key)
    assert set(used)<=set(defs),(sorted(set(used)-set(defs)))
    if not partial:assert set(used)==set(defs),sorted(set(defs)-set(used))
    nodes={}
    for name in sorted(used,key=str.casefold):
        port=schemas[name];module=port['module'];pkg=module.partition('.')[2] if module.startswith('custom_nodes.') else ''
        nodes[name]={**defs[name],'pack':pkg,'files':used[name],'count':counts[name],'outputs':port['o'],'end':port['final']}
    return {'menu':[s for s in sections if any(v['group']==s for v in nodes.values())],'nodes':nodes}

def md(model):
    reg=model['directory'];allnodes=reg['nodes'];links=[]
    for g in reg['menu']:
        k='group-'+str(len(links)+1);links.append(f'[{g}](#{k})')
    text=['# Ноды в схемах «Ночной почты»','', '[Начало](README.md) · [Уроки](LESSONS.md) · [Графы и ресурсы](WORKFLOWS.csv) · [Поиск в учебнике](START.html#nodes)','',f'В этой книге встречается {len(allnodes)} классов. Это указатель по конкретным учебным файлам, а не каталог всех установленных расширений. Название класса в JSON может отличаться от подписи в интерфейсе. Индексы выходов начинаются с нуля. Для каждого класса ниже — назначение, первая проверка и связанные уроки. Отметку запуска ищите у конкретной схемы. Стороннее расширение не устанавливается из этого справочника.','', ' · '.join(links),'']
    for i,group in enumerate(reg['menu'],1):
        text.extend([f'<a id="group-{i}"></a>',f'## {group}',''])
        for name,obj in allnodes.items():
            if obj['group']!=group:continue
            text.extend([f'### {name}','',obj['about'],'','**Проверьте.** '+obj['tip'],''])
            pairs=[f'`[{j}] {label}`'+(f' · `{t}`' if label!=t else '')for j,(t,label)in enumerate(obj['outputs'])]
            if pairs:text.extend(['Выходы: '+', '.join(pairs)+'.',''])
            else:text.extend(['Нет выходных портов для следующей ноды.',''])
            if obj['pack']:text.extend([f"Пакет: `{obj['pack']}`. Сверьте его версию и происхождение до запуска.",''])
            ids=list(dict.fromkeys(k[:5] for k in obj['files']));text.extend(['В уроках: '+', '.join(f'[{k}](book/lessons/{k}.md)' for k in ids)+'.',''])
    return '\n'.join(text)

if __name__=='__main__':
    from wiring import matrices
    d=index(matrices(read(SRC/'inventory.json')));print('sections',len(d['menu']),'classes',len(d['nodes']),'occurrences',sum(x['count']for x in d['nodes'].values()))
