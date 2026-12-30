"""The published index and authored lesson records are separate sources of truth."""
from pathlib import Path
import json,sys,hashlib,re,os
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'src'
TEXT=SRC/'lessons'
OUT=ROOT/'book'
DATA=ROOT/'assets'
CHECK=ROOT/'verification'
_work=Path.home()/'.cache'/'nightpost-qa'
if (SRC/'run_local.py').is_file():_work=Path.home()/'.hermes/cache/scratch/comfy-lab-v1'
TMP=Path(os.environ.get('NP_WORKDIR',str(_work)))

def encode(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)
def store(p,data,check=False):
    p=Path(p)
    if not check:p.parent.mkdir(parents=True,exist_ok=True)
    if not isinstance(data,(bytes,str)):data=encode(data)+'\n'
    if isinstance(data,str):data=data.encode()
    if check:
        if not p.is_file() or p.read_bytes()!=data:raise ValueError(f'Файл сборки отличается: {p.name}')
    elif not p.is_file() or p.read_bytes()!=data:
        assert not p.is_symlink();p.write_bytes(data)
    return p

def digest(x):return hashlib.sha256(x if isinstance(x,bytes) else x.read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text('utf-8'))

def catalog():
    src=ROOT.parent/'src'
    if __name__=='__main__' and ('--snapshot' in sys.argv or '--compare-outline' in sys.argv):
        if not (src/'build.py').is_file() or not (src/'navigation.json').is_file():
            raise SystemExit('Эта команда только для авторского проекта с исходным оглавлением.')
        sys.path.insert(0,str(src));import build
        from edition import updated
        obj=updated(build.catalog())
        if '--compare-outline' in sys.argv:store(SRC/'catalog.json',obj,check=True)
        return obj
    return read(SRC/'catalog.json')
C=catalog();TOP=C['rows'];CFG=C['chapters'];

def parse(file):
    rows={};v=None
    for k,line in enumerate(file.read_text('utf-8').splitlines(),1):
        line=line.strip()
        if not line or line.startswith('//'):continue
        sign, s=line[:1],line[1:].strip();at=f'{file.name}:{k}'
        if sign=='@':
            id,minutes=s.split(maxsplit=1);assert id in TOP and id not in rows and id[:2]==file.stem,(at,id)
            rows[id]=v=dict(id=id,minutes=int(minutes),steps=[],issues=[],examples=[],tables=[],files=[])
        elif sign in '=+*^':
            f={'=':'idea','+':'transfer','*':'need','^':'pause'}[sign];assert f not in v and s,at;v[f]=s
        elif sign in '!?':
            a,b=map(str.strip,s.split('|',1));assert a and b,at
            if sign=='!':v['issues'].append([a,b])
            else:assert 'quiz' not in v,at;v['quiz']=[a,b]
        elif sign in '>%':
            a,b=map(str.strip,s.split('|',1));assert a and b,at
            v['steps' if sign=='>' else 'examples'].append([a,b.replace('\\n','\n')])
        elif sign=='~':v['files'].append(s)
        elif sign==':':
            table=[[p.strip() for p in row.split('|')] for row in s.split(';;')];assert len(table)>1 and len({len(row) for row in table})==1,(at,table);v['tables'].append(table)
        else:raise ValueError((at,line[:60]))
    return rows

def lessons(partial=False):
    rows={}
    for p in sorted(TEXT.glob('??.txt')):
        data=parse(p);assert not set(rows)&set(data);rows.update(data)
    for id,r in rows.items():
        for k in ('idea','need','steps','issues','quiz','transfer'):assert r.get(k),(id,k)
        assert len(r['steps'])>=3 and 1<=r['minutes']<=480,id
        assert len(encode(r))>735,(id,'Слишком кратко')
        assert not any(term in encode(r) for term in ['/home/','/Users/','TODO','TBD','<<','localhost:3000']),(id,'личный путь или заглушка')
        for f in r['files']:assert not f.startswith('/') and '..' not in f.split('/'),(id,f)
    if not partial:assert list(rows)==list(TOP), sorted(set(TOP)^set(rows))
    return rows

if __name__=='__main__':
    if '--snapshot' in sys.argv:store(SRC/'catalog.json',C)
    data=lessons('--partial' in sys.argv)
    print('Lessons:',len(data),'of',len(TOP),'topics. Chapters:', {i:sum(k.startswith(i+'.') for k in data) for i in sorted({k[:2] for k in data})})