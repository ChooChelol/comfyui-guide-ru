"""Absolute difference of two RGB images. Creates one new PNG; never overwrites a file."""
from PIL import Image,ImageChops
from pathlib import Path
import argparse

def main():
    p=argparse.ArgumentParser(description='Разность |A-B| для RGB в исходном размере. Без перезаписи.');p.add_argument('left',type=Path);p.add_argument('right',type=Path);p.add_argument('dest',type=Path);p.add_argument('--gain',type=int,default=1,choices=[1,2,4,8,16]);a=p.parse_args()
    if a.dest.suffix.lower()!='.png':p.error('Для результата используйте имя с расширением .png')
    with Image.open(a.left) as A,Image.open(a.right) as B:
        if A.size!=B.size:p.error('Несовпадение размеров, автоматического масштабирования нет')
        d=ImageChops.difference(A.convert('RGB'),B.convert('RGB'));d=d.point(lambda x:min(255,x*a.gain))
        with a.dest.open('xb') as f:d.save(f,format='PNG')
    print('RGB, множитель:',a.gain, 'размер:',d.size)
if __name__=='__main__':main()
