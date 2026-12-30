"""Offline inventory: file size, SHA-256, safetensors key families and shapes. No tensor loading."""
from pathlib import Path
import hashlib,struct,json,collections,argparse,re

def describe(p):
    p=Path(p);n=p.stat().st_size
    if p.suffix.lower() not in ('.safetensors','.latent'):raise ValueError('Ожидается .safetensors или .latent; pickle не поддерживается')
    with p.open('rb') as f:
        raw=f.read(8)
        if len(raw)!=8:raise ValueError('Короткий заголовок')
        length=struct.unpack('<Q',raw)[0]
        if not (2<=length<=min(64*1024*1024,n-8)):raise ValueError('Размер заголовка некорректен или превышает ограничение 64 МиБ')
        header=json.loads(f.read(length));header.pop('__metadata__',None)
        if not header:raise ValueError('Нет тензоров')
        for k,t in header.items():
            lo,hi=t['data_offsets']
            if not (0<=lo<=hi<=n-length-8):raise ValueError('Некорректное смещение')
        f.seek(0);h=hashlib.sha256()
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    hints={'text':r'lora_te|text_encoder|clip_[lg]|conditioner.embedders','diffusion':r'lora_unet|diffusion_model|transformer_blocks','vae':r'first_stage_model|^decoder\.|^encoder\.'}
    return {'filename':p.name,'size':n,'sha256':h.hexdigest(),'tensors':len(header),'storage':dict(collections.Counter(v['dtype'] for v in header.values())),'key_hints':{label:sum(bool(re.search(pat,k)) for k in header) for label,pat in hints.items()},'notice':'Имена — подсказки, не доказательство совместимости или безопасности.'}
if __name__=='__main__':
    p=argparse.ArgumentParser(description='Сводка метаданных. Не исполняет и не загружает модель.');p.add_argument('file',type=Path);print(json.dumps(describe(p.parse_args().file),ensure_ascii=False,indent=2))
