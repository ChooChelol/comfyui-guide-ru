"""Add original graphs for optional families. No fake files or automatic model downloads.
The model filenames are teaching examples, selected from compatible model cards or local template recipes.
"""
from motion import *
from masks import repair
from language import field,show

def first():
    g=Graph('04.02','SD 1.5 · отдельный комплект','Нужен собственный полный чекпойнт SD 1.5. Выберите его в первой ноде. У этого примера 512 × 512 и нет узлов SDXL.','large')
    c=g.n('CheckpointLoaderSimple','SD 1.5 · нужен свой файл',0,247,[345,122],0,ckpt_name='v1-5-pruned-emaonly.safetensors')
    p=g.text(c[1],lessons(True)['04.02']['examples'][0][1]);q=g.text(c[1],'',1,584,'Исключения · оставьте пустым',4)
    z=g.latent(w=512,h=512);sam=g.sam(c,p,q,z,steps=20,cfg=7.);g.save(g.dec(sam,c[2]),'basic',3,336);return g

def refiner():
    g=Graph('04.04','Base → Refiner','Два отдельных чекпойнта. Проверьте имена и остаток шума на границе 20/25. Для честной базы замените пару одним полным проходом Base.','large');a=g.ck(0,248,'sd_xl_base_1.0.safetensors');b=g.n('CheckpointLoaderSimple','SDXL Refiner · отдельно',0,870,[350,118],0,ckpt_name='sd_xl_refiner_1.0.safetensors');z=g.latent(0,484,1024,1024);s=z
    for j,k in enumerate((a,b)):
        y=255+657*j;p=g.text(k[1],POS,1.08,y,'Позитив · '+['Base','Refiner'][j]);q=g.text(k[1],NEG,1.08,y+308,'Негатив · '+['Base','Refiner'][j],4,sz=[352,169]);s=g.n('KSamplerAdvanced',['Base · оставить шум','Refiner · завершить'][j],2.20+j*1.14,y,[357,408],3,model=k,positive=p,negative=q,latent_image=s,add_noise='disable' if j else 'enable',noise_seed=SEED,steps=25,cfg=8.,sampler_name='euler',scheduler='normal',start_at_step=20 if j else 0,end_at_step=25 if j else 20,return_with_leftover_noise='disable' if j else 'enable')
    v=g.dec(s,b[2],4.4,959,'VAE · из Refiner');g.save(v,'refined',5.51,844);return g

def sd3():
    g=Graph('04.07','SD 3.5 · полный комплект','Для варианта с упакованными текстовыми энкодерами. До запуска подтвердите состав файла. Для отдельной поставки замените текстовый путь целиком.','large');c=g.n('CheckpointLoaderSimple','SD3.5 Large · полный',0,248,[360,130],0,ckpt_name='sd3.5_large_fp8_scaled.safetensors');p=g.text(c[1],'A teal wooden newsstand at night. A yellow lantern lights the awning. Rain falls into small puddles.');q=g.text(c[1],NEG,1,578,'Исключения',4);z=g.n('EmptySD3LatentImage','Латент SD3 · 16 каналов',0,534,[340,156],1,width=1024,height=1024,batch_size=1);s=g.sam(c,p,q,z,cfg=4.01,sched='sgm_uniform',steps=20);g.save(g.dec(s,c[2]),'sd35',3,302);return g

def trunk(g,mname,enc,vname,kind):
    m=g.n('UNETLoader','01   /   Диффузионная модель',0,244,[370,133],0,unet_name=mname,weight_dtype='default');
    if kind=='flux':c=g.n('DualCLIPLoader','CLIP-L и T5',0,465,[364,176],0,clip_name1='clip_l.safetensors',clip_name2=enc,type=kind,device='default')
    else:c=g.n('CLIPLoader','Энкодер · '+kind,0,466,[365,161],0,clip_name=enc,type=kind,device='default')
    v=g.n('VAELoader','VAE · согласованное семейство',0,773,[365,115],0,vae_name=vname);return m,c,v

def flux(schnell=False):
    name='schnell' if schnell else 'dev';g=Graph('04.08','FLUX.1 · '+name,'Два энкодера и AE нужны отдельно. У KSampler CFG 1. Guidance текстовой ветки и обычный CFG — разные величины. Это сравнение двух рецептов.','large','04.08-'+name)
    m,c,v=trunk(g,'flux1-'+name+'.safetensors','t5xxl_fp16.safetensors','ae.safetensors','flux');prompt='A small wooden newspaper kiosk in the rain at night. One amber lantern shines under a dark striped awning. The front window reflects wet blue pavement.'
    p=g.n('CLIPTextEncodeFlux','02   /   Две строки, guidance',1.14,250,[354,339],1,clip=c,clip_l=prompt,t5xxl=prompt,guidance=3.5);q=g.n('ConditioningZeroOut','Нулевое условие',1.14,703,[341,85],4,conditioning=p);z=g.n('EmptySD3LatentImage','Латент · 1024 × 1024',1.14,884,[346,158],1,width=1024,height=1024,batch_size=1);a=g.sam(m,p,q,z,2.25,382,steps=4 if schnell else 20,cfg=1.,sched='simple');g.save(g.dec(a,v,3.32,568),'flux1',4.38,325);return g

def klein(edit=False):
    g=Graph('04.09','Klein 4B Distilled · '+('правка' if edit else 'текст'),'Только совместимая связка FLUX.2. '+('Вместо запаса в №6 выберите свой PNG из 04.09-text. Сверьте обе связи ReferenceLatent.' if edit else 'Начните с нейтрального фона. Сверьте размер, 4 шага и CFG 1.'),'large','04.09-edit' if edit else '04.09-text')
    m,c,v=trunk(g,'flux-2-klein-4b.safetensors','qwen_3_4b.safetensors','flux2-vae.safetensors','flux2')
    p=g.text(c,lessons(True)['04.09']['examples'][int(edit)][1],1.1,251);q=g.n('ConditioningZeroOut','Обнулить исходное условие',1.1,572,[350,100],4,conditioning=p);col=2.21
    if edit:
        im=g.image('NP-product.png',0,1009,'Разрешённый вход');im=g.scale(im,1.1,1074,1024,1024);ref=g.enc(im,v,2.15,1018,'Референс → латент');p=g.n('ReferenceLatent','Референс · positive',2.2,308,[336,122],2,conditioning=p,latent=ref);q=g.n('ReferenceLatent','Референс · negative',2.2,639,[336,122],2,conditioning=q,latent=ref);col+=1.13
    z=g.n('EmptyFlux2LatentImage','Латент FLUX.2',col,879,[338,154],2,width=1024,height=1024,batch_size=1);sd=g.n('Flux2Scheduler','4 шага · размеры выхода',col,570,[331,157],2,steps=4,width=1024,height=1024);guide=g.n('CFGGuider','CFG 1',col,254,[331,150],3,model=m,positive=p,negative=q,cfg=1.);noise=g.n('RandomNoise','Seed · fixed',col+1.09,245,[329,112],3,noise_seed=SEED);sam=g.n('KSamplerSelect','Euler',col+1.09,459,[334,109],1,sampler_name='euler');a=g.n('SamplerCustomAdvanced','Собрать траекторию',col+2.17,469,[342,189],3,noise=noise,guider=guide,sampler=sam,sigmas=sd,latent_image=z);g.save(g.dec(a,v,col+3.26,591),'klein',col+4.35,390);return g

def zimage():
    g=Graph('04.12','Z-Image Turbo · 8 переходов','Только Turbo с проверенной карточкой. Для физически другой сборки не переносите автоматически shift, число шагов и профиль точности.','large');m,c,v=trunk(g,'z_image_turbo_bf16.safetensors','qwen_3_4b.safetensors','ae.safetensors','lumina2');m=g.n('ModelSamplingAuraFlow','Сдвиг · 3',1.1,240,[340,143],2,model=m,shift=3.,sampling='flow');p=g.text(c,'A small newspaper kiosk at sunset, wooden counter and a striped green awning, golden light.',1.1,490);q=g.n('ConditioningZeroOut','Нулевое условие',1.1,812,[345,84],4,conditioning=p);z=g.n('EmptySD3LatentImage','Латент · 1024 × 1024',1.1,1024,[332,163],1,width=1024,height=1024,batch_size=1);s=g.sam(m,p,q,z,2.22,420,steps=8,cfg=1.,sampler='res_multistep',sched='simple');g.save(g.dec(s,v,3.3,539),'turbo',4.38,397);return g

def wan():
    g=Graph('10.05','Wan 2.2 · TI2V 5B','Только 5B, свой VAE 2.2 и UMT5. Для режима T2V отсоедините стартовую картинку от Wan22ImageToVideoLatent. Не смешивайте с двухстадийной 14B.','large');m,c,v=trunk(g,'wan2.2_ti2v_5B_fp16.safetensors','umt5_xxl_fp8_e4m3fn_scaled.safetensors','wan2.2_vae.safetensors','wan');m=g.n('ModelSamplingSD3','Сдвиг · 8',1.13,251,[332,117],2,model=m,shift=8.);p=g.text(c,'A small wooden kiosk at night, rain runs down the glass, a warm lantern stays still. The camera is locked, one continuous shot. The roof and counter remain fixed.',1.12,483);q=g.text(c,'camera shake, jump cut, blurred, watermark',1.12,822,'Исключения',4);im=g.image('NP-kiosk.png',0,1032,'Старт · отключить для T2V');im=g.scale(im,1.13,1146,768,448,crop='center');z=g.n('Wan22ImageToVideoLatent','5B · 49 кадров',2.23,988,[345,225],2,vae=v,start_image=im,width=768,height=448,length=49,batch_size=1);s=g.sam(m,p,q,z,3.34,410,steps=20,cfg=5.,sampler='uni_pc',sched='simple');im=g.dec(s,v,4.41,502);video=create(g,im,x=5.48,y=439);savevid(g,video,'wan',6.5,367);return g

def foley():
    g=Graph('11.05','Stable Audio Open · только шум','Нужны согласованный чекпойнт и T5. Сначала снизьте громкость плеера. Здесь только запрос о дожде, без музыкального материала и речи.','large');ck=g.n('CheckpointLoaderSimple','Stable Audio Open 1.0',0,252,[355,122],0,ckpt_name='stable-audio-open-1.0.safetensors');enc=g.n('CLIPLoader','T5 · stable_audio',0,493,[361,160],0,clip_name='t5-base.safetensors',type='stable_audio',device='default');p=g.text(enc,'Steady soft rain heard from inside a closed wooden kiosk. Small irregular drops tap against a glass window. Quiet natural ambience, no voices, no melody, no music.',1.12,258);q=g.text(enc,'speech, music, voices, rhythm, distortion',1.12,597,'Исключения',4);z=g.n('EmptyLatentAudio','Длительность · 4 с',0,808,[355,132],1,seconds=4.,batch_size=1);a=g.sam(ck,p,q,z,2.22,428,steps=50,cfg=4.98,sampler='dpmpp_3m_sde_gpu',sched='exponential');s=g.n('VAEDecodeAudio','Декодировать эффект',3.31,521,[338,119],1,samples=a,vae=ck[2]);writewav(g,s,'rain',4.38,420,'Сохранить FLAC');return g

def train():
    g=Graph('05.10','Учебное обучение · ручной запуск','Внимание: Run запустит обучение и запись LoRA. Одна картинка и два шага служат лишь для проверки тракта. Используйте отдельную установку.','large');a=g.image('NP-product.png',0,254,'Один учебный пример');ck=g.ck(0,685);im=g.scale(a,1.1,304,512,512);enc=g.enc(im,ck[2],2.17,316,'VAE · один латент');cond=g.text(ck[1],'a red satchel with a curved handle and gold clasp on a plain light background',1.1,652,'Одна подпись');result=g.n('TrainLoraNode','Проба записи · не выпуск',3.27,245,[374,794],4,model=ck,latents=enc,positive=cond,batch_size=1,grad_accumulation_steps=1,steps=2,learning_rate=.0001,rank=4,optimizer='AdamW',loss_function='MSE',seed=271828,training_dtype='bf16',lora_dtype='bf16',quantized_backward=False,algorithm='LoRA',gradient_checkpointing=True,checkpoint_depth=1,offloading=False,existing_lora='[None]',bucket_mode=False,bypass_mode=False);g.n('SaveLoRA','Только учебная поправка',4.5,271,[358,127],4,lora=result,prefix='NightPost/training/transport-test',steps=result[2]);show(g,result[2],4.5,582,'Число шагов на выходе');return g

def recipes():
    yield first();yield refiner();yield sd3();yield flux();yield flux(True);yield klein();yield klein(True);yield zimage();yield wan();yield foley();yield train()