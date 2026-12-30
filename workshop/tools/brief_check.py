"""13.07 · автономный разбор полей, а не исполнение ответа модели. Python 3.10+."""
import argparse
import json
from pathlib import Path
import re

KEYS=('hero','action','light','keep')
TEST={'hero':'Мира в жёлтом плаще','action':'ставит посылку','light':'тёплый фонарь','keep':'один синий значок луны'}

def unique(pairs):
    obj={}
    for key,value in pairs:
        if key in obj:raise ValueError(f'повтор поля {key!r}')
        obj[key]=value
    return obj

def parse(text):
    if len(text)>12000:raise ValueError('слишком большой ответ')
    text=text.strip()
    if not text:raise ValueError('ответ пуст')
    if text.startswith('{') or text.startswith('['):
        data=json.loads(text,object_pairs_hook=unique)
        if not isinstance(data,dict):raise ValueError('нужен объект JSON')
    else:
        pairs=[]
        for n,line in enumerate(text.splitlines(),1):
            m=re.fullmatch(r'([a-z]+):[ \t]*(.*)',line)
            if not m:raise ValueError(f'строка {n}: нужно имя: значение')
            pairs.append(m.groups())
        data=unique(pairs)
    if set(data)!=set(KEYS):raise ValueError('ожидались только поля: '+', '.join(KEYS))
    out={}
    for key in KEYS:
        v=data[key]
        if not isinstance(v,str) or not v.strip():raise ValueError('пустое или нестроковое поле: '+key)
        if len(v)>400 or not v.isprintable() or any(q in v for q in ('{{','}}','<|','```','\n')):raise ValueError('проверьте поле: '+key)
        out[key]=v.strip()
    return out

def check():
    assert parse(json.dumps(TEST,ensure_ascii=False))==TEST
    text='\n'.join(k+': '+v for k,v in TEST.items());assert parse(text)==TEST
    tests=['', '[]', '{}', text+'\nhero: Стас', text+'\nextra: текст',text.replace('ставит посылку','  '),json.dumps({**TEST,'keep':4}),json.dumps({**TEST,'light':'{{light}}'}),json.dumps(TEST)[:-1],json.dumps(TEST)[:-1]+', "hero":"x"}',json.dumps({**TEST,'action':'строка\nвторая'})]
    for sample in tests:
        try:parse(sample)
        except ValueError:pass
        else:raise AssertionError('принят некорректный образец')
    print('Проверено: 2 корректных образца, отклонено:',len(tests))

if __name__=='__main__':
    p=argparse.ArgumentParser(description='Проверить структуру брифа; результат не отправляется в ComfyUI.')
    p.add_argument('file',type=Path,nargs='?');p.add_argument('--test',action='store_true');args=p.parse_args()
    if args.test:check()
    elif args.file:
        try:
            if not args.file.is_file() or args.file.stat().st_size>48000:raise ValueError('нужен небольшой текстовый файл')
            result=parse(args.file.read_text('utf-8-sig'))
        except (ValueError,OSError) as exc:p.error(str(exc)+'; сохраните ручную версию, не запускайте рендер')
        print('Черновик для проверки человеком: '+', '.join(result.values()))
    else:p.print_help()
