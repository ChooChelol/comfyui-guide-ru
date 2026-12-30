"""Проверки поправок 1.0 в распакованной книге. Только свои образцы, без сервера и GPU."""
from course import *
import csv, io, subprocess as sp, tempfile, zipfile, shutil, base64, json
from PIL import Image,ImageChops,ImageStat
from unittest.mock import patch
from check_course import read_book
sys.path.insert(0,str(ROOT/'tools'))
import local_vision,local_draft,brief_check


def run():
    assert __debug__
    book=read_book();texts=book['rows'];w=book['wires'];inv=book['graphs']
    def literal(k,num,widget):
        n,=[n for n in w[k] if n['key']==str(num)]
        return dict(n['set'])[widget]
    def linked(k,num,port):
        n,=[n for n in w[k] if n['key']==str(num)]
        target,=[(u,i)for name,u,i in n['in']if name==port];return target
    def cls(k,name):return [n['key'] for n in w[k] if n['kind']==name]
    def command(*args,cwd=ROOT,code=0):
        r=sp.run([sys.executable,'-B',*args],cwd=cwd,timeout=18,capture_output=True,text=True)
        assert r.returncode==code,(args,r.stderr[-250:]);return r.stdout+r.stderr
    route={r['id']:r for r in book['routes']};seq=route['tuning']['items']
    assert seq.index('02.09')<seq.index('02.11')<seq.index('02.10')<seq.index('02.13')
    assert 'local_vision.py' in route['llamacpp']['note'] and '03.09' in texts['03.12']['pre']
    for key in ('01.10','01.12'):assert texts[key]['zero'] and not inv[key]['weights']
    assert inv['15.05']['inputs']==['NP-chart.png'] and '15.05' in texts['01.11']['support']
    assert literal('02.14-a',6,'filename_prefix')=='NightPost/02-14-a/step12'
    assert 'output/NightPost/02-14-a/' in texts['02.14']['task']
    assert 'output/latents' not in encode(texts['02.14'])
    assert len(cls('02.09','SaveImage'))==2 and all(linked('02.09',n,'seed')==('5',0)for n in cls('02.09','KSampler'))
    assert '02.11' in texts['02.10']['support'] and '03.09' in texts['03.12']['support']
    assert literal('04.02',2,'text')==texts['04.02']['examples'][0][1] and literal('04.02',3,'text')==''
    for i,branch in enumerate(('text','edit')):assert literal('04.09-'+branch,4,'text')==texts['04.09']['examples'][i][1]
    assert literal('04.09-edit',6,'image')=='NP-product.png'
    measures=read(CHECK/'measurements.json')['comparison'];results=read(CHECK/'results.json')['workflows']
    for key,pair,precision in [('05.02',('both','model'),2),('08.06',('full','tiled'),3)]:
        files=[f'book/examples/{key}-{tag}.png'for tag in pair];assert set(files+['tools/pixels.py'])<=set(texts[key]['files'])
        info=json.loads(command('tools/pixels.py',*files));rgb=[]
        for f in files:
            with Image.open(ROOT/f)as im:
                assert im.format=='PNG' and not im.info;rgb.append(im.convert('RGB'))
            graphs=texts[key]['graphs'];assert any(digest(rgb[-1].tobytes())==o['pixels']for g in graphs for o in results[g]['outputs'])
        expected,=[r for r in measures if r['a'][0].startswith(key)]
        assert expected['mae']==info['mean_abs_rgb'] and expected['changed']==info['different_pixels'] and expected['n']==info['pixels_checked']
        assert f"{info['mean_abs_rgb']:.{precision}f}".replace('.',',') in book['notes'][key]
        print(key,info['mean_abs_rgb'],info['different_pixels'],'из',info['pixels_checked'])
    assert all('tools/pixels.py' in texts[k]['files']for k in ['06.14','06.18'])
    diff=ImageChops.difference(*rgb).point(lambda v:min(255,8*v))
    with Image.open(OUT/'plates/08.06-error.webp') as plate:
        assert diff.tobytes()==plate.convert('RGB').tobytes()
    for key,noise,diff in [('06.17-a',True,False),('06.17',True,True),('06.17-c',False,False)]:
        assert bool(cls(key,'SetLatentNoiseMask'))==noise and bool(cls(key,'DifferentialDiffusion'))==diff
        sampler,=cls(key,'KSampler')
        assert linked(key,sampler,'latent_image')[0] in cls(key,'SetLatentNoiseMask' if noise else 'VAEEncode')
        assert linked(key,sampler,'model')[0] in cls(key,'DifferentialDiffusion' if diff else 'CheckpointLoaderSimple')
        assert results[key]['ran'] and len(results[key]['outputs'])==2
    for field in ('low_threshold','high_threshold'):assert literal('07.02',2,field)==literal('07.03',7,field)
    for n,key in enumerate(('positive','negative')):assert linked('07.03',9,key)==('8',n)
    assert linked('07.03',8,'image')==('7',0) and all('07.03'in texts[k]['support'] for k in ['07.02','07.04','07.05','09.08'])
    assert 'assets/NP-product.png' in texts['07.09']['files']
    assert 'порог' not in next(s for s in (SRC/'nodes.psv').read_text().splitlines()if s.startswith('SAM3_TrackToMask|'))
    with (ROOT/'WORKFLOWS.csv').open(encoding='utf-8-sig')as f:csvrows={r['Артефакт']:r for r in csv.DictReader(f,delimiter=';')}
    for k in ('10.11','11.07'):assert 'Проверен только монтаж' in csvrows[k]['Что учитывать']
    assert int(literal('11.08',14,'length'))/float(literal('11.08',15,'fps'))==2
    assert literal('11.08',8,'audio')=='NP-sync.wav'
    assert len(texts['10.01']['examples'])>=2 and len(texts['11.01']['examples'])>=2
    pat=literal('13.07',2,'regex_pattern');assert pat==texts['13.07']['examples'][0][1]
    for sep in ('\n','\r\n'):
        for action in ('lowers parcel','  ','\t'):
            sample=sep.join(('hero: Mira','action: '+action,'light: warm'))
            assert re.search(pat,sample,re.M).group(1).strip()==action.strip()
    double='{"hero":"Mira","action":"A","action":"B","light":"lamp","keep":"red"}'
    try:brief_check.parse(double)
    except ValueError as ex:assert 'повтор поля' in str(ex)
    else:raise AssertionError('Принят дубликат action')
    assert json.loads(double)['action']=='B'
    observed=read(CHECK/'controls.json');assert len(observed['13.07'])==6 and observed['13.07']['crlf']['value']=='lowers parcel'
    assert len(observed['16.07'])==len(book['plates']['16.07']['items'])==4
    assert not set(inv['16.08-render']['classes']).intersection({'TextGenerateV2','LLMSessionChatNode','NightPostLocalDraft','LoadImage'})
    assert read(CHECK/'client.json')['live']['source_sha256']==digest(ROOT/'tools/client/client.py')
    assert read(CHECK/'sweep.json')['recovery']['client_sha256']==digest(ROOT/'tools/sweep.py')
    assert read(CHECK/'llama.json')['client_sha256']==digest(ROOT/'tools/local_draft.py')
    vision=read(CHECK/'vision.json');assert vision['client_sha256']==digest(ROOT/'tools/local_vision.py') and vision['http_sha256']==digest(ROOT/'tools/local_draft.py')
    assert vision['encoded_images']==4 and vision['cases']['control']['image'] is None
    assert vision['question']==local_vision.QUESTION==texts['13.06']['examples'][0][1]
    for name in ('control',*local_vision.SAMPLES):
        content=local_vision.build(name,'nightpost')['messages'][0]['content'];assert content[-1]=={'type':'text','text':vision['question']}
        if name=='control':assert len(content)==1
        else:
            url=content[0]['image_url']['url'];assert len(content)==2 and url.startswith('data:image/png;base64,')
            data=base64.b64decode(url.split(',',1)[1],validate=True)
            assert data==(DATA/('NP-'+name+'.png')).read_bytes() and digest(data)==vision['cases'][name]['image']
        assert 'План без сети' in command('tools/local_vision.py',name)
    for name,args in [('local_draft.py',['--sen']),('local_vision.py',['label','--sen']),('sweep.py',['--sub','271828'])]:
        # Даже если кто-то снова разрешит сокращение флага, соединение не состоится.
        guard="import runpy,sys,socket;sys.path.insert(0,'tools');socket.socket.connect=lambda *_:sys.exit(90);sys.argv=sys.argv[1:];runpy.run_path(sys.argv[0],run_name='__main__')"
        log=command('-c',guard,'tools/'+name,*args,code=2)
        assert args[0 if args[0].startswith('--')else 1] in log and 'usage:' in log
    with tempfile.TemporaryDirectory(dir=TMP)as tmp:
        root=Path(tmp);(root/'NP-product.png').write_bytes(b'changed')
        with patch.object(local_vision,'ASSETS',root):
            try:local_vision.build('product','nightpost')
            except ValueError as e:assert 'изменён' in str(e)
            else:raise AssertionError('Разрешена отправка изменённого PNG')
        delivery=root/'delivery';delivery.mkdir();shutil.copyfile(ROOT/'book/workflows/00/00.03.json',delivery/'test.json')
        script=ROOT/'tools/handoff.py'
        sequence=texts['16.10']['examples'][0][1].splitlines()
        plan=[['tools/handoff.py','create','delivery'],['tools/handoff.py','check','delivery'],['-m','zipfile','-c','delivery.zip','delivery'],['-m','zipfile','-e','delivery.zip','unpacked'],['tools/handoff.py','check','unpacked/delivery']]
        assert sequence==['python '+' '.join(c) for c in plan]
        for c in plan:command(*([script,*c[1:]] if c[0]=='tools/handoff.py' else c),cwd=root)
        assert (delivery/'SHA256SUMS').read_bytes()==(root/'unpacked/delivery/SHA256SUMS').read_bytes()
    print('Проверены: обе пары PNG, графы, порядок, статусы, LF/CRLF, клиент зрения, передача папки. Без HTTP.')
if __name__=='__main__':
    TMP.mkdir(exist_ok=True,parents=True);run()
