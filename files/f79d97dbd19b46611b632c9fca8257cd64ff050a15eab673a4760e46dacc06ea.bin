"""Read-only local comparison of PNGs. Requires Pillow; never changes the two originals."""
from PIL import Image,ImageChops,ImageStat
import argparse,json,math,hashlib
from pathlib import Path

def compare(a,b,mask=None):
    with Image.open(a) as s,Image.open(b) as t:
        if s.size!=t.size:raise ValueError(f'Размеры различаются: {s.size} / {t.size}. Автоматически не масштабируем.')
        x=s.convert('RGB');y=t.convert('RGB');d=ImageChops.difference(x,y);q=d.getchannel(0)
        for k in (1,2):q=ImageChops.lighter(q,d.getchannel(k))
        chosen=None
        if mask:
            with Image.open(mask) as m:
                if m.size!=s.size:raise ValueError('Ширина или высота маски не совпадает с исходником')
                chosen=m.convert('RGB').getchannel(0).point([255]+[0]*255)
        hist=q.histogram(mask=chosen);n=sum(hist);changed=sum(hist[1:]);
        if not n:raise ValueError('У этой маски нет ни одного нулевого пикселя — нечего проверять снаружи')
        stats=ImageStat.Stat(d,mask=chosen);return {'resolution':list(x.size),'area':'red == 0' if mask else 'all','pixels_checked':n,'different_pixels':changed,'max_abs_rgb':max(i for i,v in enumerate(hist) if v),'mean_abs_rgb':round(sum(stats.mean)/3,6),'same_rgb':not changed}

def main():
    a=argparse.ArgumentParser(description='Сравнение RGB без учёта метаданных или альфа-канала. Нулевой красный канал маски считается внешней областью.');a.add_argument('A',type=Path);a.add_argument('B',type=Path);a.add_argument('--outside',type=Path);args=a.parse_args();print(json.dumps(compare(args.A,args.B,args.outside),ensure_ascii=False,indent=2))
if __name__=='__main__':main()
