"""Chapters 10–12. File-based animation and Foley are distinct from inference."""
from graphs import *

def prefix(g,part):return f'NightPost/{g.name.replace(".","-")}/{part}'
def movie(g,name='parcel',x=0,y=252,title='01   /   Немой план · Load Video'):
    return g.n('LoadVideo',title,x,y,[335,310],0,file='NP-'+name+'.mp4')
def split(g,vid,x=1,y=262,title='02   /   Кадры, звук и частота'):
    return g.n('GetVideoComponents',title,x,y,[332,155],1,video=vid)
def frame(g,im,index,x=2,y=250,count=1):
    return g.n('ImageFromBatch',f'От кадра {index:02} · взять {count}',x,y,[321,122],2,image=im,batch_index=index,length=count)
def batch(g,a,b,x,y,title):return g.n('BatchImagesNode',title,x,y,[315,110],1,**{'images.image0':a,'images.image1':b})
def create(g,im,fps=24.,audio=None,x=2,y=250,title='03   /   Собрать VIDEO'):
    args=dict(images=im,fps=fps,bit_depth='auto',color_space='sRGB',chroma_subsampling='auto',codec='none')
    if audio is not None:args['audio']=audio
    return g.n('CreateVideo',title,x,y,[330,241],3,**args)
def savevid(g,vid,slug,x=3,y=250,title='04   /   Запись · Save Video'):
    return g.n('SaveVideo',title,x,y,[357,382],0,video=vid,filename_prefix=prefix(g,slug),**{'format':'auto','format.codec':'auto','codec':'auto'})
def concat(g,a,b,x=1,y=423,au=None):
    args={'videos.video0':a,'videos.video1':b,'codec':'auto'}
    if au is not None:args['complete_audio']=au
    return g.n('ConcatenateVideo','Склейка · A, затем B',x,y,[335,162],2,**args)
def sound(g,name,x=0,y=250,title='01   /   Звук · Load Audio'):
    return g.n('LoadAudio',title,x,y,[340,194],0,audio='NP-'+name+'.wav')
def silence(g,t,x,y):return g.n('EmptyAudio',f'Пауза {t:g} с · моно',x,y,[328,140],1,duration=t,sample_rate=48000,channels=1)
def trim(g,a,offset,t,x,y,title):return g.n('TrimAudioDuration',title,x,y,[328,130],1,audio=a,start_index=offset,duration=t)
def gain(g,a,db,x,y,title):return g.n('AudioAdjustVolume',title,x,y,[328,103],3,audio=a,volume=db)
def both(g,a,b,x,y,label,mode='mean'):
    return g.n('AudioMerge',label,x,y,[335,124],2,audio1=a,audio2=b,merge_method=mode)
def after(g,a,b,x,y,label):return g.n('AudioConcat',label,x,y,[335,126],2,audio1=a,audio2=b,direction='after')
def writewav(g,a,name,x,y,title):return g.n('SaveAudioAdvanced',title,x,y,[349,205],0,audio=a,filename_prefix=prefix(g,name),format='flac')
def four():
    g=Graph('10.01','Четыре фазы за две секунды','Читайте рядами: 00, 12, 24, 36. Пакет из четырёх кадров подайте в CreateVideo при **2 fps**. Число 24 на картинке относится к исходному мастеру.',filename='10.01-a')
    ims=[g.image(f'NP-shot{i:02}.png',j%2,245+393*(j//2)+97*(j%2),f'Фаза {i:02} · из 48',[323,309]) for j,i in enumerate((0,12,24,36))]
    a=batch(g,*ims[:2],1.91,263,'00 + 12');b=batch(g,*ims[2:],1.91,655,'24 + 36');c=batch(g,a,b,2.81,428,'Соединяем пары по порядку')
    v=create(g,c,2.,x=3.71,y=390,title='4 кадра / 2 fps');savevid(g,v,'four',4.63,320);return g

def frames():
    yield four()
    g=Graph('10.01','Обратное чтение','Загрузите файл из `input`. У оригинала 48 кадров и 24 fps. У вашей выборки — 4 и 2. Для короткого ролика поставьте индекс 0 и длину 4.',filename='10.01-b')
    im=split(g,movie(g));z=frame(g,im,0,2,250,4);g.save(z,'start',3,245,'Первые четыре PNG');g.n('PreviewAny','Частота в файле · fps',2,473,[331,146],3,source=im[2]);yield g
    g=Graph('10.02','Одни кадры, две частоты','Обе ветки берут один ряд. До просмотра вычислите время касания и длительность. Подпись 24 fps на пикселях не меняется при смене частоты.')
    im=split(g,movie(g,y=375),1,410)
    for i,f in enumerate((24,12)):
        y=248+446*i;video=create(g,im,float(f),x=2,y=y,title=f'{f} fps · без аудио');savevid(g,video,f'fps{f}',3,y,f'{"AB"[i]}   /   {f} fps')
    yield g
    g=Graph('10.03','Три опорные фазы','Начало, контакт, покой. Этот аниматик проверяет время, не присутствие курьерки. Назначьте три опоры для собственного плана.','demo')
    im=split(g,movie(g,y=388),1,436);f=[frame(g,im,k,2,260+184*j) for j,k in enumerate((0,24,47))];a=g.stitch(f[0],f[1],3,260,title='Старт и контакт');out=g.stitch(a,f[2],4,425,title='Добавить покой');g.save(out,'beats',5,310,'Лента раскадровки');yield g
    g=Graph('10.08','Стартовый кадр для I2V','Слева и сверху сравните открыточный квадрат с центральным кропом. Посмотрите, какая часть крыши потерялась. Здесь готовится референс; видеомодель не запускается.','base',filename='10.08-crop')
    im=g.image();a=g.scale(im,1,254,640,384,crop='center',title='Центральный кроп 5 : 3');g.save(a,'ref-5x3',2,254,'Референс · 640 × 384');g.prev(im,1,507,'До кадрирования');yield g
    g=Graph('10.10','Движущаяся карта контуров','Перед V2V проверьте три соседних кадра контакта. В карте есть и края технической разметки. Эта ветка не меняет облик моделью.','base')
    im=split(g,movie(g));edge=g.n('Canny','Границы для каждого кадра',2,248,[334,125],2,image=im,low_threshold=.15,high_threshold=.35);strip=frame(g,edge,23,3,242,3);g.save(strip,'guide',4,242,'23, 24 и 25 · PNG');v=create(g,edge,im[2],x=3,y=502,title='Частота от исходника');savevid(g,v,'canny',4,675,'Контуры в движении');yield g
    g=Graph('10.13','Контроль повтора · A A B B C','Собираем 5 фаз из 3 без интерполяции. В варианте с моделью подайте те же три исходника сразу в FrameInterpolate ×2. Сравните индексы 1 и 3.','base')
    row=split(g,movie(g,y=308),1,380);a,b,c=[frame(g,row,k,2,245+i*190) for i,k in enumerate((22,23,24))];aa=batch(g,a,a,3,259,'A, A');bb=batch(g,b,b,3,453,'B, B');pair=batch(g,aa,bb,4,383,'Четыре кадра');seq=batch(g,pair,c,5,573,'C не дублируем');g.save(seq,'hold',6,402,'Пять позиций · PNG');yield g
    g=Graph('10.14','Четыре соседних кадра','У двух клипов одна траектория. Сверьте неподвижный угол окна по номерам 14–17. Найдите границы скачка яркости до просмотра ключа.')
    for i,n in enumerate(('broken','parcel')):
        y=252+428*i;im=split(g,movie(g,n,0,y,('A   /   Исследуем','B   /   Контроль')[i]),1,y);q=frame(g,im,14,2,y,4);g.save(q,('A','B')[i],3,y,'Серия '+('A','B')[i]+' · четыре PNG')
    yield g
    for loop in (False,True):
        g=Graph('10.15','Два оборота' if loop else 'Склейка двух немых планов','Сравните движение на 47 → 00. Фазы не повторяем. Скачок служебного счётчика ожидаем.' if loop else 'A и B по 48 кадров при 24 fps. Сначала соберите немой монтаж. Посмотрите стык 47 → 48 и проверьте длительность.',filename='10.15-loop' if loop else '10.15-cut')
        a=movie(g,'loop' if loop else 'parcel',0,435 if loop else 251,'A   /   Начало');b=a if loop else movie(g,'other',0,638,'B   /   Новый план');vid=concat(g,a,b);savevid(g,vid,'twice' if loop else 'cut',2,346,'Стык · 96 кадров');yield g
    g=Graph('10.17','Опора для продолжения','Верхняя ветка — шесть кадров для проверки. Нижняя — выбранный финал. Если заметили сбой раньше, замените индекс. Продолжение требует отдельного I2V.','base')
    row=split(g,movie(g,y=420),1,474);g.prev(frame(g,row,42,2,261,6),3,244,'Последние шесть фаз');g.save(frame(g,row,47,2,672),'last',3,656,'PNG для продолжения');yield g
    g=Graph('10.19','Маска в первой фазе','Белый силуэт получен из красного канала. Сверьте зелёную накладку с первым кадром. Это подготовка входа для SAM3, не результат отслеживания.','base')
    v=split(g,movie(g,'track'),1,247);im=frame(g,v,0,2,244,1);m=g.n('LoadImageMask','Цель · красный канал',0,681,[335,312],0,image='NP-target.png',channel='red');p=g.n('EmptyImage','Подсветка',1,710,[334,172],2,width=640,height=384,batch_size=1,color=0x5FF8C2);o=g.n('ImageCompositeMasked','Закрасить по маске',3,567,[334,179],1,destination=im,source=p,x=0,y=0,resize_source=False,mask=m);a=g.n('ImageBlend','Наложение 40 %',4,341,[332,149],3,image1=im,image2=o,blend_factor=.4,blend_mode='normal');g.save(a,'overlay',5,269,'Кадр 0 и подсветка');yield g

def audio():
    g=Graph('11.01','Дождь · моно, 48 кГц','Снизьте громкость. Верхняя ветка даёт превью. Нижняя сохраняет копию FLAC. Сопоставьте длительность и число каналов с исходным WAV.')
    a=sound(g,'rain',0,362);g.n('PreviewAudio','A   /   Прослушать',1.45,242,[376,183],3,audio=a);writewav(g,a,'copy',1.45,505,'B   /   Сохранить FLAC');yield g
    g=Graph('11.02','Тот же удар при −6 дБ','Сохраните 50 мс до атаки. Сравните две дорожки на одной громкости. Нормализация каждого файла по отдельности испортит опыт.')
    a=sound(g,'contact',0,372);b=trim(g,a,.95,.6,1,402,'С 0,95 с · длина 0,60 с');writewav(g,b,'A',3,240,'A   /   Пик до');c=gain(g,b,-6,2,532,'Тише на 6 дБ');writewav(g,c,'B',3,522,'B   /   Пик после');yield g
    g=Graph('11.03','Последовательно или вместе','Верхняя ветка ставит удар после дождя. Нижняя смешивает одинаковые интервалы. Назовите длительность A и B до прослушивания.')
    a=sound(g,'room',0,254,'Дождь · 0,50 с');b=sound(g,'tap',0,541,'Удар · 0,50 с');c=after(g,a,b,1.12,270,'A   /   Друг за другом');d=both(g,a,b,1.12,555,'B   /   Наложение · среднее');writewav(g,c,'A',2.24,253,'A   /   Склейка');writewav(g,d,'B',2.24,540,'B   /   Микс');yield g
    g=Graph('11.04','Касание на 1,000 с','Входы моно, после Concat два канала. Слева от удара одна секунда тишины, справа половина. Сначала сверьте отдельную дорожку, затем экспорт с картинкой.')
    im=split(g,movie(g),1,252);a=silence(g,1.,0,628);b=sound(g,'tap',0,835,'Эффект · 0,50 с');c=silence(g,.5,1,920);d=after(g,a,b,1,642,'Пауза → удар');e=after(g,d,c,2,731,'Добавляем хвост');writewav(g,e,'track',3,767,'Контрольная дорожка');v=create(g,im,im[2],e,3,270,'Кадры и дорожка');savevid(g,v,'sync',4,253);yield g
    g=Graph('11.07','Замена участка в готовом звуке','Упражнение использует собственные шумы. Кусок 1–1,5 с заменён фоном без удара. Чтобы проверить LTX, подайте свою двухсекундную дорожку и смените границы.','demo')
    a=sound(g,'scene',0,271,'A   /   Сцена · 2 с');b=sound(g,'rain',0,568,'B   /   Только дождь');left=trim(g,a,0.,1.,1,250,'Исходный звук · до');right=trim(g,a,1.5,.5,1,712,'Исходный звук · после');piece=trim(g,b,1.,.5,1,479,'Замена · та же фаза');p=after(g,left,piece,2,355,'До + замена');out=after(g,p,right,3,556,'+ окончание');writewav(g,out,'change',4,423,'Прослушать место замены');yield g
    g=Graph('11.09','Две вспышки, две атаки','Изображение и FPS неизменны. В A и B меняются только WAV. Определите, для какой версии достаточно одного сдвига, а для какой нет.')
    v=split(g,movie(g,'sync',0,251,'Две метки: 12 и 36'),1,253)
    for i,slug in enumerate(('constant','drift')):
        y=245+448*i;a=sound(g,slug,1,496+i*282,('A','B')[i]+'   /   Эффекты');film=create(g,v,v[2],a,2.1,y,'Время берём из видео');savevid(g,film,('A','B')[i],3.1,y,('A','B')[i]+'   /   Проверить обе метки')
    yield g
    g=Graph('11.10','Сначала фон и предмет','Атмосфера плюс удар, без диктора. Сохраните микс отдельно. В копии добавьте собственную голосовую дорожку в том же формате перед CreateVideo.','base')
    im=split(g,movie(g),1,259);r=sound(g,'rain',0,622,'A   /   Дождь');a=sound(g,'contact',0,911,'B   /   Эффект с паузой');bg=gain(g,r,-4,1,675,'Фон · −4 дБ');z=both(g,bg,a,2,812,'Сумма с запасом','add');writewav(g,z,'mix',3,832,'Две исходные роли');v=create(g,im,im[2],z,3,295);savevid(g,v,'film',4,291,'Черновик без речи');yield g
    g=Graph('11.11','Контрольное понижение фона','Дождь здесь заменяет инструментальную дорожку. Сравните постоянный фон и более тихую середину 0,5–1,5 с. Для настоящего микса сгладьте границы.','demo')
    a=sound(g,'rain',0,405,'Фон · собственный шум');pieces=[trim(g,a,s,t,1,y,label) for s,t,y,label in ((0.,.5,244,'До фразы'),(.5,1.,473,'Во время фразы'),(1.5,.5,701,'После фразы'))];q=gain(g,pieces[1],-12,2,466,'Убавить только середину');q=after(g,pieces[0],q,3,423,'Начало и фраза');q=after(g,q,pieces[2],4,625,'Вернуть фон');writewav(g,a,'A',5,251,'A   /   Без изменения');q=g.n('SplitAudioChannels','Два одинаковых → левый',5,622,[335,123],2,audio=q);writewav(g,q,'B',6,613,'B   /   С понижением');yield g

def recipes():
    yield from frames()
    yield from audio()
    for name in ('cinema','volume','language'):
        if (SRC/(name+'.py')).exists():yield from __import__(name).recipes()