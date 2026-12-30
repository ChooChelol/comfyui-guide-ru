"""Self-contained one-stage LTX2.5 exercises. Architecture follows the installed LTX 2.5 template family.
These are heavy examples; don't enqueue in the regular lab run.
"""
from motion import *
LTX='ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors'
LTXT='gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors'
LTXA='ltx-2.5-audio-vae-bf16.safetensors'
LTXV='ltx-2.5-video-vae-bf16.safetensors'
STAGES='1.0, 0.99375, 0.9875, 0.98125, 0.975, 0.909375, 0.725, 0.421875, 0.0'
WRAP='Locked medium shot of a small paper parcel being placed on a wooden kiosk counter. A single soft thump at contact, light rain in the background. The box rests on the counter. No voices or music.'
RAIN='Small raindrops slide down the kiosk window. The awning, wooden frame and lantern remain fixed. Locked camera, continuous gentle rain, no cut. Quiet drops patter on the glass. No voices or music.'
ENDS='A single small brown box moves slowly downwards until its bottom touches the wooden counter. It stays there. The window and the roof stay fixed. A soft knock at contact. No music, no dialogue.'

def ltx(key,mode='t2v',context=False):
    info={'t2v':('Текст → план со звуком','Буквальный запрос, без помощника. Одна стадия, 49 кадров, 24 fps. Проверьте два VAE и общий латент.'),'i2v':('Стартовый кадр → дождь','Квадратный старт обрезается по центру. Сверьте опору до запуска, затем проверьте, остались ли линии крыши на месте.'),'flf':('Опоры 0 и −1','Обе опоры взяты из аниматика с подписями. Проследите два LTXVAddGuide и LTXVCropGuides. Для чистового плана возьмите свои кадры без цифр.')}
    kind,desc=info[mode];id=key[:5];g=Graph(id,'LTX 2.5 · '+kind,'Тяжёлая модель. '+desc,'large',filename=key)
    width,height=640,384;length=49;fps=24.
    m=g.n('UNETLoader','01   /   LTX 2.5 · distilled 22B',0,252,[369,126],0,unet_name=LTX,weight_dtype='default')
    clip=g.n('CLIPLoader','Gemma с проекцией · ltxv',0,474,[374,152],0,clip_name=LTXT,type='ltxv',device='default')
    vv=g.n('VAELoader','VAE для изображения',0,781,[361,97],0,vae_name=LTXV);av=g.n('VAELoader','VAE для звука',0,1136,[361,97],0,vae_name=LTXA)
    p=g.text(clip,{'t2v':WRAP,'i2v':RAIN,'flf':ENDS}[mode],1.1,241,'02   /   Один план · текст',sz=[366,236]);q=g.text(clip,'',1.1,564,'Пустая отрицательная строка',4,sz=[366,165]);cond=g.n('LTXVConditioning','Условия · 24 fps',2.2,286,[340,148],1,positive=p,negative=q,frame_rate=fps);pos=cond;neg=cond[1]
    z=g.n('EmptyLTXVLatentVideo','Видеоряд · N = 49',1.1,820,[339,200],1,width=width,height=height,length=length,batch_size=1)
    a=g.n('LTXVEmptyLatentAudio','Аудиоряд · N = 49',1.1,1127,[339,176],1,frames_number=length,frame_rate=fps,batch_size=1,audio_vae=av)
    col=2.2
    if mode=='i2v':
        x=g.image('NP-kiosk.png',0,1363,'Киоск · квадрат');h=g.scale(x,1.1,1409,width,height,crop='center',title='Кроп до пропорций кадра');h=g.n('LTXVPreprocess','Подготовить изображение',2.2,1280,[326,117],2,image=h,img_compression=18)
        z=g.n('LTXVImgToVideoInplace','Условие первого кадра',2.2,788,[330,186],3,vae=vv,image=h,latent=z,strength=.7,bypass=False);col=3.25
    if mode=='flf':
        for i,k in enumerate([0,24]):
            v=g.image(f'NP-shot{k:02}.png',0,1348+i*415,'Опора '+('A · верх','B · низ')[i]);f=g.n('LTXVPreprocess','Подготовка '+('A','B')[i],1.1,1424+i*416,[337,125],2,image=v,img_compression=18)
            b=g.n('LTXVAddGuide','Опора '+('A   /   0','B   /   −1')[i],2.2+1.05*i,689+233*i,[338,274],2,positive=pos,negative=neg,vae=vv,latent=z,image=f,frame_idx=(0,-1)[i],strength=.7)
            pos=b;neg=b[1];z=b[2]
        col=4.3
    both=g.n('LTXVConcatAVLatent','03   /   Общий латент',col,1013,[333,115],2,video_latent=z,audio_latent=a)
    x=col+1.05;guide=g.n('LTXVDualCFGGuider','Distilled · 1 и 1',x,249,[337,207],3,model=m,positive=pos,negative=neg,video_cfg=1.,audio_cfg=1.)
    noise=g.n('RandomNoise','Seed · fixed',x,539,[339,108],2,noise_seed=SEED)
    if mode=='flf':sampler=g.n('SamplerEulerAncestral','Euler Ancestral · eta 0',x,745,[329,130],3,eta=0.,s_noise=1.)
    else:sampler=g.n('KSamplerSelect','Метод решения',x,739,[329,94],3,sampler_name='euler_ancestral')
    sched=g.n('ManualSigmas','8 переходов · до нуля',x,979,[347,185],1,sigmas=STAGES)
    sam=g.n('SamplerCustomAdvanced','04   /   Сэмплинг A + V',x+1.05,450,[344,176],3,noise=noise,guider=guide,sampler=sampler,sigmas=sched,latent_image=both)
    separate=g.n('LTXVSeparateAVLatent','05   /   Разбор по ролям',x+2.10,484,[347,120],3,av_latent=sam[1]);vid=separate
    if mode=='flf':vid=g.n('LTXVCropGuides','Убрать служебные опоры',x+2.1,252,[342,152],2,positive=pos,negative=neg,latent=vid)[2]
    image=g.n('VAEDecodeTiled','06   /   Декодер видео',x+3.16,348,[340,209],1,samples=vid,vae=vv,tile_size=512,overlap=64,temporal_size=64,temporal_overlap=16)
    sound=g.n('LTXVAudioVAEDecode','06   /   Декодер звука',x+3.16,773,[340,118],1,samples=separate[1],audio_vae=av)
    v=create(g,image,fps,sound,x+4.22,455,'07   /   Обе дорожки');savevid(g,v,mode,x+5.25,382,'08   /   Запись клипа');return g

def recipes():
    yield ltx('10.06');yield ltx('10.08-ltx','i2v');yield ltx('10.09','flf')
