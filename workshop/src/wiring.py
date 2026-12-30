"""Read the teacher's editor JSON as a student would, following even nested links.

Only authored graph data is used. A control wired to another node is NOT presented
as its inactive widget default. Compare every source, slot and literal with the
recipe, independently of the editor QA. No local paths, history, private API or HTTP.
"""
from course import *
import collections,html

# Frontend-generated upload buttons and temp assets are not effective parameters.
HIDDEN={'Load3D':{'image','upload 3d model','upload extra resources','clear'},'Load3DAdvanced':{'viewport_state'}}

def flatten(w):
    groups={obj['id']:obj for obj in w['definitions']['subgraphs']}
    def decode(edge):
        return edge if isinstance(edge,list) else [edge[k] for k in ('id','origin_id','origin_slot','target_id','target_slot','type')]
    result={}
    def walk(page,prefix='',label='',entered=()):
        ns={node['id']:node for node in page['nodes']}
        net={(d,i):(s,j) for _,s,j,d,i,_ in map(decode,page['links'])}
        assert len(net)==len(page['links'])
        resolved={}
        def output(source,slot):
            if source==-10:return entered[slot]
            node=ns[source];typ=node['type'];id=prefix+str(source)
            if typ in groups:
                if source not in resolved:
                    parents=[output(*net[source,k]) for k in range(len(node['inputs']))]
                    resolved[source]=walk(groups[typ],id+':',node.get('title',''),parents)
                return resolved[source][slot] if slot is not None else None
            assert typ!='MarkdownNote' and slot<len(node['outputs'])
            return [id,slot]
        for n in page['nodes']:
            if n['type']=='MarkdownNote':continue
            if n['type'] in groups:
                sub=groups[n['type']]
                if any(c['type']!='MarkdownNote' for c in sub['nodes']):output(n['id'],None)
                continue
            inputs={s['name']:output(*net[n['id'],i]) for i,s in enumerate(n['inputs']) if s['link'] is not None}
            key=prefix+str(n['id']);assert key not in result;result[key]=(n,inputs,label)
        return [output(*net[-20,i]) for i in range(len(page.get('outputs',[])))]
    walk(w);return result

def trace(g,w):
    raw=flatten(w);assert set(raw)==set(g.api)==set(g.widgets),g.name
    seq=sorted(raw,key=lambda k:int(k.split(':')[-1]));nodes=[]
    for key in seq:
        obj,links,group=raw[key];cls=obj['type'];target=g.api[key]
        assert cls==target['class_type']
        fields=[];actual=dict(links);values=obj.get('widgets_values',[]);names=g.widgets[key]
        assert len(names)==len(values),(g.name,cls,key)
        for name,value in zip(names,values):
            if name in links or name=='$file':continue
            if name.startswith('$control_'):
                if name[len('$control_'):] not in links:fields.append([name[len('$control_'):]+' · после Run',value])
                continue
            actual[name]=value
            if name not in HIDDEN.get(cls,()):fields.append([name,value])
        assert encode(actual)==encode(target['inputs']),(g.name,key,actual,target['inputs'])
        ports=[[x['name'],x['type']] for x in obj.get('outputs',[])]
        nodes.append({'key':key,'kind':cls,'title':' '.join(obj['title'].split()),'group':group,'set':fields,'in':[[dest,*source] for dest,source in links.items()],'out':ports})
    return nodes

def matrices(index,authored=False):
    from graphs import recipes
    from fold import adapt
    data={}
    for g in recipes():
        if g.name not in index:continue
        file=OUT/'workflows'/g.name[:2]/(g.name+'.json');assert digest(file)==index[g.name]['sha256']
        # Fold scopes API names when the recipe represents a real nested editor block.
        if g.name in ('15.02-fold','15.07-checked') or g.id=='16.08':
            w=g.finish(lessons(True)[g.id]);adapt(g,w)
        data[g.name]=trace(g,read(file))
        if authored:
            tested=read(TMP/'spec'/(g.name+'.json'));assert tested['sha256']==digest(file) and encode(tested['prompt'])==encode(g.api),g.name
    assert set(index)==set(data)
    return data

def texttable(nodes):
    fields=['<details><summary>Откуда идёт провод · разбор по нодам</summary>','','Показаны только подключённые входы. Индекс выхода в квадратных скобках начинается с нуля. Двоеточие в номере отделяет подграф от внутренней ноды.','','| № и класс | Роль | Подключения: вход ← источник |','|---|---|---|']
    bykey={q['key']:q for q in nodes}
    for n in nodes:
        connected=[]
        for name,key,j in n['in']:
            port=bykey[key]['out'][j];source=port[0] if port[0]==port[1] else port[0]+' · '+port[1]
            connected.append(f'`{name}` ← {key} · `{source}` [{j}]')
        line=('; '.join(connected) or 'Нет проводов на входе').replace('|','&#124;')
        title=html.escape(n['title']).replace('|','&#124;')
        fields.append(f"| {n['key']} · `{n['kind']}` | {title} | {line} |")
    return [*fields,'','</details>','']

if __name__=='__main__':
    items=matrices(read(SRC/'inventory.json'),'--lab' in sys.argv);nodes=[n for row in items.values() for n in row]
    print(encode({'workflows':len(items),'nodes':len(nodes),'connections':sum(len(n['in']) for n in nodes),'widget_rows':sum(len(n['set']) for n in nodes),'inside_groups':sum(bool(n['group']) for n in nodes),'count_by_type':len({n['kind']for n in nodes})}))
