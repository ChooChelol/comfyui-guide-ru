"""Additional installations-dependent graphs. Never submit to verify a missing-model diagnostic."""
from motion import *
from masks import repair
from specialists import trunk

def specialty():
    g=repair('06.09','Вместо указанного имени выберите свой специализированный полный SDXL Inpaint. Обычный четырёхканальный SDXL сюда не подставляйте.','SDXL · InpaintModelConditioning',how='special',kind='large',strength=.96,ckpt='my-sdxl-inpaint.safetensors')
    g.nodes[2]['title']='SDXL-inpaint · замените файл'
    # Authored input contract, not the general-purpose checkpoint used elsewhere.
    return g

def control():
    g=Graph('07.03','Одна карта · один ControlNet','Нужны веса Canny для SDXL. Карта как в 07.02. Сравнивайте при одном тексте и seed. Обе ветки условий идут через Apply.','large')
    z=g.latent(x=0,y=1231);c=g.ck(0,249);a=g.image('NP-kiosk.png',0,493);ctl=g.n('ControlNetLoader','Canny · веса именно для SDXL',0,937,[361,116],0,control_net_name='diffusers_xl_canny_full.safetensors')
    p=g.text(c[1],'a single newspaper kiosk on a snowy street, snow on the roof, warm lantern, blue dusk, illustration',1.1,247);q=g.text(c[1],NEG,1.1,574,'Негатив',4)
    e=g.n('Canny','Карта краёв',1.1,913,[337,141],1,image=a,low_threshold=.22,high_threshold=.52)
    k=g.n('ControlNetApplyAdvanced','Интервал и сила',2.24,481,[374,278],2,positive=p,negative=q,control_net=ctl,image=e,strength=.65,start_percent=0.,end_percent=1.,vae=c[2]);u=g.sam(c,k,k[1],z,3.38,467);v=g.dec(u,c[2],4.45,486);g.save(v,'controlled',5.51,386);return g

def sam():
    g=Graph('10.19','Трекинг с SAM3 · все фазы','Нужны совместимые веса. Начальная маска выровнена по первому кадру NP-track. Сверьте индекс объекта: пустое поле объединяет маски.','large','10.19-sam');v=movie(g,'track');im=split(g,v,1,265);m=g.n('LoadImageMask','Стартовая маска',0,658,[336,283],2,image='NP-target.png',channel='red');c=g.n('CheckpointLoaderSimple','Только SAM3 · не SDXL',1,678,[355,118],0,ckpt_name='sam3.1_multiplex_fp16.safetensors');t=g.n('SAM3_VideoTrack','Трекинг',2.13,357,[361,231],3,images=im,model=c,detection_threshold=.5,max_objects=4,detect_interval=1,initial_mask=m);r=g.n('SAM3_TrackToMask','Сверьте индексы объектов',3.24,410,[342,152],1,track_data=t,object_indices='');e=g.n('MaskToImage','Кадры маски',4.31,431,[330,95],1,mask=r);g.prev(e,5.4,322,'Серия масок');return g

def interpolate():
    g=Graph('10.13','Модельная вставка · один план','Потребуется локальная совместимая модель интерполяции. Для честной пары те же кадры 22–24. Замените имя файла на своё, сравните индексы 1 и 3.','large','10.13-model');v=split(g,movie(g));z=frame(g,v,22,2,281,3);m=g.n('FrameInterpolationModelLoader','Проверенное семейство RIFE',2,640,[353,115],0,model_name='rife49.pth');out=g.n('FrameInterpolate','Множитель 2',3.11,398,[344,168],2,interp_model=m,images=z,multiplier=2);g.save(out,'interp',4.23,282,'Ожидаем 5 кадров');return g

def speaking():
    g=Graph('11.08','Wan 2.2 S2V · путь звука','До запуска замените тестовый стук двухсекундной собственной речью. Синхронизацию губ оценивайте только по голосу. Не используйте чужое лицо.','large');m,c,v=trunk(g,'wan2.2_s2v_14B_fp8_scaled.safetensors','umt5_xxl_fp8_e4m3fn_scaled.safetensors','wan_2.1_vae.safetensors','wan');s=g.n('ModelSamplingSD3','Сдвиг 8',1.1,246,[337,114],2,model=m,shift=8.);p=g.text(c,'A close shot of an adult illustrated courier in round glasses speaking calmly, fixed camera.',1.11,444);q=g.text(c,'camera shake, jump cut, blurred, watermark',1.11,773,'Негатив',4);im=g.image('NP-portrait.png',0,993,'Свой рисунок · Мира');au=sound(g,'sync',0,1416,'Заменить на свой голос');ac=g.n('AudioEncoderLoader','Аудиоэнкодер из шаблона',1.12,1154,[361,101],1,audio_encoder_name='wav2vec2_large_english_fp16.safetensors');enc=g.n('AudioEncoderEncode','Условие движения',2.27,1193,[345,154],2,audio_encoder=ac,audio=au);z=g.n('WanSoundImageToVideo','S2V · один отрезок',3.37,674,[361,298],3,positive=p,negative=q,vae=v,width=512,height=512,length=33,batch_size=1,audio_encoder_output=enc,ref_image=im);step=g.sam(s,z,z[1],z[2],4.45,584,steps=10,cfg=6.,sampler='uni_pc',sched='simple');d=g.dec(step,v,5.51,577);frames=frame(g,d,0,6.56,530,32);f=create(g,frames,16.,au,7.63,526,'Возврат исходного звука');savevid(g,f,'voice',8.7,461);return g

def recipes():
    yield specialty();yield control();yield sam();yield interpolate();yield speaking()