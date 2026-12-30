"""Directory: check every class, every destination and return from the selected graph."""
from course import *
from check_course import read_book
from playwright.sync_api import sync_playwright,expect
import argparse,shutil

def run(phase,quick=False):
    out=TMP/phase;out.mkdir(parents=True,exist_ok=True);target=ROOT/'START.html';book=read_book(target)
    results=dict(hash=digest(target),captures=[],refs={},classes={},journeys=[],network=[],errors=[])
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=shutil.which('chromium'),headless=True)
        profiles=[(1440,'light'),(375,'dark')]if quick else [(1440,'light'),(375,'dark'),(768,'light'),(320,'light'),(375,'light'),(1440,'dark'),(768,'dark')]
        for width,tone in profiles:
            phone=width<600;name=f'{width}-{tone}'
            c=browser.new_context(viewport={'width':width,'height':844 if phone else 990},color_scheme=tone,offline=True,is_mobile=phone,has_touch=phone,reduced_motion='reduce',**({'user_agent':'Mozilla/5.0 (Linux; Android 13; Mobile) AppleWebKit/537.36 Chrome/141.0.0.0 Mobile Safari/537.36'}if phone else{}))
            p=c.new_page();p.set_default_timeout(3900);p.on('pageerror',lambda e:results['errors'].append(str(e)[:150]));p.on('console',lambda m:results['errors'].append(m.text[:128])if m.type=='error'else None);p.on('request',lambda r:results['network'].append(r.url[:70])if r.url.startswith(('http:','https:'))else None)
            p.goto(target.as_uri()+'#reference');p.get_by_role('link',name='Ноды в уроках · 166').click();p.get_by_role('heading',name='Ноды в уроках').wait_for();p.evaluate('document.fonts.ready')
            def snap(slug):
                p.evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
                m=p.evaluate('()=>[innerWidth,document.documentElement.scrollWidth,matchMedia("(pointer:coarse)").matches]');assert m[0]==m[1]==width and m[2]==phone,(width,m)
                path=f'{name}-{slug}.png';p.screenshot(path=str(out/path));results['captures'].append([path,p.url.partition('#')[2],*m])
            try:
                g=p.get_by_role('searchbox',name='Класс, роль или пакет');s=p.get_by_role('combobox',name='Раздел',exact=True);g.fill('проверказапроса404');expect(p.get_by_text('Нет совпадений.',exact=False)).to_be_visible();g.fill('KSaMpler');s.select_option(label='Латент, шум и сэмплирование');expect(p.get_by_text('Найдено: 3',exact=True)).to_be_visible();h=p.get_by_text('KSampler',exact=True).first;h.click();p.locator('details[open] .class-explain p').first.wait_for();snap('class');link=p.get_by_role('link',name=re.compile('^02.03 ·? *CFG')).first
                link.focus();p.keyboard.press('Enter');expect(p.get_by_role('combobox',name='Выбрать ноду · 02.03',exact=True)).to_have_value('5');expect(p.locator('.focusnode')).to_be_focused();expect(p.get_by_text('seed · после Run',exact=True)).to_be_visible();snap('opened');p.go_back();expect(g).to_have_value('KSaMpler');expect(s).to_have_value('Латент, шум и сэмплирование');expect(link).to_be_focused();results['journeys'].append(name)
                g.fill('');s.select_option(label='Все разделы');expect(p.get_by_text('Найдено: 166',exact=True)).to_be_visible()
                if (width,tone) in [(1440,'light'),(375,'dark')]:
                    # Observe the real DOM tree created by each disclosure, not a second directory builder.
                    p.evaluate('''()=>{for(const t of document.querySelectorAll('details[data-node]'))t.open=true}''');p.wait_for_function("()=>document.querySelectorAll('details[data-node] .jump-list').length===166")
                    links=p.evaluate('''()=>[...document.querySelectorAll('details[data-node]')].map(e=>[e.dataset.node,Array.from(e.querySelectorAll('a'),a=>a.hash.slice(1)),e.scrollWidth-e.clientWidth])''')
                    found=set();paths=[]
                    for cls,urls,over in links:
                        assert cls not in found and over<=1,(width,cls,over);found.add(cls);classes=[]
                        for ref in urls:
                            mode,graph,key=ref.split('/');assert mode=='wire' and next(x['kind'] for x in book['wires'][graph] if x['key']==key)==cls;classes.append(graph);paths.append(ref)
                        assert classes==book['directory']['nodes'][cls]['files'],cls
                    results['refs'][name]=len(paths);results['classes'][name]=len(found);assert found==set(book['directory']['nodes'])
            except BaseException:
                p.screenshot(path=str(out/'last-failed.png'));raise
            finally:c.close();store(out/'directory.json',results)
        browser.close()
    print(encode({k:len(v) if type(v)==list else v for k,v in results.items()}));assert not results['network'] and not results['errors']
if __name__=='__main__':
    q=argparse.ArgumentParser();q.add_argument('--phase',default='directory');q.add_argument('--quick',action='store_true');a=q.parse_args();run(a.phase,a.quick)