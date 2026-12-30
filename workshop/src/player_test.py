"""Offline CFR seek and sound controls in a real browser, including next frame vs FFmpeg."""
from course import *
import shutil, argparse, subprocess as sp, base64, io
from playwright.sync_api import sync_playwright,expect
from PIL import Image,ImageChops,ImageStat

def test(phase,full=True):
    out=TMP/phase;out.mkdir(parents=True,exist_ok=True);target=ROOT/'START.html'
    result={'hash':digest(target),'screens':[],'controls':[], 'frames':[],'errors':[],'network':[],'targets':[]}
    specs=[(1440,'light'),(375,'dark')]
    if full:specs+=[(768,'light'),(320,'light'),(1440,'dark'),(375,'light'),(768,'dark')]
    # Grab the real decoded pictures, not the slider label. The intentional jump is only one part of this test.
    raw=sp.check_output(['ffmpeg','-nostdin','-v','error','-i',str(DATA/'NP-broken.mp4'),'-pix_fmt','rgb24','-f','rawvideo','-'],timeout=24)
    stride=640*384*3;assert len(raw)==48*stride
    refs={i:Image.frombytes('RGB',(640,384),raw[i*stride:(i+1)*stride])for i in [0,14,15,16,17,47]}
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=shutil.which('chromium'),headless=True)
        for width,tone in specs:
            phone=width<600;ctx=browser.new_context(viewport={'width':width,'height':844 if phone else 990},color_scheme=tone,offline=True,is_mobile=phone,has_touch=phone,reduced_motion='reduce',**({'user_agent':'Mozilla/5.0 (Linux; Android 13; Mobile) AppleWebKit/537.36 Chrome/141.0.0.0 Mobile Safari/537.36'}if phone else{}))
            p=ctx.new_page();p.set_default_timeout(6200);p.on('pageerror',lambda e:result['errors'].append(str(e)[:100]));p.on('console',lambda m:result['errors'].append(m.text[:110])if m.type=='error'else None);p.on('request',lambda r:result['network'].append(r.url[:50])if r.url.startswith(('http:','https:'))else None)
            p.goto(target.as_uri()+'#10.14');p.wait_for_function("document.title.startsWith('10.14')");p.evaluate('document.fonts.ready')
            def go(key):
                p.evaluate('k=>location.hash=k',key);p.wait_for_function('k=>document.title.startsWith(k)',arg=key)
            def snap(key):
                p.locator('.clipset').evaluate('e=>e.scrollIntoView({block:"start"})');p.evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
                path=f'{width}-{tone}-{key}.png';p.screenshot(path=str(out/path))
                m=p.evaluate('''()=>[innerWidth,document.documentElement.scrollWidth,matchMedia('(pointer:coarse)').matches,[...document.querySelectorAll('.player button,.player input')].map(x=>[x.getBoundingClientRect().width,x.getBoundingClientRect().height]),[...document.querySelectorAll('.player')].some(x=>x.scrollWidth>x.clientWidth+1)]''')
                result['screens'].append([path,p.url.partition('#')[2],*m[:3]]);assert m[0]==m[1]==width and m[2]==phone and not m[4],m
                sizes=[min(q) for q in m[3]];assert min(sizes)>=43.9,(key,width,m);result['targets'].append([width,key,min(sizes)])
            def control(label,idx=0):return p.get_by_role('button',name=re.compile('^'+re.escape(label))).nth(idx)
            def confirm(i):
                expect(p.get_by_text(f'Кадр {i} / 47',exact=True)).to_be_visible();p.wait_for_function('i=>{const el=document.querySelector("main video");return el.readyState>=2&&!el.seeking&&el.paused&&Math.abs(el.currentTime-i/24)<.01}',arg=i)
                data=p.locator('main video').evaluate('''v=>{const c=document.createElement('canvas');c.width=v.videoWidth;c.height=v.videoHeight;c.getContext('2d').drawImage(v,0,0);return c.toDataURL('image/png').split(',')[1]}''')
                image=Image.open(io.BytesIO(base64.b64decode(data))).convert('RGB');errs={k:sum(ImageStat.Stat(ImageChops.difference(image,ref)).mean)/3 for k,ref in refs.items()};assert min(errs,key=errs.get)==i and errs[i]<3,(i,errs)
                result['frames'].append([width,tone,i,round(errs[i],4)])
            try:
                slider=p.get_by_role('slider',name=re.compile('^Индекс кадра'));slider.focus();slider.press('End');confirm(47);slider.press('Home');confirm(0)
                for _ in range(14):slider.press('ArrowRight')
                confirm(14);control('Следующий кадр').click();confirm(15);slider.press('ArrowRight');confirm(16);snap('jump');control('Следующий кадр').click();confirm(17);control('Предыдущий кадр').click();confirm(16)
                control('Скорость').click();control('Воспроизвести').click();expect(control('Пауза')).to_be_visible();p.wait_for_function('()=>document.querySelector("main video").currentTime>.73');control('Пауза').click();assert p.locator('main video').evaluate('v=>v.paused&&v.playbackRate===.5')
                if width==1440 and tone=='light' and control('На весь экран').count():
                    control('На весь экран').click();p.wait_for_function('()=>!!document.fullscreenElement');control('Выйти из полноэкранного режима').click();p.wait_for_function('()=>!document.fullscreenElement');result['controls'].append([width,'fullscreen'])
                go('11.02');snap('audio');expect(p.get_by_text('0,00 с / 0,60 с',exact=True)).to_have_count(2);assert p.locator('.peaks rect').count()==200
                for i in [0,1]:
                    player=p.locator('figure').filter(has=p.locator('audio')).nth(i);player.get_by_role('button',name=re.compile('^Выключить звук')).click();expect(player.get_by_role('button',name=re.compile('^Включить звук'))).to_be_visible()
                control('Повторять').click();control('Воспроизвести').click();p.wait_for_function('()=>document.querySelector("audio").currentTime>0.04');control('Воспроизвести').click();p.wait_for_function('()=>document.querySelectorAll("audio")[1].currentTime>0.04');assert p.locator('audio').first.evaluate('m=>m.loop&&m.muted&&m.paused')
                handle=p.locator('audio').nth(1).element_handle();go('11.09');assert handle.evaluate('m=>m.paused');snap('sync')
                bar=p.get_by_role('slider',name=re.compile('^Индекс кадра')).first
                for _ in range(12):bar.press('ArrowRight')
                p.wait_for_function('()=>document.querySelector(".scrub").style.getPropertyValue("--pos")=="25%"');assert p.locator('.timer').first.inner_text().startswith('0,50')
                go('12.09');snap('turn');assert not p.locator('main [controls]').count();result['controls'].append([width,tone,'CFR, speed, play/pause, loop, mute, A/B, stop, targets'])
            except BaseException:
                p.screenshot(path=str(out/'last-failed.png'));raise
            finally:store(out/'player.json',result);ctx.close()
        browser.close()
    print(encode({k:len(v) if type(v)==list else v for k,v in result.items()}));print('max pixel MAE',max(v[-1] for v in result['frames']));assert not result['errors'] and not result['network']
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',default='player');p.add_argument('--quick',action='store_true');a=p.parse_args();test(a.phase,not a.quick)