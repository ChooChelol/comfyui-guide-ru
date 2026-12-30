"""The only JavaScript dependent feature here is the visual shell. Verify the raw package offline as well."""
from course import *
import csv, re, sys, base64, json, zipfile, io, struct, unicodedata, collections
from urllib.parse import unquote, urlsplit


def read_book(path=ROOT/'START.html'):
    body=path.read_text('utf-8');a='<script type="application/json" id="payload">';assert body.count(a)==1
    assert '@@PAYLOAD@@' not in body and '@@CODE@@' not in body and not re.search(r'<script[^>]+\bsrc\s*=',body,re.I)
    code=body.split(a,1)[1].split('</script>',1)[0];return json.loads(code)


def check(book):
    styles=read(SRC/'catalog.json');keys=list(styles['rows']);r=book['rows'];assert len(keys)==235 and list(r)==keys
    ids=[k for c in book['chapters'] for k in c['items']];assert ids==keys and len(book['chapters'])==17
    assert list(book['routes'])==styles['routes'] and len(book['routes'])==19
    study=book['study_order'];assert study==styles['study_order'] and sorted(study)==keys
    assert study.index('02.11')<study.index('02.10') and '02.11' in r['02.10']['pre'] and '03.09' in r['03.12']['pre']
    assert all(r[k]['zero'] and r[k]['res']=='0' for k in ('01.10','01.12'))
    rows=lessons();inv=read(SRC/'inventory.json');facts=read(CHECK/'results.json');cards=read(SRC/'cards.json');ci=read(CHECK/'cards.json');assert not ci['browser_errors'] and not ci['submissions']
    assert set(inv)==set(book['graphs'])==set(facts['workflows'])==set(book['verified'])==set(book['audit']);assert set(cards)==set(ci['traces'])
    owner=collections.defaultdict(list);names=[];totalsteps=0;md_links=0;allclasses=set()
    assert set(book['wires'])==set(inv)
    for key,nodes in book['wires'].items():
        assert len(nodes)==inv[key]['nodes'] and {n['kind'] for n in nodes}==set(inv[key]['classes']),key
        graph={n['key']:n for n in nodes};assert len(nodes)==len(graph)
        for n in nodes:
            for name,uid,j in n['in']:
                assert name and uid in graph and 0<=j<len(graph[uid]['out']) and name not in {x[0]for x in n['set']},(key,n['key'],name)
    for k,item in inv.items():owner[item['topic']].append(k)
    assert not set(cards)&set(owner);assert set(owner)|set(cards)==set(keys)
    for k,ls in r.items():
        assert all(ls[p]==q for p,q in styles['rows'][k].items()),k
        for f in ('idea','need','steps','transfer','quiz','tables','examples','issues','minutes'):assert ls[f]==rows[k][f],(k,f)
        totalsteps+=len(ls['steps']);assert len(ls['steps'])>=3 and ls['issues'] and len(ls['quiz'])==2
        assert all(j in study[:study.index(k)] for j in ls['pre']+ls['one']),k
        for label,forbidden in [('zero',set('12')),('simple',set('2*+'))]:
            assert ls[label]==(not forbidden.intersection(ls['res']) and all(r[x][label] for x in ls['pre']) and (not ls['one'] or any(r[x][label] for x in ls['one']))),k
        assert bool(ls.get('card'))!=(k in owner)
        if k in cards:assert ls['card']==cards[k]['path'] and not ci['traces'][k]['bad']
        else:assert set(ls['graphs'])==set(owner[k]),k
        cited=set(re.findall(r'NP-[A-Za-z0-9._-]+\.(?:png|wav|mp4|glb|latent)',encode(rows[k])))
        names_ha={Path(t).name for t in ls['files']}|{f for x in ls.get('graphs',[]) for f in inv[x]['inputs']};assert cited<=names_ha,(k,cited-names_ha)
        for t in ls['files']:assert t in book['files'],(k,t)
        mentions=set(re.findall(r'(?:tools|assets|book|verification)/[a-zA-Z0-9._/-]+\.(?:png|wav|mp4|glb|py|md|csv|json|txt|toml|latent)',encode(rows[k])))
        linked=set(ls['files'])|{'assets/'+f for x in ls.get('graphs',[])for f in inv[x]['inputs']}
        assert mentions<=linked,(k,sorted(mentions-linked))
        for ref in ls.get('support',[]):assert ref in book['graphs'] and ref not in ls.get('graphs',[]),(k,ref)
        m=OUT/'lessons'/(k+'.md');s=m.read_text('utf8');assert s.startswith('# '+k+' · '+ls['title']) and all(t in s for t in [ls['task'],ls['check'],ls['transfer'],*ls['quiz'],*(v for t,v in ls['steps'])]),k
        if ls['kind']=='W':assert k in owner,(k,'рубрика граф без схемы')
    for route in book['routes']:
        seen=set()
        for k in route['items']:
            assert set(r[k]['pre'])<=seen and k not in seen and (not r[k]['one'] or len(seen.intersection(r[k]['one']))==1),(route['id'],k)
            seen.add(k)
        assert set(route['goals'])<=seen
    gh=collections.Counter();edges=0;found=set()
    for k,item in inv.items():
        test=facts['workflows'][k];g=book['graphs'][k];a=book['audit'][k];f=ROOT/g['path'];obj=read(f)
        assert test['editor']==g['sha256']==item['sha256']==digest(f) and test.get('roundtrip'),k
        assert test['level']==book['verified'][k] and bool(test['ran'])==a['ran'],k
        if test['ran']:assert test['compiled'] and (test['outputs'] or test.get('text_out')) and not test.get('missing'),k
        if test.get('missing'):assert not test['compiled'] and not test['ran'] and a['warnings'] and a['missing'] and item['tag']=='large',k
        assert obj['version']==0.4 and obj['id'] not in found;found.add(obj['id']);gh[test['level']]+=1
        assert len(obj['definitions']['subgraphs'])==test['pages']
        srcs=[obj]+obj['definitions']['subgraphs'];counts=collections.Counter();uuids={a['id'] for a in srcs[1:]}
        for part in srcs:
            assert part['id']==obj['id'] or part['id'] in uuids
            ns={n['id']:n for n in part['nodes']};assert len(ns)==len(part['nodes'])
            for node in ns.values():
                typ=node['type'];counts[typ]+=1
                if typ=='MarkdownNote':assert node['widgets_values']==[node['widgets_values_named']['text']]
                elif typ not in uuids:allclasses.add(typ)
            for edge in part['links']:
                if isinstance(edge,list):lid,source,slot,dest,port,typ=edge
                else:lid,source,slot,dest,port=[edge[i] for i in ('id','origin_id','origin_slot','target_id','target_slot')]
                if source not in (-10,-20):assert lid in ns[source]['outputs'][slot]['links'],(k,lid,source)
                if dest not in (-10,-20):assert ns[dest]['inputs'][port]['link']==lid,(k,lid,dest)
                edges+=1
        assert all(counts[t]==1 for t in uuids),k
        assert all('assets/'+i in book['files'] and i.startswith('NP-') for i in item['inputs'])
        assert item['topic'] in r and g['path'] in book['files']
    for k,t in cards.items():
        f=ROOT/t['path'];o=read(f);assert digest(f)==t['sha256']==ci['traces'][k]['sha256'];assert o['id'] not in found;found.add(o['id'])
        pages=o['definitions']['subgraphs'];assert len(pages)==t['pages'] and [n['type'] for n in o['nodes']if n['type']!='MarkdownNote']==[s['id']for s in pages]
        assert not o['links'] and all(not x['links'] and all(n['type']=='MarkdownNote' for n in x['nodes'])for x in pages)
    files=book['files'];assert set(f.name for f in DATA.glob('NP-*'))=={Path(p).name for p in files if p.startswith('assets/')}
    for path,(mime,txt,size)in files.items():
        f=ROOT/path;assert f.resolve().is_relative_to(ROOT) and not f.is_symlink() and f.is_file() and not Path(path).is_absolute();buf=base64.b64decode(txt,validate=True);assert size==len(buf) and buf==f.read_bytes(),path
        if path.endswith('.png'):assert buf[:8]==b'\x89PNG\r\n\x1a\n',path
        if path.endswith('.webp'):assert buf[8:12]==b'WEBP',path
        if path.endswith('.mp4'):assert buf[4:8]==b'ftyp' and mime=='video/mp4',path
        if path.endswith('.glb'):assert buf[:4]==b'glTF' and struct.unpack_from('<I',buf,8)[0]==len(buf),path
        if path.endswith('.flac'):assert buf[:4]==b'fLaC' and mime=='audio/flac',path
        if path.endswith('.wav'):assert buf[8:12]==b'WAVE' and mime=='audio/wav',path
        if path.endswith('.json'):json.loads(buf)
    for k,g in book['plates'].items():
        assert g['items'] and g['comment'];assert all('book/'+x['path']in files for x in g['items']),k
    for k,g in book['media'].items():
        for c in g['clips']:
            assert c['file']in files and (c['kind']=='audio' or c['poster']in files)
            assert digest(ROOT/c['file'])==c['sha256'] and 0<c['seconds']<8
            if c['kind']=='video':assert c['frames']==round(c['fps']*c['seconds'])
            if c.get('peaks'):assert len(c['peaks'])==100 and max(c['peaks'])>0 and c['hz']==48000
    for k,arr in book['guides'].items():assert all(t['file']in files and t['width'] and t['height'] for t in arr),k
    links=0
    for m in [*sorted((OUT/'lessons').glob('*.md')),*sorted(ROOT.glob('*.md')),*sorted((ROOT/'tools').rglob('*.md')),*sorted(CHECK.glob('*.md'))]:
        if m.name=='DESIGN.md':continue
        for name in re.findall(r'\]\(([^)\n]+)\)',m.read_text('utf8')):
            if name.startswith(('https://','http://','#')):continue
            v=urlsplit(name);file=(m.parent/unquote(v.path)).resolve();assert file.is_relative_to(ROOT) and file.is_file(),(str(m.relative_to(ROOT)),name)
            if file.name=='START.html' and v.fragment:assert v.fragment in r or v.fragment in ['home','lessons','routes','reference','journal','nodes'] or v.fragment.startswith('r/') and v.fragment[2:] in [x['id'] for x in book['routes']],(m.name,v.fragment)
            links+=1
    dictionary=book['directory']['nodes'];assert set(dictionary)==allclasses
    for cls,part in dictionary.items():
        assert part['files']==sorted(k for k,g in inv.items() if cls in g['classes']),cls
        assert part['count']==sum(sum(n['kind']==cls for n in book['wires'][k]) for k in part['files'])
        assert (ROOT/'NODES.md').read_text('utf-8').count('### '+cls+'\n')==1
    csvrows=list(csv.reader((ROOT/'WORKFLOWS.csv').read_text('utf-8-sig').splitlines(),delimiter=';'));assert len(csvrows)==1+len(inv)+len(cards) and all(len(r)==10 for r in csvrows)
    for row in csvrows[1:]:assert row[-1]==digest(ROOT/row[3]),row[:2]
    return {'lessons':len(r),'chapters':len(book['chapters']),'routes':len(book['routes']),'steps':totalsteps,'workflow_lessons':len(owner),'json':len(inv),'classes':len(allclasses),'edges':edges,'cards':len(cards),'compiled':sum(x['compiled']for x in facts['workflows'].values()),'ran':sum(x['ran']for x in facts['workflows'].values()),'levels':dict(gh),'extra_trials':len(facts['additional']),'illustrations':sum(len(v['items'])for v in book['plates'].values()),'editor_images':sum(len(v)for v in book['guides'].values()),'clips':sum(len(v['clips'])for v in book['media'].values()),'local_links':links,'attachments':len(files),'html':digest(ROOT/'START.html')}
if __name__=='__main__':print(encode(check(read_book())))