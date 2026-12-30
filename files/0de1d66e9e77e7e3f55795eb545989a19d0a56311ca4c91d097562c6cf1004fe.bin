"""Метки разнесённых тестовых ударов. WAV PCM16: только Python. Для MP4/FLAC нужен ffmpeg."""
import argparse, array, shutil, subprocess, sys, wave
from pathlib import Path


def samples(file):
    if file.stat().st_size > 64*1024**2: raise ValueError('Ожидается короткая проба до 64 МиБ.')
    if file.suffix.lower()=='.wav':
        with wave.open(str(file),'rb') as w:
            rate=w.getframerate()
            if w.getnchannels()!=1 or w.getsampwidth()!=2 or rate>192000 or w.getnframes()>30*rate:
                raise ValueError('Нужен моно WAV PCM16 не длиннее 30 с, до 192 кГц.')
            raw=w.readframes(w.getnframes())
    else:
        if file.suffix.lower() not in ('.mp4','.flac','.mkv','.mov') or not shutil.which('ffmpeg'):
            raise ValueError('Используйте WAV либо поставьте ffmpeg для MP4, MOV, MKV и FLAC.')
        rate=48000
        cmd=['ffmpeg','-nostdin','-v','error','-protocol_whitelist','file,pipe','-i',str(file.resolve()),'-map','0:a:0','-t','30','-ac','1','-ar',str(rate),'-f','s16le','pipe:1']
        raw=subprocess.run(cmd,capture_output=True,check=True,timeout=30).stdout
    x=array.array('h');x.frombytes(raw)
    if sys.byteorder!='little':x.byteswap()
    if not x: raise ValueError('Нет декодированных отсчётов.')
    return rate,x


def detect(x,hz,limit=.04,gap=.12):
    # Новая атака — после минимум gap секунд подряд ниже выбранного порога.
    found=[];last=-hz
    for i,a in enumerate(x):
        if abs(a)/32768>=limit:
            if i-last>=round(hz*gap):found.append(i/hz)
            if i/hz-found[-1]>.35:
                raise ValueError('Не найдено разнесённых коротких импульсов: слишком длинный сигнал выше порога. Проверьте фон.')
            last=i
    return found


def main():
    p=argparse.ArgumentParser(description='Две метки в тишине, не речь и не музыка. Время относительно первого декодированного аудиосэмпла, без поправки на PTS.')
    p.add_argument('file',type=Path);p.add_argument('--fps',type=float,default=24.);p.add_argument('--frames',type=int,nargs='+',default=[12,36]);p.add_argument('--threshold',type=float,default=.04)
    args=p.parse_args();frames=args.frames
    if frames!=sorted(set(frames)) or min(frames)<0 or not 0<args.fps<1000 or not 0<args.threshold<1:p.error('Проверьте fps, номера кадров по возрастанию и порог 0…1.')
    try:hz,x=samples(args.file)
    except (OSError,wave.Error,ValueError,EOFError,subprocess.SubprocessError) as e:p.error('Не удалось прочитать пробу: '+str(e)[:160])
    try:hits=detect(x,hz,args.threshold)
    except ValueError as e:p.error(str(e))
    if len(hits)!=len(frames):p.error(f'Атак: {len(hits)}; ожидалось: {len(frames)}. Отдельные импульсы, тишина между ними и верный порог обязательны.')
    print('Кадр | время видео | атака, с | ошибка, мс | ошибка, кадры')
    for f,t in zip(frames,hits):
        d=t-f/args.fps
        print(f'{f:4d} | {f/args.fps:11.5f} | {t:8.5f} | {d*1000:+10.2f} | {d*args.fps:+.3f}')
    print('Для файла со звуком отдельно проверьте начальные PTS обеих дорожек. Тишина в очереди воспроизведения этим тестом не измеряется.')
if __name__=='__main__':main()
