"""A deterministic two-level graph, derived from a roundtrip of Convert to Subgraph.
Note pages remain separate. The compiled node keys are namespaced by ComfyUI.
"""
from graphs import *

def move(g,w,ids,outer,display,ports,style=1,loc=(482,408)):
    body=set(ids);ns=[x for x in w['nodes'] if x['id'] in body];remaining=[x for x in w['nodes'] if x['id'] not in body];assert len(ns)==len(ids)
    k=g.name+'/'+str(outer);shift=min(z['pos'][0] for z in ns)-251;top=min(z['pos'][1] for z in ns)-190
    for n in ns:n['pos']=[n['pos'][0]-shift,n['pos'][1]-top]
    sub=page(k,display,ns);left=[e for e in w['links'] if e[1] not in body and e[3] not in body];inside=[];outgoing={};outtypes={}
    sub['inputNode']['bounding']=[86,248,122,140];sub['outputNode']['bounding'][1]=240
    last=w['last_link_id'];node=portal(outer,*loc,489,display,sub,style);node['size']=[492,230]
    for i,(sn,slot,label,field) in enumerate(ports):
        edges=[e for e in w['links'] if e[1]==sn and e[2]==slot and e[3] in body];assert edges,(outer,sn,slot);typ=edges[0][-1];old=[e[0] for e in edges];last+=1
        # Keep connections to consumers outside this block.
        port=next(n for n in remaining if n['id']==sn)['outputs'][slot];port['links']=[q for q in port['links'] if q not in old]+[last]
        left.append([last,sn,slot,outer,i,typ]);node['inputs'].append(dict(name=field,type=typ,link=last,label=label))
        sub['inputs'].append(dict(id=UID(k+'/in'+str(i)),name=field,type=typ,linkIds=old,label=label,pos=[208,274+20*i]))
        for lid,s,a,t,b,d in edges:inside.append(dict(id=lid,origin_id=-10,origin_slot=i,target_id=t,target_slot=b,type=d))
    for lid,s,a,t,b,d in w['links']:
        if s in body and t in body:inside.append(dict(id=lid,origin_id=s,origin_slot=a,target_id=t,target_slot=b,type=d))
        elif s in body:
            # Several consumers can share one exposed output.
            if (s,a) not in outgoing:
                i=len(outgoing);outgoing[s,a]=i;last+=1
                slot=next(n for n in ns if n['id']==s)['outputs'][a];slot['links']=[l[0] for l in w['links'] if l[1]==s and l[2]==a and l[3] in body]+[last]
                node['outputs'].append(dict(name=d,type=d,links=[],slot_index=i));sub['outputs'].append(dict(name=d,type=d,id=UID(k+'/out'+str(i)),linkIds=[last],pos=[sub['outputNode']['bounding'][0],264+20*i]))
                inside.append(dict(id=last,origin_id=s,origin_slot=a,target_id=-20,target_slot=i,type=d))
            i=outgoing[s,a];node['outputs'][i]['links'].append(lid);left.append([lid,outer,i,t,b,d])
    assert len(inside)==sum(l[3] in body for l in w['links'])+len(outgoing)
    sub['links']=sorted(inside,key=lambda q:q['id']);sub['state'].update(lastLinkId=last,lastNodeId=w['last_node_id']);w['definitions']['subgraphs'].append(sub)
    w['last_link_id']=last;w['links']=left;w['nodes']=remaining+[node];
    for j,n in enumerate(w['nodes']):n['order']=j
    def scoped(key):return f'{outer}:{key}' if key.isdigit() and int(key) in body else key
    g.api={scoped(key):n for key,n in g.api.items()};g.widgets={scoped(key):a for key,a in g.widgets.items()}
    for n in g.api.values():
        for arg in n['inputs'].values():
            if isinstance(arg,list) and isinstance(arg[0],str):arg[0]=scoped(arg[0])
    return w

def adapt(g,w):
    if g.id=='15.03':
        w['extra']['linearData']={'inputs':[['1','image'],['2','value']],'outputs':['5']};w['extra']['linearMode']=False
    elif g.name in ('15.02-fold','15.07-checked'):
        check=g.id=='15.07';p=[(2,0,'Ширина · px','width'),(1,0,'Источник','image')]
        if check:p+=[(3,0,'Включить ресайз','enabled')]
        move(g,w,[4,5,6,7] if check else [3,4,5],80,'Выбор и PNG' if check else 'Ресайз и PNG',p,0,(540,494));w['extra']['ds']['scale']=.77
    elif g.id=='16.08':
        for item in g.parts:move(g,w,*item)
    return w