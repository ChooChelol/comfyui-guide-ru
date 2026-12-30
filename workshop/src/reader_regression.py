"""Проверки, требующие настоящего file://, загрузки, клавиатуры и перезапуска."""
from course import *
import shutil,argparse
from playwright.sync_api import sync_playwright,expect

def run(phase):
    out=TMP/phase;out.mkdir(parents=True,exist_ok=True);target=ROOT/'START.html';results={'html':digest(target),'scenarios':{},'errors':[],'network':[]}
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=shutil.which('chromium'),headless=True)
        for width in (1440,375):
            c=browser.new_context(viewport={'width':width,'height':880},has_touch=width<500,is_mobile=width<500,offline=True,accept_downloads=True)
            p=c.new_page();p.set_default_timeout(3900)
            p.on('pageerror',lambda err:results['errors'].append(str(err)[:160]));p.on('request',lambda r:results['network'].append(r.url[:70]) if r.url.startswith(('http:','https:')) else None)
            p.goto(target.as_uri()+'#track/first/00.03');p.wait_for_function("document.title.startsWith('00.03')")
            def go(s):
                p.evaluate('s=>location.hash=s',s);p.wait_for_function('t=>ctx.page===t',arg=s)
            def add(name,f):
                try:f();results['scenarios'][f'{width}-{name}']='ok'
                except Exception as x:results['scenarios'][f'{width}-{name}']='fail: '+str(x).split('\n')[0][:115];p.screenshot(path=str(out/f'{width}-{name}.png'))
            def route():
                go('home');p.reload();b=p.get_by_role('link',name='Продолжить · 00.03');assert b.get_attribute('href')=='#track/first/00.03','теряется маршрут';b.click();expect(p.get_by_role('main').get_by_role('link',name='Первая картинка из текста').first).to_be_visible()
            def note():
                go('00.03');p.get_by_label('Запись в журнале · 00.03').fill('строка 1\n<script>пример</script>\n\n## фрагмент');go('journal')
                with p.expect_download() as e:p.get_by_role('button',name='Тетрадь Markdown').click()
                t=e.value.path().read_text('utf-8');assert 'Мой вывод:\n\n    строка 1\n    <script>пример</script>\n    \n    ## фрагмент' in t,'вывод не отделён от разметки'
            def malformed():
                go('journal');p.get_by_text('Перенести журнал из другого файла').click();p.locator('#restore').set_input_files({'name':'test.json','mimeType':'application/json','buffer':b'{"format":"nightpost/v1","state":{"steps":true,"done":5,"note":"a"}}'})
                expect(p.get_by_role('alert').filter(has_text='JSON').first).to_be_visible(timeout=1400);assert p.locator('article').count()==1
            def corrupt():
                p.evaluate("localStorage.setItem('night-post.course.v1','{broken')");p.reload();go('00.03');p.get_by_label('Запись в журнале · 00.03').fill('только сессия');go('journal');assert p.evaluate("localStorage.getItem('night-post.course.v1')")=="{broken",'запись поверх повреждённой копии';expect(p.get_by_text('Экспортируйте журнал перед закрытием',exact=False).first).to_be_visible()
            for k,f in [('continue',route),('markdown',note),('invalid',malformed),('preserve',corrupt)]:add(k,f)
            c.close()
        # Новый профиль для каждой ширины, общая история двух вкладок. Только file://.
        for width in (320,375,1440):
            c=browser.new_context(viewport={'width':width,'height':800},offline=True,accept_downloads=True)
            c.set_default_timeout(3900)
            def open_at(id):
                tab=c.new_page()
                tab.on('pageerror',lambda e:results['errors'].append(str(e)[:160]))
                tab.on('request',lambda r:results['network'].append(r.url[:70]) if r.url.startswith(('http:','https:')) else None)
                tab.goto(target.as_uri()+'#'+id);expect(tab.locator('#memo')).to_have_count(1)
                return tab
            def copy(tab):
                tab.evaluate("location.hash='journal'")
                with tab.expect_download() as e:tab.get_by_role('button',name='Скачать журнал JSON').click()
                return json.loads(e.value.path().read_bytes())['state']
            p=open_at('02.03')
            def jump():
                select=p.locator('#chapter');select.focus();select.press('ArrowDown');select.press('ArrowDown')
                assert p.url.endswith('#02.03'),'сменился урок до подтверждения'
                expect(select).to_be_focused();expect(select).to_have_value('02.05')
                select.press('Tab');button=p.get_by_role('button',name='Перейти',exact=True)
                expect(button).to_be_focused();button.press('Enter');expect(p.locator('main')).to_be_focused()
                assert p.url.endswith('#02.05');assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
            if width<960:add('confirm-jump',jump)
            def newlines():
                go('02.03');p.locator('#memo').fill('\n\nЗаметка <тест>');p.locator('#protocol > summary').click();p.locator('#cfg-range').fill('\nДиапазон & вывод')
                p.reload();memo=p.locator('#memo');field=p.locator('#cfg-range')
                assert memo.input_value()=='\n\nЗаметка <тест>','потерян перенос в заметке'
                assert field.input_value()=='\nДиапазон & вывод','потерян перенос в протоколе'
                memo.press('Control+End');memo.press('End');memo.press('!');a=copy(p)
                assert a['note']['02.03']=='\n\nЗаметка <тест>!' and a['sheet']['range']=='\nДиапазон & вывод'
            add('leading-lf',newlines)
            def reading():
                go('00.03');p.reload();p.locator('#memo').fill('До чтения')
                other=open_at('02.03');other.evaluate("location.hash='02.09'");expect(other.locator('#blind')).to_have_count(1)
                p.locator('#memo').fill('После чтения');p.reload();other.close()
                assert p.locator('#memo').input_value()=='После чтения','чтение в другой вкладке отключило запись'
                assert copy(p)['note']['00.03']=='После чтения'
            add('passive-tab',reading)
            def separate():
                go('00.04');p.reload();other=open_at('02.03')
                p.locator('#memo').fill('Моя схема');other.locator('#memo').fill('Моя серия');p.locator('#complete').click();other.close()
                p.reload();state=copy(p)
                assert state['note'].get('00.04')=='Моя схема' and state['note'].get('02.03')=='Моя серия' and state['done'].get('00.04'),'потеряны записи двух разных уроков'
            add('two-lessons',separate)
            def conflict():
                go('00.04');p.reload();other=open_at('00.04')
                p.locator('#memo').fill('Первая правка');other.locator('#memo').fill('Параллельная правка')
                assert 'закрытия' in other.locator('#saved').inner_text(),'нет предупреждения о конфликте'
                assert copy(other)['note']['00.04']=='Параллельная правка','вторую версию нельзя выгрузить'
                other.close();p.reload();assert p.locator('#memo').input_value()=='Первая правка','первая правка затёрта'
            add('same-lesson-conflict',conflict)
            c.close()
        browser.close()
    store(out/'journal.json',results);print(encode(results));assert not results['errors'] and not results['network'] and set(results['scenarios'].values())=={'ok'}
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--phase',default='journal');run(parser.parse_args().phase)
