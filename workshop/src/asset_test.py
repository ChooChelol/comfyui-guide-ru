"""Package-only integrity checks, including media decoding and PNG controls. No model or ComfyUI."""
from course import *
from PIL import Image,ImageChops
from collections import Counter
from check_course import read_book
import io,struct,subprocess as sp,sys

def audit():
    z=read_book();c=Counter();scope=read(CHECK/'scope.json')
    for key in z['files']:
        f=ROOT/key;b=f.read_bytes();typ=f.suffix
        if typ in ('.png','.webp'):
            with Image.open(f)as im:
                im.load();assert im.width and im.height and im.format==typ[1:].upper() and im.width<6144 and im.height<6144,key
                if f.name in ['00.03.png','00.06.png','00.08.png']:
                    assert json.loads(im.info['workflow'])==read(OUT/'workflows'/'00'/(f.stem+'.json'))
                    assert not set(im.info)-{'prompt','workflow'}
                    for n,t in json.loads(im.info['prompt']).items():
                        assert t['class_type']==next(x['kind']for x in z['wires'][f.stem]if x['key']==n)
                    c['restorable_png']+=1
                else:assert not any(n in im.info for n in ('workflow','prompt','exif','author','Comment','comment','xmp')),key
                c['pictures']+=1
        elif typ in ('.mp4','.wav','.flac'):
            q=sp.run(['ffmpeg','-nostdin','-v','error','-xerror','-i',f,'-map','0:v?','-map','0:a?','-f','null','-'],timeout=27,capture_output=True);assert q.returncode==0,(key,q.stderr[-220:]);c['decoded_media']+=1
        elif typ=='.glb':
            info=struct.unpack_from('<4sIIII',b,0);assert info[0]==b'glTF'and info[1]==2 and info[2]==len(b) and info[-1]==0x4e4f534a
            desc=json.loads(b[20:20+info[3]]);assert desc['meshes'] and all(not row.get('uri') or row['uri'].startswith('data:')for row in desc.get('buffers',[])+desc.get('images',[]))
            c['embedded_glb']+=1
        elif typ=='.latent':
            count,=struct.unpack_from('<Q',b,0);assert 0<count<8192
            fields=json.loads(b[8:8+count]);assert any(s.get('shape')==[1,4,104,104]for k,s in fields.items()if k!='__metadata__');c['metadata_only_latent']+=1
    for k,data in z['plates'].items():
        for item in data['items']:
            with Image.open(OUT/item['path'])as im:
                assert list(im.size)==[item['width'],item['height']],(k,item['path']);c['illustrations']+=1
    for t in z['cfg']:
        with Image.open(ROOT/t['png']) as picture:
            im=picture.convert('RGB');assert im.size==(832,832) and digest(im.tobytes())==t['pixels']
            r,g,b=im.split();hist=ImageChops.darker(ImageChops.darker(r,g),b).histogram();assert sum(hist[254:])==t['near_white'];c['cfg']+=1
    assert c['cfg']==6 and c['restorable_png']==3 and c['illustrations']==scope['illustrations'] and c['embedded_glb']==5
    reports=read(CHECK/'coding.json');assert reports['client']['client_sha256']==digest(ROOT/'tools/client/client.py');assert read(CHECK/'llama.json')['client_sha256']==digest(ROOT/'tools/local_draft.py');assert read(CHECK/'extension.json')['code']==digest(ROOT/'tools/extension/nightpost_lab/__init__.py')
    for rel in z['files']:
        if rel.startswith('tools/api/'):
            pr=read(ROOT/rel);key=Path(rel).stem;assert key in z['wires'];g=z['wires'][key];assert set(pr)=={n['key']for n in g}
            for n in g:
                f=pr[n['key']];assert f['class_type']==n['kind'];assert all(f['inputs'][p]==[src,slot] for p,src,slot in n['in']);assert all(f['inputs'][field]==v for field,v in n['set'] if not field.endswith('после Run'))
            c['api']+=1
    assert c['api']==scope['api_exports'];print(encode(c));return c
if __name__=='__main__':audit()
