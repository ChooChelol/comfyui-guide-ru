"""User-level acceptance tests: offline media, keys, accessibility tree and real downloaded ZIPs."""
from course import *
from check_course import read_book
from playwright.sync_api import sync_playwright,expect
import argparse,io,zipfile,shutil,collections,sys,time,json,re,faulthandler


def audit(file,phase,full=True):
    file=file.resolve();model=read_book(file);root=file.parent
    out=TMP/phase;out.mkdir(parents=True,exist_ok=True)
    faulthandler.dump_traceback_later(40,repeat=False,exit=True)
    results=dict(html=digest(file),version=model['version'],captures=[],downloads=[],media=[],keys=[],filters=[],console=[],error=[],requests=[],metrics=[],tree=[],issues=[],storage=[])
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=shutil.which('chromium'),headless=True,args=['--disable-background-networking'])
        results['browser']=browser.version
        for width,tone in ([(1440,'light'),(375,'light'),(768,'light'),(390,'light'),(1440,'dark'),(375,'dark'),(768,'dark'),(320,'dark')]if full else [(1440,'light'),(375,'dark')]):
            phone=width<680;big=width==1440 and tone=='light';height=844 if phone else 990
            context=browser.new_context(viewport={'width':width,'height':height},locale='ru-RU',offline=True,has_touch=phone,is_mobile=phone,reduced_motion='reduce',color_scheme=tone,accept_downloads=True,service_workers='block',**({'user_agent':'Mozilla/5.0 (Linux; Android 14; Mobile) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/159.0.0.0 Mobile Safari/537.36'} if phone else {}))
            p=context.new_page();p.set_default_timeout(12000)
            p.on('console',lambda msg:results['console'].append(msg.text[:118]) if msg.type=='error' else None);p.on('pageerror',lambda e:results['error'].append(str(e)[:132]));p.on('request',lambda r:results['requests'].append(r.url[:108]) if r.url.startswith(('http://','https://')) else None)
            p.goto(file.as_uri(),timeout=30000);p.get_by_role('heading',name='Ночная почта',exact=True).wait_for();p.wait_for_function("document.documentElement.dataset.textLayout!==undefined");p.evaluate('document.fonts.ready')
            def go(id):
                print('route',id,flush=True);faulthandler.dump_traceback_later(35,repeat=False,exit=True)
                p.evaluate('(id)=>location.hash=id',id)
                if id in model['rows']:p.wait_for_function('k=>document.title.startsWith(k)',arg=id)
                else:p.wait_for_function('k=>ctx.page===k',arg=id)
            def snap(slug,target=None):
                print('snap',slug,flush=True)
                if target is not None:target.evaluate('e=>e.scrollIntoView({block:"start"})')
                p.evaluate('''async()=>{await Promise.all([...document.querySelectorAll('main img')].filter(a=>!a.closest('details:not([open])')&&a.checkVisibility()&&a.getBoundingClientRect().height>0&&a.getBoundingClientRect().width>0&&a.getBoundingClientRect().top<innerHeight&&a.getBoundingClientRect().bottom>0).map(e=>Promise.race([e.decode(),new Promise((_,no)=>setTimeout(()=>no(Error('image decode timeout: '+e.alt)),4500))])));await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))}''')
                dimensions=p.evaluate('''()=>[innerWidth,innerHeight,document.documentElement.scrollWidth,matchMedia('(pointer:coarse)').matches,document.documentElement.dataset.textLayout]''');assert dimensions[0]==width and dimensions[3]==phone,dimensions
                if dimensions[2]>width:results['issues'].append(['overflow',width,slug,dimensions[2]])
                path=f'{width}-{tone}-{slug}.png';p.screenshot(path=str(out/path));results['captures'].append([path,p.url.partition('#')[2]or'home',*dimensions]);return path
            def get_zip(button,key):
                with p.expect_download(timeout=32000) as ev:button.click()
                z=ev.value;name=z.suggested_filename;target=z.path();assert name.endswith('.zip')
                with zipfile.ZipFile(target) as src:
                    assert src.testzip() is None
                    names=src.namelist();assert len(names)==len(set(names));assert 'README.txt' in names
                    expected=set(model['files']) if key=='all' else {g for g in model['rows'][key]['files']}
                    if key!='all':
                        item=model['rows'][key];expected.update(model['graphs'][x]['path']for x in item.get('graphs',[]));expected.update('assets/'+i for x in item.get('graphs',[]) for i in model['graphs'][x]['inputs']);expected.update([item['card']]if item.get('card')else [])
                    for entry in names:
                        if entry.startswith('lessons/'):
                            row=model['rows'][Path(entry).stem];s=src.read(entry).decode('utf-8');assert row['task'] in s and row['check'] in s and row['quiz'][1]in s;continue
                        if entry in ('README.txt','NODES.txt'):continue
                        assert Path(entry).is_absolute()==False and '..' not in Path(entry).parts and entry in model['files'] and (root/entry).read_bytes()==src.read(entry),(name,entry)
                    assert expected<=set(names),(name,expected-set(names))
                    if key=='all':assert len([n for n in names if n.startswith('lessons/')])==235
                    if key=='02.03':assert len([n for n in names if n.startswith('book/examples/cfg-')])==7
                    if key=='15.16':assert 'tools/extension/nightpost_lab/label.txt' in names and 'tools/api/15.18.json' in names and 'assets/NP-alpha.png' in names
                    results['downloads'].append([width,key,name,len(names),target.stat().st_size,digest(target)])
            def tree(id):
                audit=p.locator('main').aria_snapshot();assert 'heading' in audit and 'button' in audit
                tmp=out/f'{width}-{tone}-{id}-tree.txt';tmp.write_text(audit,encoding='utf-8');results['tree'].append([id,width,len(audit)])
                issues=p.evaluate('''()=>{const bad=[];const a=[...document.querySelectorAll('button,a,input,select,textarea,summary')].filter(n=>n.getClientRects().length&&!n.parentElement.closest('details:not([open]) > :not(summary)'));for (let n of a){let name=n.getAttribute('aria-label')||n.innerText||n.textContent||n.getAttribute('aria-labelledby')||n.labels?.length;if(!name)bad.push(['name',n.tagName,n.id]);let v=n.getBoundingClientRect();if(n.matches('button,summary,select,textarea')&&(v.width<23||v.height<23))bad.push(['target',n.id,v.width,v.height]);if(n.matches('input[type=search],select,textarea')&&parseFloat(getComputedStyle(n).fontSize)<16&&innerWidth<600)bad.push(['input-small',n.id])}let next=1;for (let el of document.querySelectorAll('main h1,main h2,main h3,main h4')){const v=+el.tagName[1];if(v>next+1)bad.push(['heading',el.textContent.slice(0,40)]);next=v}return bad.slice(0,12)}''');
                if issues:results['issues'].append(['audit',width,id,issues])
            try:
                print('profile',width,tone,flush=True);start=p.get_by_role('link',name='Начать · 00.03');y=start.bounding_box()['y'];results['metrics'].append([width,tone,y]);assert not phone or y<=300,(width,y)
                if big or width==375 and tone=='light':
                    p.keyboard.press('Tab');expect(p.get_by_role('link',name='К содержанию')).to_be_focused();p.keyboard.press('Enter');expect(p.locator('main')).to_be_focused();p.keyboard.press('/');expect(p.get_by_role('searchbox')).to_be_focused();p.keyboard.type('02.03');expect(p.get_by_role('heading',name='«02.03»')).to_be_visible();p.keyboard.press('Escape');expect(p.get_by_role('heading',name='Ночная почта')).to_be_visible();results['keys'].append([width,'skip/search/escape']);go('home')
                if big:get_zip(p.get_by_role('button',name='Скачать все материалы'), 'all')
                go('02.03');frame=p.locator('.cfgdesk');frame.scroll_into_view_if_needed();tree('02.03')
                for n,t in enumerate(model['cfg']):
                    b=p.get_by_role('button',name='Показать CFG '+str(t['cfg']),exact=True);b.click();expect(b).to_have_attribute('aria-pressed','true');expect(frame.locator('.measure')).to_contain_text('Почти белых пикселей: '+str(t['near_white']));expect(frame.locator('strong')).to_have_text('CFG '+str(t['cfg']))
                snap('cfg20',frame)
                if big:
                    with p.expect_download() as e:frame.get_by_role('button',name='Исходный PNG · CFG 20').click()
                    assert digest(e.value.path())==digest(root/'book/examples/cfg-20.png')
                    get_zip(p.get_by_role('button',name='Все файлы урока'), '02.03')
                p.get_by_text('Где это на холсте',exact=False).first.click();guides=p.get_by_role('button',name='Увеличить снимок редактора');assert guides.count()==2;guides.last.scroll_into_view_if_needed();guides.last.locator('img').evaluate('e=>e.decode()');tree('02.03-guides');assert all(g.bounding_box()['width']>=44 for g in guides.all());guides.last.focus();p.keyboard.press('Enter');expect(p.get_by_role('dialog')).to_be_visible();expect(p.get_by_role('button',name='Закрыть',exact=True)).to_be_focused();p.locator('dialog img').evaluate('el=>el.decode()');snap('modal');assert p.get_by_role('button',name='Закрыть',exact=True).evaluate('''b=>{let r=document.createRange();r.selectNodeContents(b);return r.getClientRects().length===1&&b.getBoundingClientRect().height>=44&&b.getBoundingClientRect().right<=innerWidth}'''),('close label wrapped',width)
                zoom=p.get_by_role('button',name='Исходный размер',exact=True);zoom.click();view=p.locator('#zoom-window');expect(view).to_be_focused();expect(zoom).to_have_attribute('aria-pressed','true');assert p.locator('#image').evaluate('e=>e.naturalWidth===e.clientWidth')
                assert view.evaluate('e=>e.scrollHeight>e.clientHeight||e.scrollWidth>e.clientWidth');snap('magnified');view.press('Enter');expect(zoom).to_have_attribute('aria-pressed','false');assert p.locator('dialog').evaluate('e=>e.scrollWidth===e.clientWidth');p.keyboard.press('Escape');expect(guides.last).to_be_focused();results['keys'].append([width,'keyboard dialog and restore focus'])
                go('00.01');expect(p.get_by_role('button',name='Скачать карточку · 00.01')).to_be_visible();snap('card');tree('00.01')
                if big:get_zip(p.get_by_role('button',name='Все файлы урока'),'00.01')
                go('05.10');expect(p.get_by_text('Внимание: Run запустит обучение и запись LoRA.',exact=False).first).to_be_visible();snap('training',p.locator('.source'))
                go('12.03');expect(p.get_by_text('шаблон · нужны файлы модели',exact=True)).to_be_visible();snap('template',p.locator('.source'))
                go('12.01');expect(p.get_by_text('input/3d',exact=True).first).to_be_visible();snap('load3d',p.locator('.source'));tree('12.01')
                if big:get_zip(p.get_by_role('button',name='Все файлы урока'),'12.01')
                go('15.16');expect(p.get_by_text('Работает только с учебным расширением',exact=False).first).to_be_visible();tree('15.16');snap('extension',p.locator('.source'))
                if big or width==375 and tone=='light':get_zip(p.get_by_role('button',name='Все файлы урока'),'15.16')
                for k,group in model['media'].items():
                    if not big and k not in ('11.02','12.09'):continue
                    go(k);items=p.locator('main video,main audio');assert items.count()==len(group['clips'])
                    if k in ('11.02','12.09'):snap(k,p.locator('.clipset'));tree(k)
                    for j,clip in enumerate(group['clips']):
                        a=items.nth(j);d=a.evaluate('''async v=>{if(!v.paused||v.autoplay)throw Error('autoplay');v.muted=true;v.load();await v.play();await new Promise(r=>setTimeout(r,90));v.pause();return [v.duration,v.currentTime,v.videoWidth||0,v.error?.code||0,!!v.getAttribute('aria-label')]}''');assert d[0]>0 and d[1]>0 and (clip['kind']=='audio' or d[2]>0) and d[3]==0 and d[4],(k,clip['name'],d);results['media'].append([width,tone,k,clip['name'],*d[:3]])
                go('16.06');snap('poster',p.locator('.gallery'));tree('16.06')
                go('lessons');select=p.get_by_label('Показать',exact=True)
                for f in ('bare','simple','run','listed','card','required','offline','A','P','D','unread','all'):
                    select.select_option(f);got=p.locator('#matches .lessonlist a').evaluate_all('els=>els.map(e=>e.hash.slice(1))')
                    def keep(pair):
                        k,row=pair;gs=row.get('graphs',[]);a=model['audit'];return {'all':True,'bare':row['zero'],'simple':row['simple'],'run':any(a[g]['ran']for g in gs),'listed':bool(gs),'card':bool(row.get('card')),'required':any(a[g]['missing']for g in gs),'offline':row['zero'] and any(a[g]['ran'] and not model['graphs'][g]['weights'] for g in gs),'A':row['kind']=='A','P':row['kind']=='P','D':row['kind']=='D','unread':True}[f]
                    want=[k for k,r in model['rows'].items()if keep((k,r))];assert got==want,(width,f,len(got),len(want));results['filters'].append([width,tone,f,len(got)])
                go('journal');tree('journal');snap('empty');go('15.15');memo=p.get_by_label('Запись в журнале · 15.15');memo.fill('Мой тест: <script>текст</script> & 2 × 3');memo.press('Tab');p.get_by_role('button',name='Отметить пройденным').click();go('journal');p.get_by_text('Перенести журнал из другого файла').click();state={'format':'nightpost/v1','state':{'done':{'00.03':True},'steps':{'00.03':[0,2,2,99]},'note':{'00.03':'А & Б','15.15':'Конфликт'}}};p.locator('#restore').set_input_files({'name':'other.json','mimeType':'application/json','buffer':encode(state).encode()});p.get_by_text('А & Б',exact=True).wait_for();assert not p.locator('main script').count();expect(p.get_by_text('Мой тест:',exact=False)).to_be_visible();results['storage'].append([width,'import merged; existing note kept'])
                with p.expect_download() as ev:p.get_by_role('button',name='Тетрадь Markdown').click()
                s=ev.value.path().read_text('utf-8');assert '## 15.15' in s and 'А & Б' in s and 'Конфликт' not in s and s.count('- [x]')==2
                snap('journal-merged');go('02.03');db=p.evaluate('''()=>{let t=getComputedStyle(document.documentElement);return Object.fromEntries(['ink','muted','surface','selected','primary','inv','darksel','ring','warn','canvas'].map(k=>[k,t.getPropertyValue('--'+k).trim()]))}''')
                def lum(n):
                    if len(n)==4 and n.startswith('#'):n='#'+''.join(c*2 for c in n[1:])
                    assert re.fullmatch(r'#[a-fA-F0-9]{6}',n),n
                    rgb=[int(n[i:i+2],16)/255 for i in (1,3,5)];v=[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in rgb];return sum(x*y for x,y in zip(v,(.2126,.7152,.0722)))
                for a,b in [('ink','surface'),('muted','surface'),('primary','surface'),('primary','inv'),('warn','surface'),('darksel','selected'),('muted','canvas'),('ring','surface')]:
                    hi,lo=sorted([lum(db[a]),lum(db[b])],reverse=True);ratio=(hi+.05)/(lo+.05);results.setdefault('contrast',{}).setdefault(tone,{})[a+'/'+b]=round(ratio,2)
                    if ratio<(3 if a=='ring' else 4.5):results['issues'].append(('contrast',tone,a,b,ratio))
            except Exception as e:
                print('FAIL',width,tone,p.url[:163],str(e)[:456],flush=True);p.screenshot(path=str(out/'last-failed.png'));raise
            finally:
                store(out/'lab-audit.json',results);context.close()
        browser.close()
    faulthandler.cancel_dump_traceback_later()
    print(encode({k:len(v) if type(v)==list else v for k,v in results.items()}));print('issues',str(results['issues'][:6])[:528],str(results['console'][:3])[:362]);assert not any(results[t]for t in ['issues','error','console','requests']);return results

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--file',type=Path,default=ROOT/'START.html');p.add_argument('--phase',default='lab-full');p.add_argument('--quick',action='store_true');a=p.parse_args();audit(a.file,a.phase,not a.quick)