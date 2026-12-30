"""Exercise ZIP controls for every lesson, all tracks and standalone materials, without a server."""
from course import *
from check_course import read_book
from playwright.sync_api import sync_playwright,expect
import argparse, shutil,zipfile,collections,io,tempfile,time

def run(phase,quick=False):
    out=TMP/phase;out.mkdir(parents=True,exist_ok=True);target=ROOT/'START.html';book=read_book(target)
    results=dict(html=digest(target),downloads=[],bytes=0,members=0,payloads=0,network=[],errors=[]);files=book['files'];checks={key:digest(ROOT/key)for key in files}
    lesson_ids=list(book['rows']);routes={r['id']:r for r in book['routes']};archive_snapshots=['start','tuning','av','wan','api','node','first']
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=shutil.which('chromium'),headless=True)
        context=browser.new_context(viewport={'width':1366,'height':920},color_scheme='light',offline=True,accept_downloads=True)
        p=context.new_page();p.set_default_timeout(7700);p.on('pageerror',lambda e:results['errors'].append(str(e)[:150]));p.on('console',lambda m:results['errors'].append(m.text[:128])if m.type=='error'else None);p.on('request',lambda r:results['network'].append(r.url[:70])if r.url.startswith(('http:','https:'))else None)
        p.goto(target.as_uri()+'#00.03');p.get_by_label('Запись в журнале · 00.03').fill('PERSONAL-NOT-AN-ATTACHMENT-1329')
        def go(k):
            p.evaluate('k=>location.hash=k',k);p.wait_for_function('k=>ctx.page===k',arg=k)
        next_delivery=0.0
        def fetch(k):
            nonlocal next_delivery
            # Chromium can drop the 11th file in a one-second burst. Keep downloads user-paced.
            remaining=next_delivery-time.monotonic()
            if remaining>0:p.wait_for_timeout(remaining*1000)
            next_delivery=time.monotonic()+.16
            if k=='all':page='home';button='Скачать все материалы';keys=lesson_ids
            elif k in routes:page='r/'+k;button='Материалы маршрута';keys=routes[k]['items']
            else:page=k;button='Все файлы урока';keys=[k]
            go(page)
            with p.expect_download(timeout=25200) as ev:p.get_by_role('button',name=re.compile('^'+button)).click()
            download=ev.value;local=download.path();assert local.is_file();size=local.stat().st_size
            with zipfile.ZipFile(local) as z:
                offered=z.namelist();allnames=set(offered);assert len(offered)==len(allnames) and 'README.txt' in offered and z.testzip() is None
                for path in offered:
                    assert all(c and c not in ['..','.']for c in path.split('/'))and not ':'in path and not '\\'in path
                    data=z.read(path);assert b'PERSONAL-NOT-AN-ATTACHMENT-1329' not in data,(k,path)
                    if path.endswith('.md'):
                        from posixpath import normpath,dirname,join
                        for uri in re.findall(r'\]\(([^)]*)\)',data.decode('utf-8')):
                            if uri.startswith(('https://','http://','#')):continue
                            assert normpath(join(dirname(path),uri.split('#')[0])) in allnames,(k,path,uri)
                    if path in checks:assert digest(data)==checks[path],(k,path);results['payloads']+=1
                    else:assert path in ('README.txt','NODES.txt') or path.startswith('lessons/')and path.endswith('.txt'),(k,path)
                assert {Path(f).stem for f in offered if f.startswith('lessons/')}==set(keys),k
                guide=z.read('README.txt').decode();required=set()
                if k=='all':required.update(files)
                if k in ('06.14','06.18'):required.add('tools/pixels.py')
                if k in ('13.06','llamacpp'):
                    required.update(['tools/local_vision.py','tools/local_draft.py','verification/vision.json'])
                    required.update('assets/NP-'+stem+'.png' for stem in ('mira','product','archive','label'))
                if k in routes:
                    assert routes[k]['title'] in guide
                    sequence=[guide.index(' · '+t+' · '+book['rows'][t]['title']) for t in keys];assert sequence==sorted(sequence),k
                    if k=='wan':assert all('10.06.json' not in name and '10.08-ltx.json' not in name for name in allnames)
                    if k=='movie':assert all('10.05.json' not in name for name in allnames)
                for t in keys:
                    row=book['rows'][t];required.update(row['files'])
                    for field in ('card','png'):
                        if row.get(field):required.add(row[field])
                    text=z.read('lessons/'+t+'.txt').decode();assert row['task'] in text and row['check'] in text and row['quiz'][1]in text
                    for code in re.findall(r'(?<![\w/])tools/[\w/.-]+\.py',text):required.add(code)
                    if t=='02.03':required.update(x for x in files if x.startswith('book/examples/cfg-'))
                    for f in book['plates'].get(t,{}).get('items',[]):required.add('book/'+f['path'])
                    for f in book['media'].get(t,{}).get('clips',[]):required.add(f['file']);required.update([f['poster']] if f.get('poster')else [])
                    for f in book['guides'].get(t,[]):required.add(f['file'])
                    for gid in row.get('graphs',[])+row.get('support',[]):
                        if k=='wan' and gid in ('10.08-ltx','10.06'):continue
                        if k=='movie' and gid=='10.05':continue
                        if k in routes and gid[:5] in row.get('one',[]) and gid[:5] not in keys:continue
                        graph=book['graphs'][gid];required.add(graph['path']);required.update('assets/'+f for f in graph['inputs'])
                assert required<=allnames,(k,sorted(required-allnames)[:9])
                if any(q.startswith('book/workflows/') for q in offered):assert 'NODES.txt'in allnames
                if k in ('15.15','15.16','15.17','15.18'):assert 'tools/extension/nightpost_lab/label.txt'in allnames
                if k in archive_snapshots:download.save_as(out/download.suggested_filename)
                results['downloads'].append([k,len(keys),len(offered),size,digest(local)]);results['members']+=len(offered);results['bytes']+=size
            download.delete()
        cases=(['06.14','06.18','15.16','10.07','00.09','02.03','wan','movie','first','api','start','all']if quick else [*lesson_ids,*routes,'all'])
        try:
            for i,k in enumerate(cases):
                if i%35==0:print('set',i+1,len(cases),k,flush=True)
                fetch(k)
        except BaseException:
            print('FAIL',k,flush=True);p.screenshot(path=str(out/'last-failed.png'));raise
        finally:store(out/'packages.json',results);context.close();browser.close()
    print(encode({k:len(v) if type(v)==list else v for k,v in results.items()}));assert not results['network'] and not results['errors']and len(results['downloads'])==len(cases)
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--phase',default='packages');parser.add_argument('--quick',action='store_true');a=parser.parse_args();run(a.phase,a.quick)