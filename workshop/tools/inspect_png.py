"""Inspect an original local PNG without printing the prompt or loading any graph."""
import argparse,json
from PIL import Image
from pathlib import Path
SAFE={'width','height','batch_size','seed','noise_seed','steps','cfg','denoise','sampler_name','scheduler','start_at_step','end_at_step','return_with_leftover_noise','add_noise'}
def get(path,show_text=False):
    with Image.open(path) as im:
        if im.format!='PNG':raise ValueError('Нужен оригинальный PNG, не JPEG или видеокадр')
        info=im.info;wf=json.loads(info.get('workflow','{}'));pr=json.loads(info.get('prompt','{}'));rows=[]
        if not isinstance(pr,dict) or not isinstance(wf,dict):raise ValueError('Неожиданный формат полей')
        for key,node in pr.items():
            if not isinstance(node,dict):continue
            v=node.get('inputs',{});data={k:value for k,value in v.items() if k in SAFE or (show_text and k in ('text','text_l','text_g'))}
            if node.get('class_type')=='PrimitiveInt':data['value']=v.get('value')
            if data:rows.append([key,node.get('class_type'),data])
        return {'size':im.size,'workflow':bool(wf.get('nodes')),'connections':len(wf.get('links',[])),'prompt':bool(pr),'fields':rows}
if __name__=='__main__':
    p=argparse.ArgumentParser(description='Локальный разбор метаданных PNG. Ничего не отправляет в ComfyUI. Нужен Pillow.');p.add_argument('png',type=Path);p.add_argument('--text',action='store_true',help='Показать текст prompt локально. Не передавайте его без проверки.');a=p.parse_args();print(json.dumps(get(a.png,a.text),ensure_ascii=False,indent=2))
