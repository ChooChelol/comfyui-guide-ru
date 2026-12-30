"""Exercise the local book through visible navigation and real downloads."""
from course import *
from playwright.sync_api import sync_playwright,expect
import argparse,shutil,time,tempfile,os

def run():
    p=argparse.ArgumentParser();p.add_argument('--pilot',action='store_true');p.add_argument('--phase',default='final');p.add_argument('--full',action='store_true');p.add_argument('--snap',action='store_true');a=p.parse_args();file=(TMP/'pilot' if a.pilot else ROOT)/'START.html';url=file.as_uri();screens=TMP/a.phase;screens.mkdir(exist_ok=True,parents=True)
    expected=[k for k in TOP if not a.pilot or k[:2] in ('00','01','02','03')];errors=[];remote=[];load=[];checks=[];seen=[];shots=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=shutil.which('chromium'),headless=True)
        for w in ([1440,768,375,390,320,960,1024] if a.full else [1440,768,375,390]):
            for tone in (['light','dark'] if w in (1440,768,375) and a.full else ['light']):
                mobile=w<680
                c=browser.new_context(viewport={'width':w,'height':844 if mobile else 980},color_scheme=tone,offline=True,has_touch=mobile,is_mobile=mobile,accept_downloads=True,reduced_motion='reduce',**({'user_agent':'Mozilla/5.0 (Linux; Android 13; Mobile) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Mobile Safari/537.36'} if mobile else {}));page=c.new_page();page.set_default_timeout(5100);page.on('pageerror',lambda e:errors.append(str(e)[:185]));page.on('request',lambda r:remote.append(r.url[:70]) if r.url.startswith(('http:','https:')) else None)
                page.add_init_script('''window.labstats={lcp:0,cls:0};for(let k of ['largest-contentful-paint','layout-shift'])try{new PerformanceObserver(a=>{for(let v of a.getEntries()){if(k==='layout-shift'){if(!v.hadRecentInput)labstats.cls+=v.value}else{labstats.lcp=v.startTime;labstats.element=v.element?.tagName}}}).observe({type:k,buffered:true})}catch{}''')
                page.goto(url);page.get_by_role('heading',name='Ночная почта',exact=True).wait_for();page.evaluate('document.fonts.ready');page.wait_for_timeout(225)
                load.append([w,tone,page.evaluate('labstats'),page.get_by_role('link',name='Начать · 00.03').bounding_box()['y']]);
                def inspect(tag,snap=False):
                    page.evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
                    lay=page.evaluate('''() => [document.documentElement.scrollWidth-innerWidth,...[...document.querySelectorAll('main img')].filter(i=>i.complete&&i.naturalWidth===0).map(i=>i.alt)]''');
                    if lay!=[0]:errors.append((w,tone,tag,lay))
                    checks.append([w,tone,tag]);
                    if snap:
                        f=screens/f'{w}-{tone}-{tag}.png';page.screenshot(path=str(f));shots.append(f.name)
                def go(key):
                    page.evaluate('(k)=>location.hash=k',key);page.wait_for_function('k=>document.title.startsWith(k)',arg=key) if key in TOP else page.wait_for_timeout(55)
                inspect('home',True)
                page.get_by_role('link',name='Начать · 00.03').click();page.get_by_role('heading',name=TOP['00.03']['title'],exact=True).wait_for();inspect('start',True)
                go('02.03');page.get_by_role('heading',name=TOP['02.03']['title'],exact=True).wait_for();inspect('cfg',True)
                g=page.get_by_role('heading',name='CFG · свет, мокрый камень, дождь');g.evaluate('el=>el.scrollIntoView({block:"start"})');page.locator('main figure img').first.evaluate('im=>im.decode()');inspect('grid',True)
                if a.snap:c.close();continue
                page.get_by_text('Наложить два кадра и сравнить',exact=True).click();page.get_by_role('slider',name='Граница A / B').press('ArrowRight');assert page.get_by_role('slider',name='Граница A / B').input_value()=='51';inspect('overlay',a.full and w in [1440,375]);page.get_by_role('button',name='Увеличить: CFG 1',exact=True).click();page.get_by_role('dialog').wait_for();page.keyboard.press('Escape');expect(page.get_by_role('dialog')).not_to_be_visible()
                if w in [1440,375] and tone=='light':
                    with page.expect_download() as e:page.get_by_role('button',name='Скачать JSON · 02.03',exact=True).click()
                    assert e.value.suggested_filename=='02.03.json' and e.value.path().read_bytes()==(OUT/'workflows/02/02.03.json').read_bytes()
                    page.get_by_role('checkbox').first.check(force=True);page.get_by_label('Запись в журнале · 02.03').fill('Осенний свет <теплее> & 5');page.get_by_role('button',name='Отметить пройденным').click();page.reload();expect(page.get_by_label('Запись в журнале · 02.03')).to_have_value('Осенний свет <теплее> & 5');expect(page.get_by_role('checkbox').first).to_be_checked();page.get_by_role('link',name='Мои записи').click();page.get_by_text('Осенний свет <теплее> & 5',exact=True).wait_for();inspect('journal',True)
                    with page.expect_download() as e:page.get_by_role('button',name='Скачать журнал JSON').click()
                    backup=e.value.path().read_bytes();assert json.loads(backup)['state']['done']['02.03'];page.evaluate('localStorage.clear()');page.reload();page.get_by_text('Перенести журнал из другого файла').click();page.locator('input[type=file]').set_input_files({'name':'test.json','mimeType':'application/json','buffer':b'{}'});expect(page.get_by_role('alert')).to_contain_text('Нужен JSON');page.locator('input[type=file]').set_input_files({'name':'test.json','mimeType':'application/json','buffer':backup});page.get_by_text('Осенний свет <теплее> & 5',exact=True).wait_for()
                    go('02.05');page.get_by_role('slider').press('End');expect(page.locator('main output')).to_contain_text('24 из 24');go('02.09');page.get_by_role('button',name='Показать ключ').wait_for();assert not page.get_by_role('button',name='Показать ключ').is_enabled()
                    for i in [0,1,2]:page.get_by_role('radio',name='Ничья').nth(i).check()
                    page.get_by_role('button',name='Показать ключ').click();page.get_by_text('Ничьих: 3.',exact=False).wait_for();page.reload();page.get_by_text('Ничьих: 3.',exact=False).wait_for();page.get_by_role('button',name='Перемешать заново').click();assert not page.get_by_role('button',name='Показать ключ').is_enabled();inspect('blind',True)
                    page.get_by_role('link',name='Маршруты',exact=True).first.click();page.get_by_role('link',name='Первая картинка из текста',exact=False).first.click();page.get_by_role('link',name='00.06 Первая открытка',exact=False).last.click();page.get_by_role('heading',name=TOP['00.06']['title'],exact=True).wait_for();original=page.url;box=page.get_by_role('searchbox');box.fill('KSampler');page.get_by_role('link',name='01.06 KSampler',exact=False).last.click();box.fill('LoRA');page.go_back();page.wait_for_url('**#01.06');page.go_back();page.wait_for_url('**#find?q=KSampler');expect(box).to_have_value('KSampler');page.get_by_role('button',name='Очистить поиск').click();assert page.url==original,(page.url,original)
                    box.fill('тЕмНОй');page.wait_for_function('document.title.startsWith("Поиск")');inspect('find',True);box.fill('zzzzzznotopic');expect(page.get_by_text('Ничего не найдено.',exact=False)).to_be_visible();box.press('Escape');page.get_by_role('link',name='Уроки',exact=True).first.click();page.get_by_label('Показать',exact=True).select_option('run');expect(page.get_by_role('link',name='00.03 Первый PNG',exact=False).last).to_be_visible();page.get_by_role('link',name='Справочник',exact=True).first.click();page.get_by_text('Слова и обозначения',exact=True).wait_for();inspect('reference',True)
                if a.full and tone=='light' and w in [1440,375]:
                    for key in expected:
                        go(key);expect(page.get_by_role('heading',name=TOP[key]['title'],exact=True)).to_be_visible();expect(page.get_by_role('heading',name='Самопроверка',exact=True)).to_be_visible();inspect(key);seen.append([w,key])
                    for r in C['routes']:
                        if not set(r['items'])<=set(expected):continue
                        go('r/'+r['id']);page.get_by_role('heading',level=1,name=r['title'],exact=True).wait_for();assert page.locator('main a[href^="#track/"]').count()==len(r['items'])+1;inspect('route-'+r['id'])
                c.close()
        browser.close()
    r=dict(html=digest(file),pages=len(checks),screens=len(shots),direct=len(seen),errors=errors,network=remote,load=load);store(screens/'results.json',r);print(encode(r)[:1360]);assert not errors and not remote
if __name__=='__main__':run()
