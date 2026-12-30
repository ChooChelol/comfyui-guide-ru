"""Small offline validation for a complete extraction. No queued submissions or installation."""
from course import *
import shutil, tempfile, subprocess as sp, tomllib, io, zipfile, re, csv, json
from PIL import Image,ImageChops


def run():
    seen=[]
    with tempfile.TemporaryDirectory(prefix='np-offline-',dir=TMP) as temp:
        scratch=Path(temp)
        def cli(name,*args,code=0,contains=()):
            c=sp.run([sys.executable,'-B',ROOT/'tools'/name,*map(str,args)],cwd=ROOT,env={**os.environ,'PYTHONPATH':'','TMPDIR':str(scratch)},capture_output=True,timeout=32,text=True)
            assert c.returncode==code and all(str(k) in c.stdout+c.stderr for k in contains),(name,code,c.returncode,c.stderr[-224:],c.stdout[-156:]);seen.append([name,code]);return c.stdout
        for key,pair in read(CHECK/'first.json').items():
            for i,rec in enumerate(pair,1):
                if key=='00.03' and i==1:continue  # preview and output of the square are identical
                with Image.open(OUT/'plates'/f'{key}-{i}.webp') as im:
                    pic=im.convert('RGB');assert list(pic.size)==rec['size'] and digest(pic.tobytes())==rec['pixels'] and all(lo==hi==t for (lo,hi),t in zip(pic.getextrema(),rec['rgb']))
        for key in ['00.03','00.06','00.08']:
            img=OUT/'examples'/(key+'.png');z=json.loads(cli('inspect_png.py',img));d=read(OUT/'workflows/00'/(key+'.json'))
            with Image.open(img)as im:
                assert read(CHECK/'results.json')['workflows'][key]['outputs'][0]['pixels']==digest(im.convert('RGB').tobytes())
                assert json.loads(im.info['workflow'])==d and z['workflow'] and z['prompt'] and z['connections']==len(d['links']);assert z['size']==([832,832] if key=='00.06' else [640,384])
            assert digest(img)==next(x['output']for x in read(CHECK/'png-restore.json')if x['id']==key)
        for rec in read(SRC/'cfg.json'):
            path=ROOT/rec['png'];im=Image.open(path).convert('RGB');assert im.size==(832,832) and digest(im.tobytes())==rec['pixels'];a,b,c=im.split();hi=ImageChops.darker(ImageChops.darker(a,b),c).histogram();assert sum(hi[254:])==rec['near_white']
        a=OUT/'examples/cfg-01.png';b=OUT/'examples/cfg-01-negative.png';x=json.loads(cli('pixels.py',a,b));assert x['same_rgb'] and not x['different_pixels'];x=json.loads(cli('pixels.py',a,OUT/'examples/cfg-20.png'));assert x['different_pixels']>10000
        cli('pixels.py',a,OUT/'examples/00.03.png',code=1,contains=['Размеры различаются']);d=scratch/'diff.png';cli('difference.py',a,b,d);assert Image.open(d).getbbox() is None
        for k in ['normal','karras','exponential']:
            f=ROOT/'tools/levels'/(k+'.json');rows=list(csv.reader(io.StringIO(cli('sigmas.py',f))));assert len(rows)==25 and float(rows[-1][2])==0;assert len(read(f))==25
        for path,triangles in [(DATA/'NP-3d-bag.glb',19976),(DATA/'NP-3d-checker.glb',19976),(OUT/'examples/reduced.glb',7538),(OUT/'examples/checked-flap.glb',972)]:
            out=json.loads(cli('glb_info.py',path));assert out['triangles']==triangles
        w=json.loads(cli('weights_info.py',DATA/'NP-frame12.latent'));assert w['sha256']==digest(DATA/'NP-frame12.latent') and w['tensors']>0
        cli('brief_check.py','--test',contains=['11']);cli('brief_check.py','tools/sample-brief.json',contains=['Мира']);cli('brief_check.py','tools/brief-missing.txt',code=2,contains=['не запускайте рендер']);cli('local_draft.py',contains=['Запрос не выполнялся'])
        sync=cli('timing.py',DATA/'NP-sync.wav','--fps',24,'--frames',12,36,contains=['+0.007']);assert len(re.findall(r'(?m)^\s*(?:12|36)\s*\|.*\+0\.007$',sync))==2;cli('sweep.py','--dir',scratch/'not-written',contains=['271828','271829','271830']);assert not (scratch/'not-written').exists()
        for args in [('empty','abc'),('resize','trial','assets/NP-chart.png'),('series','mail','assets/NP-chart.png')]:
            text=cli('client/client.py',*args,contains=['План без сети']);assert 'POST ' not in text and 'GET ' not in text
        cli('client/test_client.py','-v',contains=['Ran 10 tests','test_finished_between_reads','test_pending','OK']);obj=tomllib.loads((ROOT/'tools/extension/nightpost_lab/pyproject.toml').read_text());assert obj['project']['version']=='1.0.0';assert digest(ROOT/'tools/extension/nightpost_lab/__init__.py')==read(CHECK/'extension.json')['code']
        package=scratch/'give';package.mkdir();file=package/'image.png';shutil.copyfile(DATA/'NP-panel.png',file);cli('handoff.py','create',package,contains=['Записано']);cli('handoff.py','check',package,contains=['Совпало']);(package/'other.txt').write_text('только для проверки');cli('handoff.py','check',package,code=2,contains=['изменилось']);
        for sub,photo in [('learn','NP-panel.png'),('verify','NP-chart.png')]:
            p=scratch/sub;p.mkdir();shutil.copyfile(DATA/photo,p/'single.png');(p/'single.txt').write_text('тестовая таблица',encoding='utf8')
        cli('dataset_check.py',scratch/'learn',scratch/'verify');shutil.copyfile(DATA/'NP-panel.png',scratch/'verify/single.png');cli('dataset_check.py',scratch/'learn',scratch/'verify',code=1,contains=['совпадение пикселей'])
        for p in (ROOT/'tools').rglob('*.py'):compile(p.read_text(),p.name,'exec')
        for p in (SRC).rglob('*.py'):compile(p.read_text(),p.name,'exec')
        print(encode({'commands':len(seen),'expected_refusals':sum(k!=0 for _,k in seen),'programs':len(set(k for k,_ in seen)),'result':'ok'}))
if __name__=='__main__':
    TMP.mkdir(exist_ok=True,parents=True);run()