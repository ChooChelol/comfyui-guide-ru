"""Ракурсы одной учебной сумки. Загрузка, упрощение, текстура, орбита и отдельные нейросетевые шаблоны."""
from graphs import *
from motion import prefix,create,savevid
from masks import inv,mi,paint


def load(g,key='bag',advanced=False,x=0,y=265):
    v={'model_file':f'3d/NP-3d-{key}.glb','width':512,'height':512}
    if advanced:v['viewport_state']=''
    else:v.update({'upload 3d model':'upload3dmodel','upload extra resources':'uploadExtraResources','clear':'clear','image':''})
    return g.n('Load3DAdvanced' if advanced else 'Load3D','01   /   Поверните сумку' if key!='flap' else '01   /   Один клапан',x,y,[542,632],0,**v)


def components(g,key='bag'):
    a=load(g,key,True)
    return g.n('Get3DComponents','02   /   FILE_3D → MESH',1.53,315,[365,101],1,model_3d=a)


def camera(g,m,x=1.55,y=579,yaw=32,pitch=14,distance=2.12):
    return g.n('CreateCameraInfo','Общая камера · вокруг центра',x,y,[362,415],2,mesh=m,**{'mode':'orbit','mode.yaw':yaw,'mode.pitch':pitch,'mode.distance':distance,'target_x':0.,'target_y':0.,'target_z':0.,'roll':0.,'zoom':1.,'fov':35.,'camera_type':'perspective'})


def render(g,m,x,y,mode='solid',size=448,cam=None,label=None,**extra):
    if cam:extra['camera_info']=cam
    return g.n('RenderMesh',label or ('Рендер · '+mode),x,y,[362,247],1,mesh=m,mode=mode,width=size,height=size,background='#173442',**extra)


def save3d(g,mesh,x,y,part):
    return g.n('SaveGLB','Записать отдельный файл',x,y,[472,469],0,mesh=mesh,filename_prefix=prefix(g,part),image='')


def loadlesson():
    g=Graph('12.01','Поверните сумку в Load 3D','Положите NP-3d-bag.glb в input/3d. Дождитесь появления сумки. Нажмите Run в редакторе: он отправит три снимка текущей камеры на ваш локальный сервер. Не запускайте как статичный API.')
    a=load(g);b=mi(g,a[1],1.53,694,'Маска · проверьте полярность');g.save(a,'color',1.54,249,'A   /   Цвет');g.save(b,'mask',2.68,673,'B   /   Маска');g.save(a[3],'normal',2.68,251,'C   /   Нормали, не глубина');return g


def isolate():
    g=Graph('12.02','Одна поза · две проверки','Выход MASK из LoadImage равен 1 − alpha. Инвертируйте его ровно один раз. Сверьте просвет в ручке и кромку фурнитуры с лицевым видом.');a=g.image('NP-3d-front.png',0,269,'Фронт · RGBA');z=inv(g,a[1],1.04,450,'Белый предмет');b=g.n('EmptyImage','Матовый фон',0,727,[330,171],1,width=768,height=768,batch_size=1,color=0xF0EEE6);r=paint(g,b,a,z,2.1,291);c=mi(g,z,2.1,731);g.save(r,'cutout',3.27,243,'Фон для реконструкции');g.save(c,'foreground',3.27,677,'Проверьте ручку');return g


def reconstruct(multi=False):
    k='12.04' if multi else '12.03';g=Graph(k,'Hunyuan3D v2 · '+('четыре вида' if multi else 'один вид'),'Шаблон: выберите совместимый полный checkpoint с CLIP Vision и VAE. Оставьте наклонный вид только для проверки. Стоп перед Run без нужных весов.','large')
    name='hunyuan3d-dit-v2-mv_fp16.safetensors' if multi else 'hunyuan3d-dit-v2_fp16.safetensors';c=g.n('ImageOnlyCheckpointLoader','01   /   Hunyuan3D v2'+(' MV' if multi else ''),0,260,[391,146],0,ckpt_name=name);pos={}
    for i,(side,word) in enumerate([('front','front'),('left','left'),('back','back'),('side','right')][:4 if multi else 1]):
        a=g.image('NP-3d-'+side+'-matte.png',0,534+i*422,word+' · RGB');pos[word]=g.n('CLIPVisionEncode','02   /   '+word,1.14,636+i*422,[345,154],1,clip_vision=c[1],image=a,crop='none' if multi else 'center')
    m=g.n('ModelSamplingAuraFlow','Сдвиг · 1',1.17,261,[336,153],2,model=c,shift=1.,sampling='flow');p=g.n('Hunyuan3Dv2ConditioningMultiView' if multi else 'Hunyuan3Dv2Conditioning','03   /   Условия формы',2.27,667,[340,181],1,**(pos if multi else {'clip_vision_output':pos['front']}));z=g.n('EmptyLatentHunyuan3Dv2','Объёмный латент',2.28,305,[336,120],3,resolution=3072,batch_size=1);r=g.sam(m,p,p[1],z,3.38,455,steps=20,cfg=7.5 if multi else 8.);v=g.n('VAEDecodeHunyuan3D','04   /   LATENT → VOXEL',4.46,381,[352,168],2,vae=c[2],samples=r,num_chunks=8000,octree_resolution=256);mesh=g.n('VoxelToMesh','05   /   Изоповерхность',4.47,706,[352,151],1,voxel=v,algorithm='surface net',threshold=.6);save3d(g,mesh,5.63,419,'multiview' if multi else 'single');return g


def simplify():
    g=Graph('12.05','Геометрия · сравните при одной камере','Положите GLB в input/3d. Камера строится по исходнику и общая для обеих веток. Лимит 8 000 — цель. Узнайте фактическое число в сохранённом файле. Сохраняйте оригинал.');m=components(g);cam=camera(g,m);red=g.n('DecimateMesh','Упростить копию до 8 000',2.7,311,[353,138],3,mesh=m,target_face_count=8000,placement_mode='midpoint');a=render(g,m,3.87,281,'normal',cam=cam,label='A   /   Исходные нормали');b=render(g,red,3.87,741,'normal',cam=cam,label='B   /   Новые нормали');g.save(a,'A',5,263,'До · нормали');g.save(b,'B',5,688,'После · нормали');save3d(g,red,2.54,616,'reduced');return g


def uv():
    g=Graph('12.06','Шахматка и развёртка','Сверху карта поверхности клапана, справа сам вид. Для правки швов откройте исходный GLB в 3D-редакторе. Клетки на изгибах оценивайте после поворота камеры к участку.','base');a=load(g,'checker');g.save(a,'checker',1.61,384,'Клетки на поверхности');return g


def pbr():
    g=Graph('12.07','Клапан · заменяем базовый цвет','Здесь только один материал. Вручную назначаем контрольную шахматку. Это проверка UV без весов, не нейросетевая покраска. Верните рисунок из первого выхода и проверьте блик в просмотрщике.','base');m=components(g,'flap');a=g.n('MeshTextureToImage','Отделить исходную текстуру',2.64,257,[370,196],1,mesh=m);q=g.image('NP-3d-grid.png',1.53,626,'Новая карта base_color');r=g.n('ApplyTextureToMesh','Назначить карту на клапан',2.65,744,[358,220],3,mesh=m,base_color=q);g.save(a,'base',3.89,253,'Старый рисунок');save3d(g,r,3.89,711,'checked-flap');return g


def diagnose():
    g=Graph('12.08','Куда делись материалы','Сравните исходный вид и сетку после Get3DComponents. В этой версии сохраняется только первый набор материалов. Вид камеры и трансформация идут в RenderMesh от того же Load3D.','demo');a=load(g);m=g.n('Get3DComponents','Проверяем преобразование',1.54,745,[372,101],1,model_3d=a[6]);t=render(g,m,2.69,662,mode='auto',size=512,cam=a[4],model_3d_info=a[7]);g.save(a,'view',2.71,251,'A   /   Исходный просмотр');g.save(t,'merged',3.82,642,'B   /   После преобразования');return g


def rotate():
    g=Graph('12.09','Геометрия · 12 камер на полный оборот','Вместо генерации видео: свет в экранных координатах, исходный файл и радиус не меняются. 12 фаз при 6 fps. Маску и номер кадра не рисуем на самом предмете.');m=components(g);cam=camera(g,m,yaw=0,pitch=-18,distance=2.2);orbit=g.n('CreateCameraOrbit','360° без дублирования старта',2.74,603,[353,201],2,camera_info=cam,count=12,yaw=360.,pitch=0.,poles='none');im=render(g,m,3.91,525,'solid',320,orbit);vid=create(g,im,6.,None,5,497,'Собрать 12 фаз');savevid(g,vid,'clay',6.12,414);return g


def proof():
    g=Graph('12.10','Четыре вида · контактный лист','Используются контрольные ракурсы готовой сумки, а не результат Hunyuan. Подмените их рендерами своего GLB с той же камерой. Добавьте вид дна и исходную модель к выдаче.','answer');pieces=[]
    for i,(side,label) in enumerate([('front','Спереди'),('side','Справа'),('back','Сзади'),('left','Слева')]):
        a=g.image(f'NP-3d-{side}-matte.png',0,258+i*411,label);pieces.append(g.scale(a,1.1,318+i*411,384,384,'area'))
    upper=g.stitch(pieces[0],pieces[1],2.22,463);lower=g.stitch(pieces[2],pieces[3],2.22,1270);grid=g.stitch(upper,lower,3.36,711,'down');g.save(grid,'sheet',4.47,743);return g


def splat():
    g=Graph('12.11','TripoSplat · два разных VAE','Дополнительные веса. Белая маска выделяет предмет. Первый VAE кодирует условие, другой декодирует гауссианы. Здесь сохраняется вид и файл SPZ, не сетка.','large');z=g.image('NP-3d-angle.png',0,261,'Сумка · с прозрачностью');alpha=inv(g,z[1],1.09,527,'Предмет белый');u=g.n('TripoSplatPreprocessImage','Кадрировать по маске',2.15,375,[348,169],2,image=z,mask=alpha,erode_radius=1,size=1024)
    c=g.n('CLIPVisionLoader','DINOv3 · ViT-H',1.11,836,[370,125],0,clip_name='dino_v3_vit_h.safetensors');vae=g.n('VAELoader','01   /   VAE условия',1.11,1068,[364,120],1,vae_name='flux2-vae.safetensors');unet=g.n('UNETLoader','TripoSplat',2.17,1153,[359,150],0,unet_name='triposplat_fp16.safetensors',weight_dtype='default');cond=g.n('TripoSplatConditioning','Три входа сэмплера',3.27,594,[346,155],2,clip_vision=c,vae=vae,image=u);s=g.sam(unet,cond,cond[1],cond[2],4.37,571,seed=46,steps=20,cfg=3.,sampler='dpmpp_2m',sched='simple');decoder=g.n('VAELoader','02   /   VAE декодера',4.36,1030,[379,123],1,vae_name='triposplat_vae_decoder_fp16.safetensors');dec=g.n('VAEDecodeTripoSplat','SPLAT · облако гауссиан',5.49,693,[355,187],2,samples=s,vae=decoder,num_gaussians=262144,seed=SEED);v=g.n('RenderSplat','Проверить вид',6.59,322,[366,370],3,splat=dec,width=512,height=512,frames=1,splat_scale=1.,sharpen=2.,headlight_shading=0.,opacity_threshold=0.,render_style='color',background='#173442');g.save(v,'view',7.72,262);f=g.n('SplatToFile3D','Файл SPZ',6.59,961,[349,120],1,splat=dec,format='spz');save3d(g,f,7.73,756,'cloud');return g


def poster():
    g=Graph('16.06','Ракурс из 3D · плакат 1200 × 820','Проверка композиции без весов. В обеих парах тень и сумка — разные слои. Вариант B замените видом из своей сцены вместе с его маской и тенью.','demo');street=g.image('NP-3d-stall.png',0,267,'Фон · рисованный киоск')
    for side,offset in [('angle',0),('front',879)]:
        sh=g.image('NP-3d-contact-'+side+'.png',0,707+offset,'Пятно опоры · '+side);m=inv(g,sh[1],1.09,842+offset);ground=paint(g,street,sh,m,2.16,723+offset,'Тень на прилавке');src=g.image('NP-3d-display-'+side+'.png',1.12,333+offset,'Вид · '+side);keep=inv(g,src[1],2.17,501+offset);layer=paint(g,ground,src,keep,3.28,507+offset,'Сумка поверх тени');g.save(layer,side,4.4,365+offset,'Контроль · '+side)
    return g


def recipes():
    yield loadlesson();yield isolate();yield reconstruct();yield reconstruct(True);yield simplify();yield uv();yield pbr();yield diagnose();yield rotate();yield proof();yield splat();yield poster()