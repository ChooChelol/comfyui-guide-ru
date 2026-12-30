"""Image editing tracks. All mask fixtures are produced inside this workshop."""
from graphs import *
from foundation import i2i

def mask(g,file,x,y,title='Маска · red'):
    return g.n('LoadImageMask',title,x,y,[334,240],3,image=file,channel='red')
def mi(g,m,x,y,title='Маска как пиксели'):return g.n('MaskToImage',title,x,y,[327,78],3,mask=m)
def im(g,v,x,y,title='Красный канал'):return g.n('ImageToMask',title,x,y,[329,93],3,image=v,channel='red')
def inv(g,m,x,y,title='Поменять полярность'):return g.n('InvertMask',title,x,y,[320,77],3,mask=m)
def paint(g,base,src,m,col,row,title='Вклейка · IMAGE',x=0,y=0):
    fields=dict(destination=base,source=src,x=x,y=y,resize_source=False)
    if m is not None:fields['mask']=m
    return g.n('ImageCompositeMasked',title,col,row,[342,189],2,**fields)
def mix(g,l,m,x,y,mode,title):return g.n('MaskComposite',title,x,y,[340,165],3,destination=l,source=m,x=0,y=0,operation=mode)
def fill(g,x,y,w,h,rgb,title):return g.n('EmptyImage',title,x,y,[335,160],1,width=w,height=h,batch_size=1,color=rgb)
def crop(g,src,x,y,xx,yy,w,h,title='Фрагмент · ImageCrop'):return g.n('ImageCrop',title,x,y,[338,178],1,image=src,width=w,height=h,x=xx,y=yy)
def cutmask(g,src,x,y,xx,yy,w,h):return g.n('CropMask','То же окно · CropMask',x,y,[334,175],3,mask=src,width=w,height=h,x=xx,y=yy)
def blur(g,a,x,y,r=9,s=3.):return g.n('ImageBlur','Мягкая кромка',x,y,[335,116],1,image=a,blur_radius=r,sigma=s)

def resize(id='06.01'):
    g=Graph(id,'Вписать 960 × 640 в квадрат','Вход NP-chart.png. Сохраните все три варианта. Смотрите на круг и полосы справа. Поля вернут недостающие 128 пикселей с каждого края.');a=g.image('NP-chart.png');
    for i,(tag,h,mode,title) in enumerate([('A',768,'disabled','A · растянуть'),('B',768,'center','B · обрезать'),('C',512,'disabled','C · сохранить форму')]):
        y=248+i*315;resize=g.scale(a,1,y,768,h,'lanczos',mode,title)
        if tag=='C':
            mat=fill(g,0,697,768,768,0x183D43,'Фон 768 × 768');resize=paint(g,mat,resize,None,2,861,'Поля · y = 128',y=128)
        g.save(resize,tag,3 if tag=='C' else 2,y,title,[348,234]);
    return g

def channels():
    g=Graph('06.03','Маска прозрачности и красный канал','Для NP-alpha.png выход MASK белый снаружи. В NP-window.png белое пятно внутри. Сравните B и C: после одной инверсии ожидаем совпадение.');a=g.image('NP-alpha.png',0,259,'PNG c альфа-каналом');m=mask(g,'NP-window.png',0,702);b=inv(g,a[1],1,794);r=mi(g,a[1],1,283);s=mi(g,m,1,572);t=mi(g,b,1,955)
    for i,(x,name) in enumerate([(r,'A-alpha'),(s,'B-red'),(t,'C-invert')]):g.save(x,name,2.1,247+i*310,name,[353,231])
    return g

def maskeditor():
    g=Graph('06.04','Ручная разметка тела сумки','Нарисуйте маску в Load Image. Сверьте своё выделение с ручным примером NP-satchel.png. В своей копии убедитесь, что не задели пальцы.','base');a=g.image('NP-mira.png',0,241,'Здесь откройте Mask Editor');m=mask(g,'NP-satchel.png',0,683,'Уже размеченный корпус');r=mi(g,a[1],1,242,'Ваша маска');g.prev(r,2,252,'A · после Mask Editor',[331,232]);b=fill(g,1,385,832,832,0x21D8DD,'Контраст для проверки');a1=paint(g,a,b,a[1],1,656,'Ваша разметка');a2=paint(g,a,b,m,1,937,'Учебный пример');g.save(a1,'my-mask-view',2,573,'B · ваш участок',[331,237]);g.save(a2,'example',2,905,'C · сверка',[331,246]);return g

def margins():
    g=Graph('06.05','Уменьшить, увеличить, смягчить','Сравните три кадра от одной маски NP-satchel.png. GrowMask меняет охват. Размытие выполнено через RGB вокруг самой сумки.');a=mask(g,'NP-satchel.png',0,275)
    for i,(amt,title) in enumerate([(-6,'Узкая'),(6,'Широкая')]):
        y=246+i*314;z=g.n('GrowMask',title+' · '+str(amt),1,y,[336,123],2,mask=a,expand=amt,tapered_corners=True);s=mi(g,z,2,y+22);g.save(s,'grow-'+str(amt),3,y,title,[316,227]);
    b=mi(g,a,0,628);bs=blur(g,b,1,797);m=im(g,bs,2,800);soft=mi(g,m,2,986);g.save(soft,'soft',3,885,'Переход по контуру',[323,260]);return g

def overlay(id,desc,title,kind='focus'):
    g=Graph(id,title,desc,kind);a=g.image('NP-mira.png',0,243,'Фон · оригинал');b=g.image('NP-fabric.png',0,674,'Вставка · материал',[329,251]);m=mask(g,'NP-satchel.png',1,304);d=paint(g,a,b,m,2,253,'Сохранить фон');g.save(d,'final',3,249,'Финал PNG');ms=mi(g,m,1,658);g.prev(ms,2,617,'Выбранная область',[326,250]);return g

def repair(id,desc,title,file='NP-satchel.png',text='matte blue denim courier satchel, fabric texture, brass button, strap, dramatic night lighting, anime illustration',how='noise',strength=.72,kind='focus',subject='NP-mira.png',ckpt=CK,filename=None):
    g=Graph(id,title,desc,kind,filename);a=g.image(subject);m=mask(g,file,0,696);c=g.ck(1,240,ckpt);p=g.text(c[1],text,1,480,'Что на новом участке',1,[350,166]);q=g.text(c[1],NOMIRA,1,735,'Негатив',4,[353,123]);model=c
    if how=='diff':model=g.n('DifferentialDiffusion','Изменяемая сила',2,244,[338,110],3,model=c,strength=1.)
    for k,path in enumerate(['noise','clear'] if how=='both' else [how]):
        y=246+486*k
        if path=='special':
            ins=g.n('InpaintModelConditioning','Условия inpaint',2,y,[358,220],2,positive=p,negative=q,vae=c[2],pixels=a,mask=m,noise_mask=True);p,q,z=ins,ins[1],ins[2]
        elif path=='clear':z=g.n('VAEEncodeForInpaint','Очистить · рост 0',2,y,[335,153],2,pixels=a,vae=c[2],mask=m,grow_mask_by=0)
        elif path=='pixel':z=g.enc(a,c[2],2,y,'Весь кадр · без маски шума')
        else:
            y0=y+(193 if path=='diff' else 0);e=g.enc(a,c[2],2,y0);z=g.n('SetLatentNoiseMask','Маска шума',2,y0+182,[333,99],2,samples=e,mask=m)
        s=g.sam(model,p,q,z,3,y,'A · с маской' if how=='both' and not k else 'B · с очисткой' if k else 'Сэмплер · локально',denoise=strength);v=g.dec(s,c[2],4,y+12,'VAE · сырой результат');g.save(v,('B-clear' if k else 'A-noise') if how=='both' else 'raw',4,y+167,'До композита',[335,247]);
    if how!='both':
        final=paint(g,a,v,m,3,736,'Пиксельный композит');label={'diff':'B + композит · не C','pixel':'C · только пиксельная маска','noise':'A + композит'}.get(how) if id=='06.17' else None
        g.save(final,'final',4,781,label or 'После возврата фона',[332,251]);
    if how=='pixel':
        next(n for n in g.nodes if n['type']=='KSampler')['title']='Весь кадр · Img2Img'
    return g

def patchwork(id='06.10',face=False):
    g=Graph(id,'Подготовка области лица' if face else 'Значок · точная обратная вклейка','Сверьте локальные координаты с NP-mira.png. Сначала просмотрите исходное окно. Уменьшите результат до размеров вырезки и вклейте через исходную маску.')
    x,y,d=(304,48,256) if face else (376,232,192);a=g.image('NP-mira.png');m=mask(g,'NP-face.png' if face else 'NP-pin.png',0,711);c=g.ck(2,238);cut=crop(g,a,1,253,x,y,d,d);mm=cutmask(g,m,1,535,x,y,d,d);g.prev(cut,1,794,'Контекст без увеличения',[336,189]);b=g.scale(cut,2,464,768,768,title='Увеличить изображение');r=mi(g,mm,2,742);r=g.scale(r,2,912,768,768,'nearest-exact',title='Маска без полутонов');tm=im(g,r,3,795);z=g.n('VAEEncodeForInpaint','Скрыть область',3,249,[340,143],2,pixels=b,vae=c[2],mask=tm,grow_mask_by=0);p=g.text(c[1],'adult woman with short black bob and round metal glasses, natural eyes, detailed anime illustration' if face else 'single small round brass button on yellow waterproof fabric, warm glint, ink drawing, anime illustration',3,487,'Уточнение',1,[344,174]);q=g.text(c[1],NOMIRA,3,984,'Негатив',4,[335,119]);s=g.sam(c,p,q,z,4,255,denoise=.82 if face else 1);v=g.dec(s,c[2],4,649);mini=g.scale(v,4,815,d,d,title='Вернуть размер');f=paint(g,a,mini,mm,5,353,'Обратно по x, y',x,y);g.save(f,'final',5,668,'Исправленный участок',[350,337]);return g

def extend():
    g=Graph('06.11','Расширить холст по бокам','Слева и справа добавьте по 192 px. Сравните raw и final. В финале чистый центр возвращён на x = 192.');a=g.image();c=g.ck(y=697);pad=g.n('ImagePadForOutpaint','Поля + переход',1,249,[352,201],2,image=a,left=192,top=0,right=192,bottom=0,feathering=32);p=g.text(c[1],'continuation of a rainy blue street, wet pavement, golden light reflections, dark wood, far buildings, blue night sky, anime scenery',1,537,'Продолжить улицу',1,[350,160]);q=g.text(c[1],NEG+', second kiosk',1,775,'Негатив',4,[350,121]);z=g.n('VAEEncodeForInpaint','Заполнить края',2,251,[333,147],2,pixels=pad,vae=c[2],mask=pad[1],grow_mask_by=0);s=g.sam(c,p,q,z,2,504);v=g.dec(s,c[2],3,274);g.save(v,'raw',3,464,'Из декодера',[333,246]);f=paint(g,v,a,None,4,313,'Вернуть исходный центр',192,0);g.save(f,'final',4,583,'1216 × 832',[333,267]);return g

def alpha():
    g=Graph('06.12','Сохранить RGBA · без сегментации','Здесь уже есть маска NP-bag-shape.png. Проверьте угол и клапан в PNG после экспорта. Автоматическую сегментацию выполняйте по уроку отдельно.','base');a=g.image('NP-product.png');m=mask(g,'NP-bag-shape.png',0,669,'Белый предмет');zero=inv(g,m,1,487,'Белое = прозрачно');r=g.n('JoinImageWithAlpha','Добавить альфу',1,715,[344,114],2,image=a,alpha=zero);g.save(r,'cutout',2.24,283,'PNG с альфа-каналом',[392,399]);return g

def layers():
    g=Graph('06.13','Киоск · тень · сумка · прилавок','Переставьте только последние два слоя. Сравните нижний край сумки. Маска из альфы инвертирована для вклейки.');bg=g.image();sh=mask(g,'NP-shadow.png',0,676,'Тень');dark=fill(g,1,250,832,832,0x121414,'Цвет тени');under=paint(g,bg,dark,sh,1,524,'Фон и тень');item=g.image('NP-bag.png',1,844,'Сумка · RGBA',[334,267]);m=inv(g,item[1],2,756);fg=paint(g,under,item,m,2,291,'Добавить предмет');board=g.image('NP-wood.png',2,919,'Материал планки',[337,183]);top=mask(g,'NP-front.png',3,671,'Передний край');v=paint(g,fg,board,top,3,294,'Передний слой');g.save(v,'counter',4,337);return g

def boolean():
    g=Graph('06.16','Не закрасить пряжку','Карты одного размера. A — объединение, B — пересечение. Из A вычесть защиту, а затем наносить ткань. Сверьте четыре выхода.');a=mask(g,'NP-flap.png',0,245,'Клапан');b=mask(g,'NP-body.png',0,627,'Корпус');c=mask(g,'NP-lock.png',0,1009,'Застёжка');u=mix(g,a,b,1,246,'add','A · объединить');i=mix(g,a,b,1,515,'multiply','B · пересечение');sub=mix(g,u,c,1,823,'subtract','C · защита');
    for j,k in enumerate([u,i,sub]):
        v=mi(g,k,2,270+300*j);g.save(v,'ABC'[j],3,241+300*j,('A · вся форма','B · где оба','C · без фурнитуры')[j],[335,229])
    bg=g.image('NP-product.png',0,1399,'Контрольный товар',[340,234]);top=g.image('NP-fabric.png',1,1399,'Ткань',[338,235]);final=paint(g,bg,top,sub,2,1236);g.save(final,'D',3,1210,'D · итог',[347,274]);return g

def boundary():
    g=Graph('06.18','Пиксельная и латентная вставки','Два кадра одной геометрии. A — пиксельная вклейка, B — латентная; V — чистый цикл VAE для сравнения вне маски.');a=g.image();b=g.image('NP-panel.png',0,660,'Панель');m=mask(g,'NP-window.png',1,255);c=g.ck(1,638);v1=g.enc(a,c[2],1,848);v2=g.enc(b,c[2],1,1020);px=paint(g,a,b,m,2,246);g.save(px,'A',4,246,'A · пиксели',[339,224]);zc=g.n('LatentCompositeMasked','Вставка в латент',2,613,[338,176],3,destination=v1,source=v2,mask=m,x=0,y=0,resize_source=False);o=g.dec(zc,c[2],3,627);g.save(o,'B',4,580,'B · латент',[340,219]);control=g.dec(v1,c[2],3,934,'Только цикл VAE');g.save(control,'V',4,891,'V · контроль',[330,229]);return g

def recipes():
    yield resize();yield i2i('06.02','Сравните denoise 0.30 и 0.75. Исходная геометрия идёт из Load Image, не из пустого латента.','Акварель · контролируйте форму',text='A watercolor illustration of a small newspaper kiosk at night, wet pavement, golden light, soft blue washes, fine ink lines, no people.',strength=.3)
    yield channels();yield maskeditor();yield margins();yield overlay('06.06','Сверьте исходник и final снаружи маски NP-satchel.png. Полная геометрия 832 × 832, смещение 0,0.','Точная вклейка без весов')
    yield repair('06.07','Выделено тело сумки и лямка. Убедитесь, что бумажная посылка не задела пальцы. Сравните raw и final.','Перерисовать предмет','NP-satchel-all.png','small brown paper parcel tied with string, held by a hand in a yellow raincoat sleeve, anime illustration, warm night lighting',how='clear',strength=1.)
    yield repair('06.08','В обеих ветках одна маска. В A обычное Encode, затем маска. В B предварительная очистка и grow 0. Сравните до вклейки.','Цена предварительной очистки',how='both',strength=.83)
    yield patchwork();yield extend();yield alpha();yield layers();yield overlay('06.14','Рабочая копия для диагностики. Меняйте только один признак: полярность, сдвиг или источник фона.','Непредвиденное изменение фона','base')
    yield repair('06.15','Решение на учебном примере. Для сдачи нужен новый кадр и маска именно к нему. Проверьте фон через pixels.py.','Другой материал','NP-satchel.png',strength=.63,kind='answer');yield boolean()
    for mode,suffix,heading,tip in [
        ('noise','-a','A · обычная маска шума','Смотрите raw. Маска меняет латент, патча в MODEL нет. Второй выход дополнительно смешан с оригиналом.'),
        ('diff','','B · Differential Diffusion','Смотрите raw. В MODEL включён патч, а латент получил маску. Второй выход — B с композитом, не C.'),
        ('pixel','-c','C · маска после декодирования','Смотрите final. Сначала Img2Img на всём кадре, затем карта только в ImageCompositeMasked. Сравните с raw из A и B.')]:
        yield repair('06.17',tip,heading,'NP-bands.png',text='snowy winter street with white snow on the kiosk roof, blue haze, light in the window, anime illustration',how=mode,strength=.88,subject='NP-kiosk.png',filename='06.17'+suffix)
    yield boundary()