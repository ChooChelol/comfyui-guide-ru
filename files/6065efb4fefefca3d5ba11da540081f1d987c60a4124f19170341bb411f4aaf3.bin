"""Check two disjoint folders of captioned images; read-only, needs Pillow."""
from pathlib import Path
import hashlib,json,argparse,sys,collections
from PIL import Image,ImageOps

EXTS={'.jpeg','.jpg','.png','.bmp','.webp'}

def check(a,b):
    seen={};problems=[];records=[]
    a,b=Path(a).resolve(),Path(b).resolve()
    if not a.is_dir() or not b.is_dir() or a==b or a.is_relative_to(b) or b.is_relative_to(a):raise ValueError('Нужны две разные непересекающиеся папки')
    for tag,root in [('train',a),('holdout',b)]:
        groups=collections.defaultdict(list);texts={}
        for p in root.iterdir():
            if p.is_symlink() or p.is_dir():problems.append(f'{tag}/{p.name}: вложенные каталоги и ссылки не анализируются');continue
            if p.suffix.lower() in EXTS:groups[p.stem].append(p)
            if p.suffix.lower()=='.txt':
                if p.stem in texts:problems.append(f'{tag}/{p.name}: повтор основы подписи')
                texts[p.stem]=p
        if not groups:problems.append(tag+': нет изображений')
        for nm in sorted(set(texts)-set(groups)):problems.append(f'{tag}/{nm}: текст без изображения')
        for nm,paths in sorted(groups.items()):
            if len(paths)!=1:problems.append(f'{tag}/{nm}: неоднозначная основа')
            if nm not in texts:problems.append(f'{tag}/{nm}: нет подписи')
            else:
                try:
                    if not texts[nm].read_text('utf-8-sig').strip():problems.append(f'{tag}/{nm}: пустая подпись')
                except UnicodeDecodeError:problems.append(f'{tag}/{nm}: нужна кодировка UTF-8')
            for p in paths:
                key=tag+'/'+p.name
                try:
                    with Image.open(p) as raw:
                        if raw.width*raw.height>50000000:raise ValueError('слишком большое изображение')
                        im=ImageOps.exif_transpose(raw).convert('RGBA');sha=hashlib.sha256(str(im.size).encode()+im.tobytes()).hexdigest()
                        if sha in seen:problems.append(key+': совпадение пикселей с '+seen[sha])
                        else:seen[sha]=key
                        records.append({'item':key,'width':im.width,'height':im.height,'pixel_sha256':sha})
                except (OSError,ValueError,Image.DecompressionBombError):problems.append(key+': не прочитано или превышен лимит')
    return {'images':records,'errors':problems,'scope':'Прямые пары без вложенных каталогов; только точные дубли пикселей. Ракурсы, серии, смысл, разрешения автора проверяются вручную.'}
if __name__=='__main__':
    a=argparse.ArgumentParser(description='Сверка изображений и подписей в двух каталогах');a.add_argument('train');a.add_argument('holdout');p=a.parse_args();d=check(p.train,p.holdout);print(json.dumps(d,ensure_ascii=False,indent=2));sys.exit(1 if d['errors'] else 0)
