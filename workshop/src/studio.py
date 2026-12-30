"""Transfer exercises for the capstones. Preserve each student's independent work."""
from motion import *
from masks import mask, paint, inv,fill,mi
from language import field,show,storetext,combine,HERO,LIGHT,ACTION,native

def product():
    g=Graph('16.02','Два формата, один слой товара','Репетиция без весов. Форма товара и положение остаются прежними. Справа в баннере однотонный резерв для цены. Замените учебный фон своим.','base');bg=g.image();obj=g.image('NP-bag.png',0,699,'Оригинал · RGBA');m=inv(g,obj[1],1,788,'Из прозрачности в непрозрачность');canvas=fill(g,1,253,1248,832,0x1C4047,'Поле для цены · 1248 × 832');wide=paint(g,canvas,bg,None,2,343,'Киоск в левой части');first=paint(g,bg,obj,m,3,242,'Товар на квадрате');second=paint(g,wide,obj,m,3,698,'Тот же товар в баннере');g.save(first,'A',4,241,'A   /   Квадрат');g.save(second,'B',4,673,'B   /   Баннер');return g

def restoration():
    g=Graph('16.04','Вернуть фон · только на маске','Узкая царапина: готовую заплату получили по соседним пикселям. Сначала сделайте свою, затем сравните с неповреждённой учебной сценой.','answer');a=g.image('NP-worn.png',0,250,'Исходник с царапиной');m=mask(g,'NP-scratch.png',1,522,'Только царапина');b=g.image('NP-patched.png',0,678,'Заполнение по соседям');v=paint(g,a,b,m,2,391);g.save(v,'repair',3,259,'Ремонт · контроль вне маски');g.save(mi(g,m,2,714),'map',3,698,'Где был ремонт');return g

def film():
    g=Graph('16.05','Глобальный контакт в двух планах','Вывеска, затем коробка. Удар в B на 24, во всём ролике на 72. Сохраните немую версию и соберите общий звук после склейки.','demo')
    a=movie(g,'other',0,249,'A   /   Вывеска');b=movie(g,'parcel',0,640,'B   /   Посылка');v=concat(g,a,b);savevid(g,v,'silent',2,253,'Немой контроль');im=split(g,v,2,733,'Общий ряд · 96 кадров');rain=sound(g,'rain',0,1090,'Фон · 2 секунды');full=after(g,rain,rain,1,1107,'Фон · 4 секунды');s=silence(g,3.,0,1362);impact=sound(g,'tap',0,1572,'Эффект · 0,5 с');t=after(g,s,impact,1,1448,'Начало удара в 3 с');end=silence(g,.5,1,1712);fx=after(g,t,end,2,1549,'Всего 4 с');mix=both(g,full,fx,3,1225,'Общая атмосфера + удар');writewav(g,fx,'impulse',3,1530,'Чистый эффект · контроль');writewav(g,mix,'mix',4,1220,'Микс для замены');finished=create(g,im,im[2],mix,4,455,'Общий звук после склейки');savevid(g,finished,'joined',5,406,'Видеофайл со звуком');return g

def portraits():
    g=Graph('16.03','Контактный лист · независимые входы','Технический тест: намеренно два разных варианта сумки. Замените все три входа своими панелями одинакового формата. Внешность не проверяется автоматически.','base');a=g.image('NP-mira.png',0,253,'A   /   Исходник');b=g.image('NP-mira-badge.png',0,671,'B   /   Со значком');c=g.image('NP-denim.png',0,1084,'C   /   Смена материала');d=g.stitch(a,b,1.14,441,title='A + B');e=g.stitch(d,c,2.24,826,title='Добавить C');g.save(e,'line',3.31,687,'Лист из трёх кадров');return g

def prompts():
    g=Graph('16.08','А. Выделить видимые признаки','Первый независимый файл. Соберите наблюдения и редакцию в двух подграфах. Проверьте два текста. Ничего не поступает в рендер без ручного переноса.','large','16.08-author')
    from language import GEM
    im=g.image('NP-product.png',0,245,'Только разрешённая картинка');ll=g.n('CLIPLoader','Модель с поддержкой зрения',0,723,[356,143],0,clip_name=GEM,type='ltxv',device='default')
    v=g.n('TextGenerateV2','Назвать только видимое',1.14,250,[371,551],1,clip=ll,prompt='Describe only the visible object, colours and fastener in one short sentence. No assumptions about the back.',max_length=96,sampling_mode='off',thinking=False,use_default_template=True,mtp='off',**{'images.image1':im});storetext(g,v,'observed',2.49,249,'Шаг 1 · наблюдения');ask=field(g,'Что нужно изменить','Write one short prompt for an illustrated catalogue photo on a plain background. Keep this item unchanged:',1.14,911,194);combined=combine(g,ask,v,2.24,618,'Инструкция + наблюдения',' ');draft=g.n('TextGenerateV2','Черновик описания',3.59,425,[365,555],1,clip=ll,prompt=combined,max_length=96,sampling_mode='off',thinking=False,use_default_template=True,mtp='off');storetext(g,draft,'proposal',4.8,534,'Шаг 2 · проверить вручную');show(g,draft,4.8,763,'Не подключено к рендеру')
    # Fold downstream first so the upstream exposed output may feed it.
    g.parts=[([6,7],81,'02   /   Переписать',[(2,0,'Генератор текста','clip'),(5,0,'Задание','brief'),(3,0,'Наблюдения','facts')],1,(1255,655)),([3],80,'01   /   Увидеть',[(2,0,'Зрение','clip'),(1,0,'Исходник','image')],0,(417,368))]
    return g

def manual_studio():
    g=Graph('16.08','Б. Принятая строка → открытка','Только SDXL. Перенесите утверждённую редакцию в первое поле. Нет нод LLM, запросов к сервису или зависимости от его истории.','base','16.08-render');s=field(g,'Принятый текст','illustration, one red leather mail bag with a curved handle, golden clasp, plain dark teal background, catalogue photo',0,245);c=g.ck(0,529);z=g.latent(0,757);p=g.n('CLIPTextEncode','Позитив',1.08,261,[349,174],1,text=s,clip=c[1]);q=g.text(c[1],NEG,1.08,640,'Негатив',4);k=g.sam(c,p,q,z,2.14,334);v=g.dec(k,c[2],3.24,380);g.save(v,'approved',4.30,254,'Результат по принятой строке');g.parts=[([4,5,6,7],80,'03   /   Рендер SDXL',[(1,0,'Текст','brief'),(2,0,'Генератор','model'),(2,1,'Текстовый энкодер','clip'),(2,2,'Декодер','vae'),(3,0,'Латент','latent')],1,(534,441))];return g

def recipes():
    yield product();yield portraits();yield restoration();yield film()
    if '16.07' in lessons(True):
        yield prompts();yield manual_studio()
        g=Graph('16.07','Один адаптер · два текста','Пример на одном фиксированном seed. Замените описательный признак на подтверждённое слово из карточки. Сравните с контролем при 0/0.','base');c=g.ck();z=g.latent();l=g.n('LoraLoader','Сила · 0,6 / 0,6',1,262,[348,169],2,model=c,clip=c[1],lora_name=LORA,strength_model=.6,strength_clip=.6);q=g.text(l[1],NOMIRA,1,552,'Общие исключения',4)
        for i,term in enumerate(('' ,', intricate fabric texture')):
            y=250+i*440;p=g.text(l[1],MIRA+term,2.10,y,'AB'[i]+'   /   Текст');k=g.sam(l,p,q,z,3.15,y,'AB'[i]+'   /   Одни условия');v=g.dec(k,c[2],4.24,y+80);g.save(v,'AB'[i],5.30,y,'AB'[i]+'   /   Контроль')
        yield g
        g=Graph('16.09','Стенд · контрольная пара','Один INT на два seed. В A и B меняется только CFG. Сохраните оба файла для каждой строки. Нужен отдельный клиент, не API-файл редактора.','base');c=g.ck();p=g.text(c[1]);q=g.text(c[1],NEG,y=606,title='Негатив',tint=4);z=g.latent();s=g.n('PrimitiveInt','Seed всей строки',0,773,[337,125],3,value=271828)
        for i,cfg in enumerate((3.,7.)):
            y=249+i*451;k=g.sam(c,p,q,z,2.07,y,f'CFG {cfg:g}',seed=s,cfg=cfg);v=g.dec(k,c[2],3.09,y+81);g.save(v,'AB'[i],4.1,y,'AB'[i]+'   /   Один seed')
        yield g