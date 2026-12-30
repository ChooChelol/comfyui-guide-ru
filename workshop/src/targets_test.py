"""One read-only pass over every internal control target and every chapter passage."""
from course import *
from check_course import read_book
from playwright.sync_api import sync_playwright
from collections import Counter
import shutil, argparse

def run(phase):
    out=TMP/phase;out.mkdir(parents=True,exist_ok=True);target=ROOT/'START.html';data=read_book(target)
    pages=['home','lessons','routes','reference','journal','nodes']+['c/'+c['id']for c in CFG]+['r/'+r['id']for r in C['routes']]+list(TOP)+['track/'+r['id']+'/'+k for r in C['routes'] for k in r['items']]
    valid=set(pages);ext={C['docs']+x[1] for x in C['links']};seen=set();assert len(pages)==len(valid)
    links=buttons=0;bad=[];net=[];errs=[];snaps=[];checked=[];pack_ids=set()
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=shutil.which('chromium'));c=b.new_context(viewport={'width':375,'height':844},has_touch=True,is_mobile=True,offline=True,user_agent='Mozilla/5.0 (Linux; Android 14; Mobile) AppleWebKit/537.36 Chrome/159.0.0.0 Mobile Safari/537.36',reduced_motion='reduce');p=c.new_page();p.set_default_timeout(9700)
        p.on('pageerror',lambda e:errs.append(str(e)[:143]));p.on('request',lambda r:net.append(r.url[:86])if r.url.startswith(('http://','https://')) else None);p.goto(target.as_uri());p.wait_for_function("document.documentElement.dataset.textLayout!==undefined")
        for page in pages:
            p.evaluate('k=>location.hash=k',page);p.wait_for_function('t=>ctx.page===t',arg=page)
            row=p.evaluate('''()=>{const links=Array.from(document.querySelectorAll('a[href]'),e=>e.getAttribute('href')),buttons=Array.from(document.querySelectorAll('button[data-load]'),e=>e.dataset.load),invalid=[];const s=new Set();for(const t of document.querySelectorAll('[id]')){if(!t.id||s.has(t.id))invalid.push('ID '+t.id);s.add(t.id)}for(const t of document.querySelectorAll('[aria-describedby],[aria-labelledby],label[for]')){for(const nm of ['aria-describedby','aria-labelledby','for']){if(t.hasAttribute(nm))for(const id of t.getAttribute(nm).split(' '))if(!s.has(id))invalid.push('label '+id)}}const over=document.documentElement.scrollWidth-innerWidth;if(over)invalid.push('width '+over);return [links,buttons,invalid,Array.from(document.querySelectorAll('[data-pack]'),b=>b.dataset.pack),document.querySelector('main h1')?.textContent]}''')
            anchors,refs,invalid,packs,title=row;links+=len(anchors);buttons+=len(refs);pack_ids.update(packs)
            if invalid or not title:bad.append([page,invalid[:5]])
            for f in refs:
                if f not in data['files']:bad.append([page,f])
            for href in anchors:
                if href=='#content':continue
                if href.startswith('https://'):
                    if href not in ext:bad.append([page,href])
                    seen.add(href)
                elif not href.startswith('#') or href[1:] not in valid:bad.append([page,href])
            if page in TOP:
                path=C['study_order'];j=path.index(page)
                expected=path[j+1] if j<len(path)-1 else 'journal'
                if p.locator('main nav[aria-label="Ход уроков"] a').last.get_attribute('href')!='#'+expected:bad.append([page,'study_order',expected])
            if page.startswith('track/'):
                _,r,k=page.split('/');ls=next(x['items'] for x in C['routes'] if x['id']==r);i=ls.index(k);expected='track/'+r+'/'+ls[i+1] if i<len(ls)-1 else 'r/'+r
                if p.locator('main nav[aria-label="Ход уроков"] a').last.get_attribute('href')!='#'+expected:bad.append([page,'next',expected])
            if page in ('00.03','00.04','06.14','track/wan/10.08','r/movie','c/00'):
                if page in ('00.03','00.04'):
                    p.locator('.gallery').evaluate('e=>e.scrollIntoView({block:"start"})');p.locator('.gallery img').first.evaluate('im=>im.decode()')
                f=page.replace('/','-')+'.png';p.screenshot(path=str(out/f));snaps.append([page,f,p.evaluate('innerWidth')])
            checked.append(page)
        c.close();b.close()
    missing=ext-seen;missed_packs=set(TOP)|{'route-'+r['id'] for r in C['routes']}|{'all'};missed_packs-=pack_ids
    info=dict(html=digest(target),pages=len(checked),chapters=len(CFG),track_visits=sum(t.startswith('track/') for t in checked),links=links,file_buttons=buttons,external_addresses=len(seen),pack_buttons=len(pack_ids),captures=snaps,errors=errs,network=net,missing=sorted(missing),missed_packs=sorted(missed_packs),bad=bad)
    store(out/'targets.json',info);print(encode({k:len(v) if type(v)==list else v for k,v in info.items()}));print(str(bad[:6])[:459],str(sorted(missing))[:116],str(errs[:1]));assert not (bad or missing or missed_packs or errs or net) and checked==pages
if __name__=='__main__':
    q=argparse.ArgumentParser();q.add_argument('--phase',default='targets');run(q.parse_args().phase)
