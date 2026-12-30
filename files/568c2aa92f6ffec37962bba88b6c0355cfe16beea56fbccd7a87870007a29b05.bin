"""Short, opt-in manual exercise on one fixed graph from 16.09. Python 3.10+ and Pillow.
Use a new private directory. No queue action on import, export, status or recovery.
"""
from pathlib import Path
from urllib.parse import urlencode
from hashlib import sha256
from http.client import HTTPConnection
from time import monotonic,sleep
from io import BytesIO
from uuid import uuid4,UUID
import argparse, json, os

SEEDS=(271828,271829,271830)
LOCK='18c659b7f7d79a069a02821b0fffc36f641fba649510b099f9ce6bfad421c56a'
BASE=Path(__file__).resolve().parent
WEIGHT='waiIllustriousSDXL_v170.safetensors'

def call(path,body=None,raw=False):
    conn=HTTPConnection('127.0.0.1',8188,timeout=20)
    try:
        encoded=json.dumps(body).encode() if body is not None else None
        if encoded is not None and path!='/prompt':raise ValueError('POST разрешён только в /prompt')
        conn.request('POST' if encoded is not None else 'GET',path,body=encoded,headers={'Content-Type':'application/json'})
        reply=conn.getresponse();data=reply.read(16*1024*1024+1)
        if len(data)>16*1024*1024:raise ValueError('слишком большой ответ')
        if reply.status!=200:raise ValueError(f'локальный HTTP {reply.status}; проверьте журнал, POST не повторять')
        return data if raw else json.loads(data)
    finally:conn.close()

def fixed():
    data=(BASE/'api/16.09.json').read_bytes()
    if sha256(data).hexdigest()!=LOCK:raise ValueError('этот пример работает только с проверенным исходным API-файлом 16.09')
    graph=json.loads(data);s=[v['inputs'] for v in graph.values() if v['class_type']=='KSampler']
    if len(s)!=2 or sorted(v['cfg'] for v in s)!=[3.,7.] or s[0]['seed']!=s[1]['seed']:raise ValueError('ожидалась пара 3/7')
    return graph

def append(path,obj,first=False):
    with path.open('x' if first else 'a',encoding='utf-8') as f:
        f.write(json.dumps(obj,ensure_ascii=False)+'\n');f.flush();os.fsync(f.fileno())

def path_for(root,seed):
    if root.is_symlink():raise ValueError('нужна своя папка, не ссылка')
    q=root/f'{seed}.jsonl'
    if q.is_symlink():raise ValueError('журнал не должен быть ссылкой')
    return q

def make(seed,uid):
    graph=fixed();samplers=[v['inputs'] for v in graph.values() if v['class_type']=='KSampler'];sid=samplers[0]['seed'][0]
    if graph[sid]['class_type']!='PrimitiveInt':raise ValueError('ожидался общий INT')
    graph[sid]['inputs']['value']=seed;prefix='NightPostSweep/'+uid+'/'
    for n in graph.values():
        if n['class_type']=='SaveImage':n['inputs']['filename_prefix']=prefix+n['inputs']['filename_prefix'].rsplit('/',1)[1]
    return graph,prefix

def verify_png(b):
    from PIL import Image
    with Image.open(BytesIO(b)) as im:
        if im.format!='PNG' or im.size!=(832,832):raise ValueError('неверный размер или тип файла')
        im.load()

def collect(root,seed,wait=0):
    log=path_for(root,seed);lines=[json.loads(s) for s in log.read_text('utf-8').splitlines()];uid=str(UUID(lines[0]['intent']));pid=str(UUID(next((row['ack'] for row in lines if 'ack' in row),uid)));graph,prefix=make(seed,uid)
    if lines[-1].get('complete'):
        for name in ('A','B'):
            p=root/f'{seed}-{name}.png'
            if p.is_symlink() or sha256(p.read_bytes()).hexdigest()!=lines[-1]['sha256'][name]:raise ValueError('изменён локальный файл; проверьте резервную копию')
        return 'Уже готово, повтор не нужен.'
    end=monotonic()+wait;delay=.5
    while True:
        item=call('/history/'+pid).get(pid)
        if item:break
        if monotonic()>=end:
            q=call('/queue');active=any(len(r)>1 and r[1]==pid for key in ('queue_running','queue_pending') for r in q.get(key,[]))
            if not active:
                # Задание могло завершиться между GET истории и GET очереди.
                item=call('/history/'+pid).get(pid)
                if item:break
            raise ValueError(('Задание в очереди.' if active else 'Статус неизвестен.')+' Сверьте ID и output/'+prefix+'; только --recover, без повторного POST.')
        sleep(delay);delay=min(3,delay*1.35)
    if not item['status'].get('completed') or item['status'].get('status_str')!='success':raise ValueError('задание не завершилось успешно; проверьте свою историю')
    actual=item['prompt'][2]
    for k,node in graph.items():
        if actual[k]['inputs']!=node['inputs'] or actual[k]['class_type']!=node['class_type']:raise ValueError('ответ относится к другой схеме')
    hashes={};slots={}
    for k,node in graph.items():
        if node['class_type']!='SaveImage':continue
        name=node['inputs']['filename_prefix'].rsplit('/',1)[1];(o,)=item['outputs'][k]['images'];fn=o['filename']
        if o['type']!='output' or o['subfolder'].replace('\\','/')!=prefix.rstrip('/') or not fn.startswith(name+'_') or any(t in fn for t in ('/','\\','..')):raise ValueError('неверный путь результата')
        b=call('/view?'+urlencode({s:o[s] for s in ('filename','subfolder','type')}),raw=True);verify_png(b);p=root/f'{seed}-{name}.png'
        if p.is_symlink():raise ValueError('недопустимая ссылка')
        if p.exists():
            if p.read_bytes()!=b:raise ValueError('уже есть другой PNG; исходник сохранён')
        else:
            with p.open('xb') as f:f.write(b)
        hashes[name]=sha256(b).hexdigest();slots[name]=k
    if sorted(hashes)!=['A','B']:raise ValueError('нет пары')
    append(log,{'complete':True,'pid':pid,'slots':slots,'sha256':hashes});return 'Оба файла проверены: '+str(seed)

def submit(root,seed):
    from PIL import Image
    log=path_for(root,seed)
    if log.exists():raise ValueError('запись уже существует: разрешено только --recover')
    if WEIGHT not in call('/models/checkpoints'):raise ValueError('нет проверенной модели '+WEIGHT)
    q=call('/queue')
    if q['queue_running'] or q['queue_pending']:raise ValueError('сервер занят; запрос не отправлен')
    uid=str(uuid4());graph,prefix=make(seed,uid);root.mkdir(exist_ok=True,parents=True)
    append(log,{'intent':uid,'seed':seed,'prefix':prefix,'API_SHA256':LOCK,'cfg':[3,7]},first=True)
    ack=call('/prompt',{'prompt':graph,'prompt_id':uid,'client_id':str(uuid4())})
    pid=str(UUID(ack['prompt_id']));append(log,{'ack':pid,'node_errors':bool(ack.get('node_errors'))})
    if ack.get('node_errors'):raise ValueError('неполный приём графа: не повторяйте POST')
    return collect(root,seed,240)

def grid(root):
    from PIL import Image,ImageDraw
    image=Image.new('RGB',(960,3*516),'#102323');d=ImageDraw.Draw(image)
    for i,seed in enumerate(SEEDS):
        rows=[json.loads(s) for s in path_for(root,seed).read_text('utf-8').splitlines()]
        if not rows[-1].get('complete'):raise ValueError('строка не готова: '+str(seed))
        for j,name in enumerate('AB'):
            p=root/f'{seed}-{name}.png'
            if p.is_symlink() or sha256(p.read_bytes()).hexdigest()!=rows[-1]['sha256'][name]:raise ValueError('не совпал контрольный файл')
            with Image.open(p) as im:image.paste(im.convert('RGB').resize((480,480),Image.Resampling.LANCZOS),(480*j,516*i))
            d.text((480*j+12,516*i+490),f'{seed}     {name}  /  CFG {(3,7)[j]}     node {rows[-1]["slots"][name]}',fill='white')
    with (root/'grid.png').open('xb') as out:image.save(out,format='PNG')
    return 'grid.png'

def main():
    a=argparse.ArgumentParser(description='Одна строка за раз. Только свой сервер 127.0.0.1:8188. Без --submit нет POST. Для загрузки и сетки нужен Pillow.',allow_abbrev=False)
    a.add_argument('--dir',default=Path('nightpost-series'),type=Path);opts=a.add_mutually_exclusive_group();opts.add_argument('--submit',type=int,choices=SEEDS);opts.add_argument('--recover',type=int,choices=SEEDS);opts.add_argument('--grid',action='store_true');v=a.parse_args()
    try:
        fixed()
        if v.submit:print(submit(v.dir,v.submit))
        elif v.recover:print(collect(v.dir,v.recover))
        elif v.grid:print(grid(v.dir))
        else:
            for s in SEEDS:print(s,'A=3 B=7','есть журнал' if path_for(v.dir,s).exists() else 'нет записи')
            print('План, без сети. Фиксированный SDXL:',WEIGHT)
    except Exception as e:a.error(str(e)[:280]+' Если создан журнал, сначала сверка --recover, НЕ повторяйте POST.')
if __name__=='__main__':main()