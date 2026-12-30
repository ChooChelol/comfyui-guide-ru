"""14.01 · Снимки общих счётчиков. Никаких запросов к серверу и сборов списка процессов."""
import argparse
import csv
import pathlib
import shutil
import subprocess
import time


def gpu():
    if not shutil.which('nvidia-smi'):return []
    cmd=['nvidia-smi','--query-gpu=index,name,memory.used,memory.total,utilization.gpu','--format=csv,noheader,nounits']
    try:
        raw=subprocess.run(cmd,capture_output=True,text=True,timeout=4,check=True).stdout
    except (OSError,subprocess.SubprocessError):return []
    return [row for row in csv.reader(raw.splitlines(),skipinitialspace=True) if len(row)==5]


def physical():
    try:
        d={k:v.strip().split()[0] for k,v in (s.split(':',1) for s in pathlib.Path('/proc/meminfo').read_text().splitlines())}
        return [int(d[k])//1024 for k in ('MemTotal','MemAvailable','SwapFree')]
    except (OSError,KeyError,ValueError,IndexError):return ['']*3


def main():
    p=argparse.ArgumentParser(description='Общая занятость GPU NVIDIA; RAM и swap из /proc на Linux. Не измеряет память отдельной ноды.')
    p.add_argument('--seconds',type=int,default=3);p.add_argument('--interval',type=float,default=.5);p.add_argument('--out',type=pathlib.Path,required=True)
    a=p.parse_args()
    if not (1<=a.seconds<=1800 and .2<=a.interval<=10):p.error('от 1 до 1800 секунд, интервал 0.2–10')
    try:out=a.out.open('x',encoding='utf-8',newline='')
    except OSError as e:p.error(str(e))
    with out:
        w=csv.writer(out);w.writerow(['elapsed_s','unix_s','gpu_id','gpu','gpu_used_MiB','gpu_total_MiB','busy_percent','ram_total_MiB','ram_available_MiB','swap_free_MiB','disk_free_MiB'])
        start=time.monotonic();n=0;peaks={}
        while True:
            record=gpu() or [['','','','','']];ram=physical();free=shutil.disk_usage(a.out.parent).free//1048576
            elapsed=time.monotonic()-start;stamp=round(time.time(),3)
            for i,name,used,total,ratio in record:
                w.writerow([round(elapsed,3),stamp,i,name,used,total,ratio,*ram,free]);n+=1
                if used.isdigit():peaks[i]=max(int(used),peaks.get(i,0))
            out.flush()
            if elapsed>=a.seconds:break
            time.sleep(min(a.interval,max(0.,a.seconds-elapsed)))
    print('Строк:',n,'· максимум в выборке, МиБ:',peaks or 'нет данных GPU')
    print('Пустое поле = счётчик недоступен. Между снимками мог быть более высокий пик.')
if __name__=='__main__':main()
