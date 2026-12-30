"""Runnable practice for edge maps, upscaling, controlled re-sampling, and iconography."""
from graphs import *
from masks import *
from foundation import *

def canny(g,a,x,y,lo,hi):return g.n('Canny',f'Canny · {lo} / {hi}',x,y,[335,140],2,image=a,low_threshold=lo,high_threshold=hi)
def scale_by(g,v,x,y,method='lanczos',amt=2.):return g.n('ImageScaleBy',f'{method} × {amt:g}',x,y,[335,131],1,image=v,upscale_method=method,scale_by=amt)
def blend(g,a,b,x,y,title='Наложение',factor=.59,mode='screen'):return g.n('ImageBlend',title,x,y,[333,151],2,image1=a,image2=b,blend_factor=factor,blend_mode=mode)

def control():
    g=Graph('07.01','Порог Canny · две пары','Сравните линию навеса и дождь. Обе карты созданы штатной нодой Canny без модели ControlNet.');a=g.image();u=canny(g,a,1,243,.15,.35);v=canny(g,a,1,624,.4,.8);g.save(u,'low',2.13,237,'A · больше контуров',[357,298]);g.save(v,'high',2.13,625,'B · выше пороги',[357,298]);yield g
    g=Graph('07.02','Подготовить контрольную карту','Здесь только получение карты. Для самой генерации добавьте парные веса и ControlNetApplyAdvanced согласно шагам. Не подавайте карту в латент.','base');a=g.image();m=canny(g,a,1,327,.22,.52);g.save(m,'canny',2.12,236,'Вход для Apply · Canny');yield g
    g=Graph('07.04','Проверка направления глубины','NP-depth-study.png — условный рисунок, не измеритель глубины. Определите, у какого файла ближние поверхности светлее. Подберите контроль отдельно.','base');a=g.image('NP-depth-study.png');b=g.n('ImageInvert','Обратная конвенция',1,456,[322,81],2,image=a);g.save(a,'near-light',2.1,241,'Ближе = светлее',[343,226]);g.save(b,'near-dark',2.1,576,'Ближе = темнее',[343,228]);yield g
    for id,title,one,two in [('07.05','Репетиция позы','NP-depth-study.png','NP-pose-study.png'),('07.08','Глубина и поза · геометрия','NP-depth-study.png','NP-pose-study.png'),('07.13','Сверка контрольных карт','NP-depth-study.png','NP-pose-study.png')]:
        g=Graph(id,title,'Только проверка совмещения двух схем до генерации. Не передавайте смесь в ControlNet: каждый контроль получает свою карту и соответствующие веса.','base');a=g.image(one,0,229,'Глубина · рисунок',[338,300]);b=g.image(two,0,631,'Опорные точки',[338,297]);v=blend(g,a,b,1.19,412,'Ориентиры на сцене',.92);g.save(v,'plan',2.25,369,'Не карта для ControlNet');yield g
    g=Graph('07.07','Два направления одного эскиза','Это контроль полярности, не детектор Lineart. Сверьте полярность и образец обучения каждой выбранной модели.','base');a=g.image('NP-scribble.png',0,243,'Белый штрих',[333,311]);b=g.image('NP-lineart.png',0,643,'Чёрный штрих',[333,318]);u=g.stitch(a,b,1,364);g.save(u,'direction',2.15,302,'Обе конвенции',[397,273]);yield g
    g=Graph('07.10','Предмет против фрагмента','Вырежьте участок фактуры без застёжки. Эта схема готовит второй референс; применение IP-Adapter описано в шагах.','base');a=g.image('NP-product.png');b=crop(g,a,1,292,191,416,128,128);g.save(b,'texture',2,259,'Фрагмент для сравнения');yield g
    g=Graph('07.11','Две взаимно обратные зоны','Сверьте направления до подключения регионального адаптера. На финальном кадре нарисуйте зоны в его координатах.','base');m=mask(g,'NP-left.png',0,247,'Белое слева');i=inv(g,m,0,698);a=mi(g,m,1,288);b=mi(g,i,1,715);g.save(a,'left',2,236,'Зона A',[350,286]);g.save(b,'right',2,643,'Зона B',[350,286]);yield g
    g=Graph('07.12','Сопоставить контур и исходник','Здесь только проверка координат. Переключите во второй ветке готовую карту вместо выхода Canny и найдите первый двойной контур.','base');a=g.image();m=canny(g,a,1,235,.2,.4);v=blend(g,a,m,1,525);g.save(v,'overlay',2.14,272,'Проверка края');yield g

def hires(id,title,desc,kind='focus'):
    g=Graph(id,title,desc,kind);c=g.ck();p=g.text(c[1]);q=g.text(c[1],NEG,1,534,'Негатив',4,[353,142]);l=g.latent();s=g.sam(c,p,q,l);v=g.dec(s,c[2]);g.save(v,'A-original',2,824,'A · база',[342,232]);b=g.scale(v,3,242,1024,1024);g.save(b,'B-lanczos',3,536,'B · без новой генерации',[337,251]);z=g.enc(b,c[2],3,904,'Второе кодирование');z=g.sam(c,p,q,z,4,284,'Второй проход',steps=14,denoise=.28);m=g.dec(z,c[2],4,709);g.save(m,'C-hires',5,312,'C · с перерисовкой');return g

def upscales():
    g=Graph('08.01','Шов и пряжка · контрольное окно','Сохраните вырезку без изменения размера. Сверьте слово МАЯК, замок и стежки. Начало 192, 380.');a=g.image('NP-label.png');u=crop(g,a,1,282,192,380,384,256);g.save(u,'detail',2.16,279,'384 × 256 · эталон');yield g
    g=Graph('08.02','Три алгоритма · одно увеличение','Сравните букву Я, рамку и шов. Замените NP-detail.png на NP-pixel.png, смените множитель во всех ветках.');a=g.image('NP-detail.png');
    for i,method in enumerate(('nearest-exact','bicubic','lanczos')):
        y=248+298*i;b=scale_by(g,a,1,y,method);g.save(b,method,2.1,y,method,[359,214])
    yield g
    g=Graph('08.03','Апскейлер против Lanczos','Контрольный фрагмент 384 × 256. Проверьте согласованность весов, 4× и фактическую геометрию обеих версий. Не считайте новый штрих подлинным.');a=g.image('NP-detail.png');m=g.n('UpscaleModelLoader','Отдельные веса 4×',0,686,[349,100],2,model_name='4x-UltraSharp.pth');b=g.n('ImageUpscaleWithModel','Изображение и модель',1,592,[356,96],1,upscale_model=m,image=a);up=scale_by(g,a,1,242,'lanczos',4.);g.save(up,'A-lanczos',2.09,242,'A · ресайз',[383,281]);g.save(b,'B-model',2.09,629,'B · модель',[383,281]);yield g
    g=Graph('08.04','Увеличить IMAGE или LATENT','Две версии 1024 × 1024 после одного входа. На маленькой карте выполняйте по одному выходу. Сравните контур крыши.');a=g.image();c=g.ck(y=701);px=g.scale(a,1,241,1024,1024);e=g.enc(px,c[2],1,476);s=g.enc(a,c[2],1,681);lz=g.n('LatentUpscale','B · масштаб в латенте',1,929,[336,173],2,samples=s,upscale_method='bicubic',width=1024,height=1024,crop='disabled');p=g.text(c[1],POS,2,248);q=g.text(c[1],NEG,2,604,'Негатив',4,[346,144]);
    for i,z in enumerate([e,lz]):
        tag=('A','B')[i];yy=249+i*475;s=g.sam(c,p,q,z,3,yy,tag+' · умеренный проход',steps=16,denoise=.30);v=g.dec(s,c[2],4,yy);g.save(v,tag,4,yy+167,tag+' · 1024',[338,237]);
    yield g
    yield hires('08.05','Hi-Res · два этапа','Сначала базовая сцена. После неё фиксируйте обычное увеличение и короткий проход с denoise 0.28. Выходы A, B и C.')
    g=Graph('08.06','Один LATENT · два варианта VAE','Слева вся модель не делится. Меняется только способ декодирования. Сравните PNG и область неба на стыках.');c=g.ck();l=g.latent();p=g.text(c[1]);q=g.text(c[1],NEG,1,542,'Негатив',4,[350,149]);z=g.sam(c,p,q,l);v1=g.dec(z,c[2],3,248,'A · целиком');v2=g.dec(z,c[2],3,647,'B · VAEDecodeTiled',True);g.save(v1,'full',4,243,'Весь латент',[340,302]);g.save(v2,'tiled',4,654,'По плиткам',[340,302]);yield g
    yield patchwork('08.08',True)
    g=Graph('08.10','Контроль ручной области','Наложите маску на область лица и сравните с рамками детектора отдельно. Ручная карта не является автоматической детекцией.','base');a=g.image('NP-mira.png');m=mask(g,'NP-face.png',0,673);b=fill(g,1,253,832,832,0xF5CF64,'Контрастная заливка');overlay=paint(g,a,b,m,1,592);c=blend(g,a,overlay,2,325,'Показать исходное лицо',.45,'normal');g.save(c,'manual',3,313,'Граница коррекции');yield g
    g=Graph('08.11','Три независимых фильтра','Один вход, без второго прохода через модель. Оцените отдельно светлую кайму, полутона и синтетическое зерно.');a=g.image('NP-mira.png');f=g.n('ImageSharpen','A · резкость',1,245,[342,154],2,image=a,sharpen_radius=1,sigma=1.,alpha=.35);b=g.n('AdjustBrightness','B · яркость',1,574,[349,106],2,images=a,factor=1.05);ng=g.n('ImageAddNoise','C · зерно',1,869,[339,154],2,image=a,seed=SEED,strength=.012);
    for i,v in enumerate([f,b,ng]):g.save(v,'ABC'[i],2.14,241+i*317,'ABC'[i]+' · отдельно',[347,234]);
    yield g
    yield hires('08.12','Найдите первое отличие','Сохраните этапы A, B, C по отдельности. Если дефект есть до второго сэмплирования, регулировка второй стадии не устраняет причину.','base')
    g=Graph('08.13','Мастер и экранная копия','База без нейросети: два формата одной карточки. Сравните с перерисовкой только после проверки букв.','base');a=g.image('NP-label.png');v=scale_by(g,a,1,283,'lanczos',2.);s=g.scale(v,1,629,416,416);g.save(v,'master',2.23,253,'Мастер 1664',[359,274]);g.save(s,'screen',2.23,639,'Экран 416',[359,269]);yield g
    g=Graph('08.14','Синий значок · луна','Проверяйте иконку на 48 × 48. Увеличенные 8× копии — только для осмотра структуры пикселей.');a=g.image('NP-moon.png');u=g.scale(a,0,723,48,48);
    for k,d in enumerate(['none','floyd-steinberg']):
        yy=258+k*428;q=g.n('ImageQuantize','Палитра · '+d,1,yy,[341,126],2,image=u,colors=8,dither=d);z=scale_by(g,q,2,yy,'nearest-exact',8.);g.save(q,d+'-48',1,yy+185,'48 × 48',[328,168]);g.save(z,d+'-384',3,yy,'Увеличено для анализа',[341,302])
    yield g

def recipes():yield from control();yield from upscales()
