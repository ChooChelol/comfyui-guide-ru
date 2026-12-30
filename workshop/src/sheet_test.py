"""02.03 · Across widths: real fields, zoom, local save, export, conflicts, no spill to class ZIP."""
from course import *
from check_course import read_book
from playwright.sync_api import sync_playwright,expect
import argparse, shutil, zipfile

def run(phase,quick=False):
    out=TMP/phase;out.mkdir(parents=True,exist_ok=True);target=ROOT/'START.html';book=read_book(target)
    results=dict(html=digest(target),captures=[],scenarios=[],network=[],errors=[]);profiles=[(1440,'light'),(375,'dark')]
    if not quick:profiles += [(375,'light'),(768,'light'),(320,'dark'),(1440,'dark'),(768,'dark')]
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=shutil.which('chromium'),headless=True)
        for width,tone in profiles:
            phone=width<600;name=f'{width}-{tone}'
            c=browser.new_context(viewport={'width':width,'height':844 if phone else 990},color_scheme=tone,offline=True,is_mobile=phone,has_touch=phone,reduced_motion='reduce',accept_downloads=True,**({'user_agent':'Mozilla/5.0 (Linux; Android 13; Mobile) AppleWebKit/537.36 Chrome/141.0.0.0 Mobile Safari/537.36'}if phone else{}))
            p=c.new_page();p.set_default_timeout(3900);p.on('pageerror',lambda e:results['errors'].append(str(e)[:150]));p.on('console',lambda m:results['errors'].append(m.text[:128])if m.type=='error'else None);p.on('request',lambda r:results['network'].append(r.url[:70])if r.url.startswith(('http:','https:'))else None)
            p.goto(target.as_uri()+'#02.03');p.wait_for_function("document.title.startsWith('02.03')");p.evaluate('document.fonts.ready')
            def go(s):p.evaluate('s=>location.hash=s',s);p.wait_for_function('t=>ctx.page===t',arg=s)
            def click():p.get_by_text('Заполнить протокол CFG',exact=False).first.click()
            def take(label):
                with p.expect_download() as e:p.get_by_role('button',name=re.compile('^'+label)).first.click()
                return e.value.path()
            def snap(slug,target):
                target.evaluate('e=>e.scrollIntoView({block:"start"})');p.evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
                m=p.evaluate('()=>[innerWidth,document.documentElement.scrollWidth,matchMedia("(pointer:coarse)").matches]');assert m[0]==m[1]==width and m[2]==phone,(width,m)
                path=f'{name}-{slug}.png';p.screenshot(path=str(out/path));results['captures'].append([path,p.url.partition('#')[2],*m])
            try:
                click();p.get_by_label('Что сравниваю',exact=False).first.fill('Примеры учебника · 271828');p.get_by_label('Запись в журнале · 02.03').fill('Отдельная запись')
                for i,t in enumerate(book['cfg']):
                    for j,heading in enumerate(['Цвет фонаря','Фактура дождя','Блики и пересветы']):
                        field=p.get_by_role('textbox',name=f"CFG {t['cfg']} · {heading}",exact=True)
                        text=['Жёлтый','Густая штриховка','Размыты'][j] if i==0 else f'Проба {i+1}, признак {j+1}'
                        field.fill(text)
                p.get_by_label('Мой диапазон').fill('УНИКАЛЬНАЯ-МЕТКА-708\n<script>только текст</script>');expect(p.get_by_text('6 из 6',exact=True).first).to_be_visible()
                snap('sheet',p.locator('#protocol'));p.get_by_role('button',name='Увеличить кадр CFG 7',exact=True).click();expect(p.get_by_role('dialog')).to_be_visible();p.keyboard.press('Escape')
                expect(p.get_by_role('button',name='Увеличить кадр CFG 7',exact=True)).to_be_focused()
                text=take('Протокол').read_text('utf-8');assert 'Проба 6, признак 3'in text and 'УНИКАЛЬНАЯ-МЕТКА-708'in text
                with zipfile.ZipFile(take('Все файлы урока')) as z:assert all('УНИКАЛЬНАЯ-МЕТКА-708'.encode()not in z.read(n) for n in z.namelist())
                go('journal');p.reload();p.get_by_text('Мой протокол CFG',exact=False).first.click();expect(p.locator('main pre').first).to_contain_text('Проба 6, признак 3');assert not p.locator('main script').count()
                paper=take('Тетрадь Markdown').read_text('utf-8');assert '\n    <script>только текст</script>'in paper
                report=json.loads(take('Скачать журнал JSON').read_text('utf8'));assert len(report['state']['sheet'])==20
                report['state']['sheet']['source']='Чужая пометка';go('02.03');click();p.get_by_label('CFG 3 · Блики и пересветы',exact=True).fill('');go('journal');p.get_by_text('Перенести журнал из другого файла').click();p.locator('#restore').set_input_files({'name':'other.json','mimeType':'application/json','buffer':encode(report).encode()});p.get_by_text('Мой протокол CFG · 6 из 6',exact=False).first.wait_for();go('02.03');click();expect(p.get_by_label('Что сравниваю',exact=False).first).to_have_value('Примеры учебника · 271828');expect(p.get_by_label('CFG 3 · Блики и пересветы',exact=True)).to_have_value('Проба 2, признак 3');expect(p.get_by_label('Запись в журнале · 02.03')).to_have_value('Отдельная запись');results['scenarios'].append([name,'20 fields, full PNG, TXT, JSON, Markdown, reload, ZIP, merge'])
                go('track/wan/10.08');assert p.get_by_role('button',name='Скачать JSON · 10.08-ltx',exact=True).count()==0
                with zipfile.ZipFile(take('Все файлы урока'))as z:assert 'book/workflows/10/10.05.json'in z.namelist() and 'book/workflows/10/10.08-ltx.json'not in z.namelist()
                go('track/movie/10.08');expect(p.get_by_role('button',name='Скачать JSON · 10.08-ltx',exact=True)).to_be_visible()
                with zipfile.ZipFile(take('Все файлы урока'))as z:assert 'book/workflows/10/10.05.json'not in z.namelist() and 'book/workflows/10/10.08-ltx.json'in z.namelist()
                results['scenarios'].append([name,'10.08, Wan vs LTX in route and download'])
            except BaseException:
                p.screenshot(path=str(out/'last-failed.png'));raise
            finally:c.close();store(out/'sheet.json',results)
        browser.close()
    print(encode({k:len(v) if type(v)==list else v for k,v in results.items()}));assert not results['network']and not results['errors']
if __name__=='__main__':
    q=argparse.ArgumentParser();q.add_argument('--phase',default='sheet');q.add_argument('--quick',action='store_true');a=q.parse_args();run(a.phase,a.quick)
