"""Verify live node navigation using ordinary browser events, against the editor documents."""
from course import *
from check_course import read_book
from playwright.sync_api import sync_playwright,expect
import argparse,shutil,collections,time

def run(phase,quick=False):
    out=TMP/phase;out.mkdir(parents=True,exist_ok=True);target=ROOT/'START.html';book=read_book(target)
    results=dict(hash=digest(target),captures=[],views={},visited={},keys=[],network=[],errors=[],fail=[])
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=shutil.which('chromium'),headless=True)
        profiles=[(1440,'light'),(375,'dark')]if quick else [(1440,'light'),(375,'dark'),(768,'light'),(320,'light'),(375,'light'),(1440,'dark'),(768,'dark')]
        for width,tone in profiles:
            phone=width<600;name=f'{width}-{tone}'
            c=browser.new_context(viewport={'width':width,'height':844 if phone else 990},color_scheme=tone,offline=True,is_mobile=phone,has_touch=phone,reduced_motion='reduce',**({'user_agent':'Mozilla/5.0 (Linux; Android 13; Mobile) AppleWebKit/537.36 Chrome/141.0.0.0 Mobile Safari/537.36'}if phone else{}))
            p=c.new_page();p.set_default_timeout(5100);p.on('pageerror',lambda e:results['errors'].append(str(e)[:150]));p.on('console',lambda m:results['errors'].append(m.text[:128])if m.type=='error'else None);p.on('request',lambda r:results['network'].append(r.url[:70])if r.url.startswith(('http:','https:'))else None)
            p.goto(target.as_uri());p.wait_for_function("document.documentElement.dataset.textLayout!==undefined");p.evaluate('document.fonts.ready')
            def go(k):
                p.evaluate('k=>location.hash=k',k);p.wait_for_function('k=>document.title.startsWith(k)',arg=k)
            def open_graph(k):
                btn=p.get_by_text('Проследить связи · '+k+' ·',exact=False).first;btn.click();sel=p.get_by_role('combobox',name='Выбрать ноду · '+k,exact=True);expect(sel).to_be_visible();p.locator('.focusnode').first.wait_for();return sel
            def snap(slug):
                p.locator('details.trace[open]').first.evaluate('e=>e.scrollIntoView({block:"start"})');p.evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
                m=p.evaluate('()=>[innerWidth,document.documentElement.scrollWidth,matchMedia("(pointer:coarse)").matches]');assert m[0]==m[1]==width and m[2]==phone,(width,m)
                path=f'{name}-{slug}.png';p.screenshot(path=str(out/path));results['captures'].append([path,p.url.partition('#')[2],*m])
            try:
                go('00.03');select=open_graph('00.03');expect(select).to_have_value('1');expect(p.get_by_text('#167D86 · 1473926',exact=True)).to_be_visible();snap('fork')
                p.get_by_role('button',name=re.compile('Перейти: № 3 · SaveImage')).first.focus();p.keyboard.press('Enter');expect(select).to_have_value('3');expect(p.locator('.focusnode')).to_be_focused();expect(p.get_by_text('NightPost/00-03/tile',exact=True).first).to_be_visible()
                p.get_by_role('button',name=re.compile('Вернуться к предыдущей ноде')).first.click();expect(select).to_have_value('1');results['keys'].append([name,'first PNG: preview vs save, keyboard, back'])
                go('02.03');select=open_graph('02.03');expect(select).to_have_value('5');expect(p.locator('.settings')).to_contain_text('fixed');expect(p.get_by_role('button',name=re.compile('Перейти: № 3 · CLIPTextEncode.*negative'))).to_be_visible();snap('cfg')
                select.select_option('3');expect(p.locator('.settings')).to_contain_text('low quality');p.get_by_role('button',name=re.compile('Перейти: № 5 · KSampler')).first.click();expect(select).to_have_value('5')
                go('15.02');select=open_graph('15.02-fold');expect(select).to_have_value('80:4');expect(p.locator('.focusnode')).to_contain_text('Ресайз и PNG');expect(p.locator('.settings')).not_to_contain_text('width');snap('fold')
                if (width,tone) in [(1440,'light'),(375,'dark')]:
                    keys=['15.02','02.03','16.08','10.09']if quick else [k for k,r in book['rows'].items() if r.get('graphs')];visited=[];tested=0
                    for key in keys:
                        if p.url.partition('#')[2]==key:go('00.01')
                        go(key)
                        # Trigger each connected input, not a reconstruction of the renderer.
                        rows=p.evaluate('''()=>{let reports=[];for(const e of document.querySelectorAll('details.trace')){e.open=true;const c=e.querySelector('select');let each=[],bad=[];for(const opt of c.options){c.value=opt.value;c.dispatchEvent(new Event('change',{bubbles:true}));let a=e.querySelector('.focusnode .selected-key');let item=[c.value,a?.textContent,e.querySelectorAll('button[data-wire]').length,e.querySelectorAll('dt').length];each.push(item);for(const n of e.querySelectorAll('.settings dd,.pincol .pin,.focusnode,.schematic'))if(n.scrollWidth>n.clientWidth+2)bad.push([c.value,n.className,n.scrollWidth,n.clientWidth]);}reports.push([e.dataset.graph,each,bad.slice(0,3),document.documentElement.scrollWidth-innerWidth]);e.open=false}return reports}''')
                        assert len(rows)==len(book['rows'][key]['graphs']),(key,rows)
                        for gid,items,bad,overflow in rows:
                            mapping=book['wires'][gid];visited.append(gid);assert len(items)==len(mapping)
                            if bad or overflow:results['fail'].append([width,gid,bad,overflow])
                            for n,(ix,title,degree,settings) in zip(mapping,items):
                                assert n['key']==ix and title=='№ '+ix+' · '+n['kind'] and settings==len(n['set']),(gid,ix,settings)
                                assert degree==len(n['in'])+sum(t[1]==ix for m in mapping for t in m['in']),(gid,ix,degree);tested+=1
                    if not quick:assert set(visited)==set(book['graphs'])and len(visited)==len(set(visited))
                    results['views'][name]=tested;results['visited'][name]=len(visited)
            except BaseException:
                p.screenshot(path=str(out/'last-failed.png'));raise
            finally:c.close();store(out/'wires.json',results)
        browser.close()
    print(encode({k:len(v) if type(v)==list else v for k,v in results.items()}));print(str(results['fail'][:3])[:370]);assert not any(results[k] for k in ('network','fail','errors'))
if __name__=='__main__':
    q=argparse.ArgumentParser();q.add_argument('--phase',default='wires');q.add_argument('--quick',action='store_true');a=q.parse_args();run(a.phase,a.quick)
