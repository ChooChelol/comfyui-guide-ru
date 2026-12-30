"""Deterministic editor + API graph pairs. Optional schema refresh reads only a local registry.
The portable cache stores only port types and widget names, NEVER local input lists.
"""
from course import *
import math,uuid,copy,collections,urllib.request as U,functools,textwrap
from dataclasses import dataclass

CK='waiIllustriousSDXL_v170.safetensors'
LORA='AddMicroDetails_Illustrious_v6.safetensors'
POS='masterpiece, best quality, scenery, no humans, (a single freestanding teal newspaper kiosk:1.35), small square wooden booth in the center of an empty plaza, magazines on shelves, striped awning, single yellow lantern, rainy night, puddles, dark blue sky, front view, full building, anime background'
NEG='low quality, blurry, text, logo, watermark, people, cars, overexposed'
MIRA='masterpiece, best quality, solo adult woman courier, short black bob haircut, round silver glasses, buttoned yellow raincoat, large red canvas satchel, standing at a teal newspaper kiosk in the rain at night, yellow lantern, medium shot, detailed anime illustration'
NOMIRA='low quality, blurry, text, watermark, nudity, cleavage, extra limbs, extra fingers, cropped face'
SEED=271828;W=832;H=832;STEPS=24;SCALE=5.0
NS=uuid.UUID('fe990a67-634b-42ca-87ab-1aef5bd916a0')
UID=lambda tag:str(uuid.uuid5(NS,tag))
PALETTES=[('#155550','#173735'),('#274c70','#1d3148'),('#774a22','#402c1f'),('#554269','#342a42'),('#5c3a3e','#34262c')]
CACHE=SRC/'ports.json';PORTS=read(CACHE) if CACHE.exists() else {}
WIRE={};LIVE={}

LAB_NODES={'NPDimensions','NPMaskedInvert','NPFileLabel'}

def refresh():
    with U.urlopen('http://127.0.0.1:8188/object_info',timeout=20) as res:LIVE.update(json.load(res))

    if os.environ.get('NP_LAB_ENABLED')=='1':
        with U.urlopen('http://127.0.0.1:18188/object_info',timeout=15) as rs:special=json.load(rs)
        for cls in LAB_NODES:
            assert special[cls]['python_module']=='custom_nodes.nightpost_lab'
            LIVE[cls]=special[cls]

def getdef(t):
    if LIVE and not (t in LAB_NODES and t not in LIVE and t in PORTS):
        if t not in LIVE:raise ValueError('Missing: '+t)
        n=LIVE[t];inputs=[]
        for k in ['required','optional']:
            for field,spec in n['input'].get(k,{}).items():
                typ='COMBO' if isinstance(spec[0],list) else spec[0];cfg=spec[1] if len(spec)>1 and isinstance(spec[1],dict) else {}
                primitive=typ in ['INT','FLOAT','BOOLEAN','COMBO','STRING'] and not (cfg.get('forceInput') or cfg.get('force_input'))
                if t=='CreateCameraInfo' and field=='mode':
                    inputs.extend([[k,'DYNAMIC',True,True,False] for k in ['mode','mode.yaw','mode.pitch','mode.distance']]);continue
                if t=='DecimateMesh' and field=='placement_mode':
                    inputs.append([field,'DYNAMIC',True,True,False]);continue
                if typ=='COLOR' and t in ('RenderMesh','RenderSplat'):primitive=True
                if t in ('Load3D','Load3DAdvanced') and typ=='LOAD_3D':
                    if t=='Load3D':inputs.extend([[name,'DYNAMIC',True,True,False] for name in ('upload 3d model','upload extra resources','clear')])
                    inputs.append([field,'DYNAMIC',True,True,False]);continue
                if typ=='COMFY_AUTOGROW_V3' and t=='TextEncodeQwenImage21' and field=='images':
                    inputs.append(['images.image_1','IMAGE',False,False,False]);continue
                if t=='TextGenerateV2' and field=='sampling_mode':
                    inputs.append([field,'DYNAMIC',True,True,False]);continue
                if t=='TextGenerateV2' and field in ('images','videos','audios'):
                    inputs.append([field+'.'+field[:-1]+'1','AUDIO' if field=='audios' else 'IMAGE',False,False,False]);continue
                if t=='LLMSessionChatNode' and field=='media_inputs':
                    inputs.append(['media_inputs.media_0','*',False,False,False]);continue
                if t=='ComfySwitchNode' and field in ('on_false','on_true'):
                    inputs.append([field,'*',False,False,False]);continue
                if t=='ComfyMathExpression' and field=='values':
                    inputs.extend([['values.'+a,'FLOAT,INT,BOOLEAN',a=='a',False,False] for a in 'ab']);continue
                if t=='StartLoop' and field=='mode':
                    inputs.extend([['mode','DYNAMIC',True,True,False],['mode.num_iterations','DYNAMIC',True,True,False]]);continue
                if t in ('StartLoop','EndLoop') and typ=='COMFY_MATCHTYPE_V3':typ='*'
                if t=='EndLoop' and field=='terminations':
                    inputs.append(['terminations.termination0','*',False,False,False]);continue
                if t=='ConcatenateVideo' and field=='videos':
                    inputs.extend([['videos.video0','VIDEO',True,False,False],['videos.video1','VIDEO',True,False,False]]);continue
                if t=='BatchImagesNode' and field=='images':
                    inputs.extend([[f'images.image{j}','IMAGE',True,False,False] for j in range(2)]);continue
                if t=='SaveAudioAdvanced' and field=='format':
                    inputs.append(['format','DYNAMIC',True,True,False]);continue
                if t=='SaveVideo' and field=='format':
                    inputs.extend([['format','DYNAMIC',True,True,False],['format.codec','DYNAMIC',True,True,False]]);continue
                if t=='SaveVideo' and field=='codec':
                    inputs.append(['codec','DYNAMIC',False,True,False]);continue
                if t=='LTXVEmptyLatentAudio' and field=='frame_rate':primitive=True
                # Legacy integer seed widgets add a frontend-only control even without a registry flag.
                if t in ('FaceDetailer','UltimateSDUpscale','TrainLoraNode','VAEDecodeTripoSplat') and field=='seed':control=True
                else:control=bool(cfg.get('control_after_generate'))
                inputs.append([field,typ,k=='required',primitive,control])
        out=[['COMBO' if isinstance(z,list) else z,q] for z,q in zip(n.get('output',[]),n.get('output_name',n.get('output',[])))]
        if t=='SaveGLB':inputs.append(['image','DYNAMIC',True,True,False])
        if t in ('ComfySwitchNode','EndLoop','StartLoop'):
            for decl in out:
                if decl[0]=='COMFY_MATCHTYPE_V3':decl[0]='*'
        PORTS[t]={'i':inputs,'o':out,'final':bool(n.get('output_node')),'module':n.get('python_module','')}
    return PORTS[t]

def note(id,x,y,w,h,title,text,palette=0):
    return dict(id=id,type='MarkdownNote',pos=[x,y],size=[w,h],order=0,mode=0,flags={},inputs=[],outputs=[],properties={},title=title,widgets_values=[text],widgets_values_named={'text':text},color=PALETTES[palette][0],bgcolor=PALETTES[palette][1])

def editor_graph(id,nodes,links,groups,sub,zoom=.75,offset=None):
    for i,n in enumerate(nodes):n['order']=i
    return dict(id=UID('file/'+id),revision=0,last_node_id=max(n['id'] for s in [{'nodes':nodes}]+sub for n in s['nodes']),last_link_id=max([0]+[l[0] for l in links]),nodes=nodes,links=links,groups=groups,definitions={'subgraphs':sub},config={},extra={'ds':{'scale':zoom,'offset':offset or [115,175]}},version=0.4)

def page(id,name,ns):
    for i,n in enumerate(ns):n['order']=i
    right=max(n['pos'][0]+n['size'][0] for n in ns)
    return dict(id=UID('sub/'+id),version=1,state=dict(lastGroupId=0,lastNodeId=max(n['id'] for n in ns),lastLinkId=0,lastRerouteId=0),revision=0,config={},name=name,inputNode={'id':-10,'bounding':[-154,0,110,52]},outputNode={'id':-20,'bounding':[right+44,0,110,52]},inputs=[],outputs=[],widgets=[],nodes=ns,groups=[],links=[],extra={})

def portal(id,x,y,w,title,sub,style=0):
    return dict(id=id,type=sub['id'],pos=[x,y],size=[w,28],flags={},order=0,mode=0,inputs=[],outputs=[],title=title,properties={},widgets_values=[],widgets_values_named={},color=PALETTES[style][0],bgcolor=PALETTES[style][1])

@dataclass(frozen=True)
class Edge:
    id:int
    slot:int=0
    def __getitem__(self,key):return Edge(self.id,key)

class Graph:
    def __init__(self,id,short,desc,kind='focus',filename=None):
        self.id=id;self.name=filename or id;self.short=short;self.desc=desc;self.kind=kind
        self.nodes=[];self.links=[];self.api={};self.widgets={};self.inputs=set();self.weights=set();self.warnings=[];self.zoom=None;self.groups=[];self.overrides={}
    def n(self,t,label,col,row,sz=None,tint=1,**kw):
        typ=getdef(t);i=len(self.nodes)+1;inp=[];outs=[];props={'Node name for S&R':t};wv=[];keys=[];actual={};defs=typ['i']
        leftover=set(kw)-{n[0] for n in defs};assert not leftover,(self.name,t,leftover)
        for key,dtype,req,primitive,control in defs:
            if key not in kw:
                if req:raise ValueError((self.id,t,'нет',key))
                if not primitive:inp.append({'name':key,'type':dtype,'link':None})
                continue
            val=kw[key];linked=isinstance(val,Edge)
            if primitive:
                widget=val if not linked else (False if dtype=='BOOLEAN' else '' if dtype=='STRING' else 0)
                wv.append(widget);keys.append(key)
                if control:wv.append('fixed');keys.append('$control_'+key)
                if (t,key) in [('LoadImage','image'),('LoadVideo','file')]:wv.append('image');keys.append('$file')
                if (t,key)==('LoadAudio','audio'):wv.append('');keys.append('$file')
                if not linked:
                    actual[key]=val
                    if t.startswith('Load') and key in ('image','video','audio','file','latent','model_file') and isinstance(val,str) and val:self.inputs.add(val.removeprefix('3d/') if key=='model_file' else val)
                    if (key.endswith('_name') or key in ('clip_name1','clip_name2','clip_name3') or t=='LLMSessionChatNode' and key in ('model','mmproj')) and key not in ('sampler_name','scheduler_name') and isinstance(val,str) and '.' in val:self.weights.add(val)
                    if t in LIVE and dtype!='DYNAMIC':
                        spec=next(LIVE[t]['input'][a][key] for a in ('required','optional') if key in LIVE[t]['input'].get(a,{}));opts=spec[0] if isinstance(spec[0],list) else spec[1].get('options',[]) if dtype=='COMBO' and len(spec)>1 else []
                        if dtype=='COMBO' and val not in opts:self.warnings.append([t,key,val])
                        if len(spec)>1 and isinstance(val,(float,int)):
                            c=spec[1];assert c.get('min',-1e20)<=val<=c.get('max',1e20),(self.id,t,key,val)
                    continue
            if not linked:raise ValueError((self.name,t,'edge expected',key,val))
            previous=self.nodes[val.id-1];source=previous['outputs'][val.slot];lid=len(self.links)+1
            assert dtype in ('*',source['type']) or source['type']=='*' or source['type'] in dtype.split(','),(self.name,t,key,dtype,source['type'])
            source['links'].append(lid);self.links.append([lid,val.id,val.slot,i,len(inp),source['type']]);e={'name':key,'type':dtype,'link':lid}
            if primitive:e['widget']={'name':key}
            inp.append(e);actual[key]=[str(val.id),val.slot]
        for slot,(outtype,name) in enumerate(typ['o']):outs.append(dict(name=name,type=outtype,links=[],slot_index=slot))
        minheight=max(80,43+26*len(wv)+23*max(len(inp),len(outs)))
        default=[330,minheight]
        if t=='LoadImage':default=[335,346]
        if t.startswith(('SaveImage','PreviewImage')):default=[335,340]
        if t.startswith('CLIPTextEncode'):default=[354,max(minheight,210)]
        if t.startswith('KSampler'):default=[332,max(minheight,310)]
        if t=='CheckpointLoaderSimple':default=[350,118]
        width,height=sz or default;title=label or t
        node=dict(id=i,type=t,pos=[round(col*399),round(row)],size=[width,height],order=i-1,flags={},mode=0,inputs=inp,outputs=outs,properties=props,widgets_values=wv,title=title,color=PALETTES[tint][0],bgcolor=PALETTES[tint][1]);self.nodes.append(node);self.widgets[str(i)]=keys;self.api[str(i)]=dict(class_type=t,inputs=actual)
        return Edge(i)
    def save(self,im,suffix='frame',x=3,y=234,label='Запись PNG',sz=None):
        return self.n('SaveImage',label,x,y,sz,0,images=im,filename_prefix=f'NightPost/{self.name.replace(".","-")}/{suffix}')
    def prev(self,im,x,y,title='Быстрый просмотр',sz=None):return self.n('PreviewImage',title,x,y,sz,3,images=im)
    def ck(self,x=0,y=245,ckpt=CK):return self.n('CheckpointLoaderSimple','01   /   Полный SDXL',x,y,tint=0,ckpt_name=ckpt)
    def text(self,clip,text=POS,x=1,y=249,title='02   /   Что рисуем',tint=1,sz=None):return self.n('CLIPTextEncode',title,x,y,sz,tint,text=text,clip=clip)
    def latent(self,x=0,y=488,w=W,h=H,batch=1):return self.n('EmptyLatentImage','Размер до генерации',x,y,[332,126],2,width=w,height=h,batch_size=batch)
    def sam(self,model,pos,neg,z,x=2,y=250,title='03   /   KSampler',seed=SEED,steps=STEPS,cfg=SCALE,sampler='euler',sched='normal',denoise=1.):
        return self.n('KSampler',title,x,y,[337,310],3,model=model,positive=pos,negative=neg,latent_image=z,seed=seed,steps=steps,cfg=cfg,sampler_name=sampler,scheduler=sched,denoise=denoise)
    def dec(self,z,vae,x=2,y=647,title='04   /   LATENT → IMAGE',tile=False):
        args=dict(samples=z,vae=vae)
        if tile:args.update(tile_size=512,overlap=64,temporal_size=64,temporal_overlap=8)
        return self.n('VAEDecodeTiled' if tile else 'VAEDecode',title,x,y,[327,78 if not tile else 196],1,**args)
    def image(self,file='NP-kiosk.png',x=0,y=238,title='Исходник · Load Image',sz=None):return self.n('LoadImage',title,x,y,sz,0,image=file)
    def enc(self,im,vae,x=1,y=670,title='IMAGE → LATENT'):return self.n('VAEEncode',title,x,y,[326,86],2,pixels=im,vae=vae)
    def scale(self,im,x,y,w,h,method='lanczos',crop='disabled',title='Масштаб · ImageScale'):return self.n('ImageScale',title,x,y,[330,165],1,image=im,upscale_method=method,width=w,height=h,crop=crop)
    def stitch(self,a,b,x,y,side='right',space=8,title='Склейка без ресайза'):
        return self.n('ImageStitch',title,x,y,[340,194],2,image1=a,image2=b,direction=side,match_image_size=False,spacing_width=space,spacing_color='white')
    def finish(self,lesson):
        assert self.nodes
        used={int(k[1]) for k in self.links};orphan=[n['type'] for n in self.nodes if n['id'] not in used and not PORTS[n['type']]['final']];assert not orphan,(self.name,orphan)
        n=copy.deepcopy(self.nodes);xwidth=max(v['pos'][0]+v['size'][0] for v in n);yh=max(v['pos'][1]+v['size'][1] for v in n)
        table=TOP[self.id]; req=' · '.join(C['resources'][r] for r in table['res']);
        header='## '+self.short+'\n\n### '+self.desc
        notes=[note(901,0,0,700,151,self.id+'   /   Ночная почта',header,0),note(902,742,0,538,151,'Проверка   /   '+req,'### '+table['check'],1)]
        height=162;steps=lesson['steps'];chunks=[];blurb=lesson['idea']+'\n\n**Нужно.** '+lesson['need']
        def splitblocks(head,txt):
            while len(txt)>595:
                cut=max(txt.rfind('. ',0,570)+1,txt.rfind('。',0,570));cut=cut if cut>220 else txt.rfind(' ',0,565)
                if cut<1:cut=550
                chunks.append((head,txt[:cut]));txt=txt[cut:].lstrip();head='Продолжение'
            chunks.append((head,txt))
        splitblocks('Перед началом',blurb)
        for j,(t,s) in enumerate(steps):splitblocks(f'{j+1:02}   /   {t}',s)
        splitblocks('Если не получилось','\n\n'.join('**'+t+'.** '+s for t,s in lesson['issues']))
        splitblocks('Проверьте себя',lesson['quiz'][0]+'\n\n**Ответ.** '+lesson['quiz'][1]+'\n\n**Сами.** '+lesson['transfer'])
        subs=[];np=math.ceil(len(chunks)/4); pw=min(443,(max(1260,xwidth)-36*(np-1))//np)
        for p in range(np):
            start=4*p;bits=chunks[start:start+4];lst=[]
            for j,(title,txt) in enumerate(bits):
                lst.append(note(1100+start+j,(j%2)*594,(j//2)*407,565,349,title,'### '+txt.replace('\n\n','\n\n### '),[1,0,3,2][j]))
            sub=page(self.name+'/'+str(p),self.id+' · '+str(p+1),lst);subs.append(sub)
            label='Шаги   /   '+str(p+1)+' из '+str(np)+'    •    открыть справа'
            notes.append(portal(910+p,p*(pw+34),212,pw,label,sub,3 if p else 0))
        for a in n:a['pos'][1]+=76
        n=notes+n
        for i,a in enumerate(n):
            x,y=a['pos'];w,h=a['size']
            for b in n[:i]:
                X,Y=b['pos'];ww,hh=b['size']
                assert x+w<=X or X+ww<=x or y+h+30<=Y or Y+hh+30<=y,(self.name,a['id'],b['id'],'overlap')
        zoom=self.zoom or max(.65,min(.87,1260/max(1280,xwidth),815/(yh+110)))
        wf=editor_graph(self.name,n,self.links,self.groups,subs,round(zoom,3),[140,max(155,round(138/zoom))]);return wf

def simple(id,desc,title='Три ноды без весов',kind='focus'):
    g=Graph(id,title,desc,kind);im=g.n('EmptyImage','01   /   Задайте цвет',0,411,[390,164],0,width=640,height=384,batch_size=1,color=0x167D86)
    g.prev(im,1.67,227,'02   /   Только превью',[504,211]);g.save(im,'tile' if id=='00.03' else 'wire',1.67,503,'03   /   Постоянный PNG',[504,237]);return g

def basic(id,desc,short='Открытка · SDXL',text=POS,negative=NEG,w=W,h=H,kind='focus',**args):
    g=Graph(id,short,desc,kind);c=g.ck();p=g.text(c[1],text);q=g.text(c[1],negative,y=532,title='02   /   Что исключить',tint=4,sz=[354,148]);l=g.latent(w=w,h=h);z=g.sam(c,p,q,l,**args);out=g.dec(z,c[2]);g.save(out,'kiosk',3,248,'05   /   Открытка в output',[360,433]);return g

def recipes():
    yield simple('00.03','Установите `640 × 384`, цвет `#167D86`, нажмите **Run**. Сравните превью с PNG `NightPost/00-03/tile`. Затем поменяйте только ширину на 384.')
    yield simple('00.04','Скопируйте источник. Поменяйте цвет копии. Переподключите к ней только превью. До запуска предскажите, какой цвет попадёт на диск.','Развилка · проба проводов')
    yield basic('00.06','Выберите свой полный SDXL без Lightning. Запустите один раз. В `output/NightPost/00-06/` найдите киоск. Замените `yellow lantern` на `red lantern`; seed оставьте fixed.')
    yield basic('00.07','Выберите свой SDXL. Запустите два своих варианта с разными префиксами. Снимите только собственный ожидающий вариант. Не очищайте очередь.','Очередь · две версии')
    yield simple('00.08','Включите сохранение метаданных. Экспортируйте граф редактора. После Run перетащите исходный PNG в новую вкладку. Сопоставьте провод и цвет.','Восстановление из PNG')
    yield basic('00.10','Это исправная контрольная схема. Поломки создавайте только в копиях. Сравните схему и сообщение ошибки до любых переустановок.','Рабочий эталон',kind='base')
    yield basic('00.11','Сначала соберите свой граф. Затем сравните с этим примером, запишите название модели и версию редактора. Проверьте другой сюжет.','Контрольная · сверка',kind='answer')
    for names in ('foundation','pictures','motion','practice','coding'):
        if (SRC/(names+'.py')).exists():
            m=__import__(names);yield from m.recipes()

def buildgraphs(ids=(),live=False,check=False):
    if live and check:raise ValueError('Выберите --live или проверку --check без сети и записи.')
    if live:refresh()
    ls=lessons(True);res={};missing=[]
    for g in recipes():
        if g.id not in ls or ids and g.name not in ids:continue
        assert g.name not in res,g.name
        wf=g.finish(ls[g.id])
        if g.name in ('15.02-fold','15.07-checked','15.03') or g.id=='16.08': 
            from fold import adapt
            wf=adapt(g,wf)
        path=store(OUT/'workflows'/g.id[:2]/(g.name+'.json'),wf,check)
        if not check and (SRC/'run_local.py').is_file():store(TMP/'spec'/(g.name+'.json'),dict(prompt=g.api,widgets=g.widgets,sha256=digest(path)))
        res[g.name]=dict(topic=g.id,tag=g.kind,title=g.short,caption=g.desc,inputs=sorted(g.inputs),weights=sorted(g.weights),nodes=len(g.nodes),classes=list(dict.fromkeys(x['type'] for x in g.nodes)),sha256=digest(path))
        if g.warnings:missing.append((g.name,g.warnings))
    if not ids:store(SRC/'inventory.json',res,check)
    if live:
        store(CACHE,PORTS)
        if not ids:store(TMP/'unavailable.json',dict(missing))
    print('graphs',len(res),'port schemas',len(PORTS),'unresolved choices',len(missing),str(missing[:8])[:700]);return res

if __name__=='__main__':
    sys.modules['graphs']=sys.modules[__name__];buildgraphs([a for a in sys.argv[1:] if not a.startswith('--')],'--live' in sys.argv,'--check' in sys.argv)