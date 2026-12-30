"""16.10 · Создать или сверить SHA256SUMS в своей подготовленной папке. Не архиватор и не сканер секретов."""
import argparse
import hashlib
from pathlib import Path
import sys

NAME='SHA256SUMS'

def sha(file):
    h=hashlib.sha256()
    with file.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()

def snapshot(folder):
    if not folder.is_dir() or folder.is_symlink():raise ValueError('Укажите обычную папку, не ссылку.')
    if folder.resolve() in (Path.home(),Path(folder.resolve().anchor)):raise ValueError('Нужна отдельная папка сдачи.')
    data={}
    for p in sorted(folder.rglob('*')):
        name=p.relative_to(folder).as_posix()
        if p.is_symlink():raise ValueError('Не включайте символьные ссылки: '+name)
        if any(s.startswith('.') for s in p.relative_to(folder).parts):raise ValueError('Проверьте скрытый путь: '+name)
        if p.is_dir():continue
        if not p.is_file():raise ValueError('Необычный тип файла: '+name)
        if name==NAME:continue
        if not name.isprintable() or '\\' in name:raise ValueError('Неоднозначное имя файла')
        if p.suffix.lower() in ('.safetensors','.gguf','.ckpt','.pt','.pth','.pem','.key','.env','.session','.bin'):raise ValueError('Уберите веса и секретные файлы: '+name)
        data[name]=sha(p)
    if not data:raise ValueError('Нет файлов для проверки.')
    return ''.join(f'{v}  {k}\n' for k,v in data.items())

def main():
    p=argparse.ArgumentParser(description='Создать новый SHA256SUMS или сравнить с ним текущий состав, включая лишние файлы.')
    p.add_argument('action',choices=['create','check']);p.add_argument('folder',type=Path);a=p.parse_args()
    try:
        data=snapshot(a.folder);idx=a.folder/NAME
        if a.action=='create':
            with idx.open('x',encoding='utf-8',newline='\n') as f:f.write(data)
        elif idx.read_text('utf-8')!=data:raise ValueError('Состав или содержимое изменилось. Сравните с исходной версией. Не подменяйте контрольный список.')
    except (OSError,ValueError) as e:p.error(str(e))
    print(('Записано' if a.action=='create' else 'Совпало')+' файлов:',len(data.splitlines()))
    print('Проверьте отдельную доверенную копию списка, права, приватность и воспроизведение вручную.')
if __name__=='__main__':main()
