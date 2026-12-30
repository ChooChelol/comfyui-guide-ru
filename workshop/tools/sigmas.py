"""Demonstrate the actual sigma grid returned by a clean classroom graph.

No torch import: run only with a saved JSON series from our local runtime, or
compare the exported CSV sheets. No inference and no network calls.
"""
from pathlib import Path
import json,sys,csv

def inspect(values):
    v=[float(x) for x in values]
    if len(v)<2 or not all(a>=b>=0 for a,b in zip(v,v[1:])):raise ValueError('Ожидается убывающий ряд неотрицательных уровней')
    for i,(a,b) in enumerate(zip(v,v[1:])):yield i,a,b,a-b

def main():
    if len(sys.argv)!=2:raise SystemExit('python tools/sigmas.py levels.json   # JSON: [число, число, ...]')
    x=json.loads(Path(sys.argv[1]).read_text('utf-8'));writer=csv.writer(sys.stdout);writer.writerow(['index','sigma_from','sigma_to','drop']);writer.writerows(inspect(x))
if __name__=='__main__':main()
