"""Lesson-specific construction helpers for the first four chapters."""
from graphs import *

def pair(id,short,desc,*,a=None,b=None,shared=False,second=None,kind='focus',text=POS,neg=NEG):
    g=Graph(id,short,desc,kind);c=g.ck();p=g.text(c[1],text,y=244,sz=[350,196],title='Позитив   /   A' if second else 'Позитив   /   общий');q=g.text(c[1],neg,y=743 if second else 507,sz=[350,145],title='Негатив   /   общий',tint=4);z=g.latent(y=439)
    t=g.text(c[1],second,x=1,y=509,sz=[350,174],title='Позитив   /   B') if second else p
    seed=g.n('PrimitiveInt','Seed   /   оба входа',0,666,[337,110],2,value=SEED) if shared else SEED
    for k,j in enumerate(['A','B']):
        vals=dict(seed=seed);vals.update(((a,b)[k] or {}));y=245+k*415
        s=g.sam(c,(p,t)[k],q,z,2,y,j+'   /   KSampler',**vals)
        v=g.dec(s,c[2],3,y+12,j+'   /   Декодер');g.save(v,j,3,y+151,j+'   /   Запись',[334,196])
    return g

def vae_cycle(id,desc,title='Контроль VAE без сэмплера',source='NP-kiosk.png',kind='focus'):
    g=Graph(id,title,desc,kind);a=g.image(source);c=g.ck(y=676);e=g.enc(a,c[2],1,339);v=g.dec(e,c[2],1,500);g.save(a,'A-source',2.24,240,'A   /   Оригинал',[349,237]);g.save(v,'B-cycle',2.24,562,'B   /   После VAE',[349,237]);return g

def i2i(id,desc,short='Img2Img · исходник один',source='NP-kiosk.png',text='small wooden newsstand at dawn, snow falling, frosted windows, delicate watercolor, soft winter light, no humans, illustration',strength=.5,kind='focus'):
    g=Graph(id,short,desc,kind);a=g.image(source);c=g.ck(y=674);p=g.text(c[1],text,1,242);q=g.text(c[1],NEG,1,530,'Что исключить',4,[350,120]);z=g.enc(a,c[2],1,735);s=g.sam(c,p,q,z,denoise=strength);v=g.dec(s,c[2]);g.save(v,'edit',3,248,'Новый кадр',[360,410]);return g

def advanced(g,c,p,q,l,x,y,stage,split=12,steps=24):
    return g.n('KSamplerAdvanced','Ранние шаги   /   A' if stage==1 else 'Продолжение   /   B',x,y,[339,365],3,model=c,positive=p,negative=q,latent_image=l,noise_seed=SEED,steps=steps,cfg=SCALE,sampler_name='euler',scheduler='normal',add_noise='enable' if stage==1 else 'disable',start_at_step=0 if stage==1 else split,end_at_step=split if stage==1 else steps,return_with_leftover_noise='enable' if stage==1 else 'disable')

def finishcard(g,c,s,x=3,y=244,prefix='frame',height=350):
    v=g.dec(s,c[2],x,y);g.save(v,prefix,x,y+149,'Записать открытку',[341,height]);return g

def basics():
    for id,title,desc in [
      ('01.01','Пройдите от PNG к источникам','Начните с 05. Укажите по порядку, кто дал ей пиксели, кто создал латент, где появилось условие. Измените только width на 768.'),
      ('01.02','Три выхода одного веса','От 01 уходят четыре провода. Найдите оба получателя CLIP, затем подключите MODEL и VAE заново в копии. Выбирайте полный SDXL.'),
      ('01.03','Две разные строки · один CLIP','Снимите контроль с пустым negative, затем добавьте только `rain`. Сравните мокрый камень. На контрольной паре CFG 5, seed фиксирован.'),
      ('01.04','Заливка не задаёт палитру','Сравните независимую заливку внизу с открыткой. Меняйте только цвет Empty Image. Его IMAGE не подключён к KSampler.'),
      ('01.06','Соберите входы сэмплера','Проследите четыре провода от KSampler назад. Снимите пару 271828 / 271829. До декодера на выходе сэмплера нет готовых пикселей.')]:
        g=basic(id,desc,title,negative='' if id=='01.03' else NEG)
        if id=='01.04':
            fill=g.n('EmptyImage','Отдельная заливка',0,819,[334,156],0,width=W,height=H,batch_size=1,color=0x167D86);g.prev(fill,1,812,'Только цветная проба',[352,208])
        yield g
    yield vae_cycle('01.05','Выберите `NP-kiosk.png`. Сравните сохранённые A и B при 100 %. Здесь нет сэмплера. Второй вход для опыта — `NP-chart.png`.')
    yield pair('01.07','Нулевой контроль · A и B','Сначала сравните одинаковые ветки. Поменяйте только CFG нижней на 7. Сверьте префиксы и файлы, не судите по скорости кэша.')
    yield pair('01.08','Одно число на два входа','Поменяйте число в Primitive Int. У обоих сэмплеров должны измениться входы seed. Добавьте Reroute вручную. Не трогайте steps.',shared=True)
    yield pair('01.09','Граница кэша · B','Сначала измените только имя B. Затем в отдельном условии B смените `rainy night` на `snowy night`. Следите, кто действительно считает шаги.',second=POS)
    g=Graph('01.10','Инверсия · Mute и Bypass','Сначала запустите обе ветки. Обойдите Image Invert, сравните A и B. Отдельно испытайте Mute. Этот опыт не требует весов.');a=g.n('EmptyImage','Общий цвет',0,353,[340,156],0,width=640,height=384,batch_size=1,color=0x167D86);i=g.n('ImageInvert','Здесь меняйте режим',1.14,533,[320,80],2,image=a);g.save(a,'A',2.26,243,'A · напрямую',[350,238]);g.save(i,'B',2.26,548,'B · инверсия',[350,238]);yield g
    g=basic('01.11','Один запуск. Два элемента в whole, один в pick. Измените только индекс выборки. Для сравнения с очередью используйте batch_size 1 и индекс 0.','Пакет · выберите второй',w=640,h=640)
    g.api['4']['inputs']['batch_size']=2;g.nodes[3]['widgets_values'][2]=2;g.nodes.pop();g.api.pop('7');g.widgets.pop('7');g.links.pop();g.nodes[5]['outputs'][0]['links']=[];select=g.n('ImageFromBatch','Индекс 1 = второй',2,828,[330,136],2,image=Edge(6),batch_index=1,length=1);g.save(Edge(6),'whole',3,245,'Весь пакет',[355,300]);g.save(select,'pick',3,660,'Только один',[355,300]);yield g
    g=Graph('01.12','Учебная копия без весов','Сначала рабочий запуск. Потом по одному: снимите провод images; восстановите; отключите Save Image. Сопоставьте сообщения и верните исходник.','base');a=g.n('EmptyImage','Источник пикселей',0,297,[405,161],1,width=640,height=384,batch_size=1,color=0x167D86);g.save(a,'test',1.72,286,'Единственный выход',[435,299]);yield g
    yield pair('01.13','Сверка после самостоятельной работы','Сначала постройте свою схему с нуля. Здесь обе ветки получают один seed. Сравните разницу позитивных текстов и префиксы.',shared=True,second=POS.replace('rainy night','snowy night'),kind='answer')

def recipes():
    yield from basics()
    if 'sampling' in globals():yield from sampling()
    if 'prompts' in globals():yield from prompts()

def sampling():
    for id,title,desc,params in [('02.01','Поймать и повторить seed','Сравните fixed, increment и randomize в одной ноде. Запишите число из выполненного задания, а не только с холста.',{}),('02.02','Сколько нужно шагов','Меняйте только steps: 8, 16, 24, 40. После прогрева оцените фактуру и время. Пометьте каждое имя до запуска.',dict(steps=8)),('02.03','Шесть значений CFG','У KSampler меняйте только cfg: **1 → 3 → 5 → 7 → 12 → 20**. До запуска подпишите префикс. Измерьте дождь, края бликов, цвет фонаря.',dict(cfg=1.)),('02.04','Алгоритм перехода','Только sampler_name: euler, euler_ancestral, dpmpp_2m. Normal не трогайте. Повторите три запуска с другим общим seed.',{}),('02.05','Где стоят уровни шума','Сохраните Euler и 24 шага. Сравните только scheduler: normal, karras, exponential. Проверьте счётчик шага и время.',{}),('02.07','Граница композиции','Сравните квадрат, 1344 × 768 и 768 × 1344. Меняйте форму Empty Latent, а не готовый PNG. Контролируйте площадь.',dict(w=1024,h=1024)),('02.10','Диагностика от исправного кадра','Это эталон. Отдельно испытайте высокий CFG и слишком низкий denoise на пустом входе. После каждой проверки вернитесь к эталону.',dict(kind='base')),('02.13','Профили эскиза и сдачи','Новый сюжет. Замерьте раздельно 12 и 24 шага. Задайте критерии до сравнения. Когда нужно больше деталей?',dict(steps=12,kind='base', text='scenery, no humans, one bus stop shelter in a pine forest after rain, a single yellow lamp, wooden bench, dusk, wet asphalt, wide angle, detailed anime background'))]:
        yield basic(id,desc,title,**params)
    yield i2i('02.06','Загрузите исходную открытку из комплекта. Меняйте только denoise: 0.20, 0.50, 0.85, 1.00. Сверяйте угол крыши и вид стекла.',strength=.2)
    yield pair('02.09','Парное сравнение · CFG 3 и 7','Меняйте только общий INT: 271828, 271829, 271830. Для каждой строки выбирайте вариант до раскрытия подписей.',a=dict(cfg=3.),b=dict(cfg=7.),shared=True)
    g=Graph('02.08','Четыре прохода · сетка 2 × 2','Сверху CFG 3, снизу 7. Слева 12 шагов, справа 24. Полная сетка справа за границей экрана. На малой памяти работайте по одному кадру из 02.03.')
    c=g.ck();p=g.text(c[1]);q=g.text(c[1],NEG,1,527,'Негатив',4,[349,152]);l=g.latent();t=[]
    for i,(steps,cfg) in enumerate([(12,3),(24,3),(12,7),(24,7)]):
        y=248+i*400;name=f's{steps}-c{cfg}';z=g.sam(c,p,q,l,2,y,name,steps=steps,cfg=float(cfg));m=g.dec(z,c[2],3,y+10,'Декодер   /   '+name);g.save(m,name,3,y+167,'Ячейка   /   '+name,[332,174]);t.append(m)
    top=g.stitch(t[0],t[1],4,349,title='Верх · CFG 3');low=g.stitch(t[2],t[3],4,1149,title='Низ · CFG 7');j=g.stitch(top,low,5,652,'down',title='Верх + низ');g.save(j,'grid',5,952,'Вся сетка',[355,369]);yield g
    g=Graph('02.11','Одно расписание · граница 12','У A сохранить остаточный шум, у B не добавлять второй. Обе шкалы на 24 шага. Меняйте обе границы синхронно: 12 → 8.')
    c=g.ck();p=g.text(c[1]);q=g.text(c[1],NEG,1,527,'Негатив',4,[350,152]);l=g.latent();a=advanced(g,c,p,q,l,2,250,1);b=advanced(g,c,p,q,a,3,250,2);yield finishcard(g,c,b,4,250,'whole',294)
    g=Graph('02.12','Сэмплер по частям','Найдите пять входов SamplerCustomAdvanced. Замените normal на karras только в BasicScheduler. Используйте первый выход состояния.')
    c=g.ck();p=g.text(c[1]);q=g.text(c[1],NEG,1,528,'Негатив',4,[350,152]);l=g.latent();a=g.n('CFGGuider','Правило · CFG',2,259,[331,136],0,model=c,positive=p,negative=q,cfg=SCALE);b=g.n('BasicScheduler','Шкала · 24 интервала',2,496,[331,145],3,model=c,scheduler='normal',steps=STEPS,denoise=1.);n=g.n('RandomNoise','Источник шума',0,711,[332,109],2,noise_seed=SEED);s=g.n('KSamplerSelect','Метод · Euler',1,779,[335,80],2,sampler_name='euler');out=g.n('SamplerCustomAdvanced','Пять входов · два выхода',3,295,[340,170],3,noise=n,guider=a,sampler=s,sigmas=b,latent_image=l);v=g.dec(out,c[2],3,552);g.save(v,'custom',4,299,'Итог из output',[341,356]);yield g
    for stage in (1,2):
        g=Graph('02.14','A · сохранить .latent' if stage==1 else 'B · продолжить .latent','Сначала A. Найдите файл в подпапке `NightPost/02-14-a` внутри output. Скопируйте в корень input для B.' if stage==1 else 'Выберите свой файл от A в LoadLatent. Для учебного входа граница 12 из 24, исходная модель WAI v170. Не путайте файлы при смене весов.',filename='02.14-'+('a' if stage==1 else 'b'))
        c=g.ck();p=g.text(c[1]);q=g.text(c[1],NEG,1,527,'Негатив',4,[350,152]);l=g.latent() if stage==1 else g.n('LoadLatent','Состояние A из input',0,496,[350,91],2,latent='NP-frame12.latent');a=advanced(g,c,p,q,l,2,249,stage)
        if stage==1:g.n('SaveLatent','Записать состояние',3,274,[344,102],0,samples=a,filename_prefix='NightPost/02-14-a/step12')
        else:finishcard(g,c,a,3,244,'continued')
        yield g

def prompts():
    for id,title,desc,s,neg,kind in [
    ('03.01','Первые четыре признака','Оцените плащ, сумку, внешность и киоск. Удалите только упоминание сумки. Верните его перед следующей правкой.',MIRA,NOMIRA,'focus'),
    ('03.02','Теги против фразы','Сначала теги. Вставьте связный вариант из текста занятия в тот же позитивный узел. Не меняйте seed внутри пары.','adult woman courier, short black bob, round glasses, yellow raincoat, red satchel, teal newsstand, rainy night, medium shot, anime illustration',NOMIRA,'focus'),
    ('03.03','Порядок токенов','Поставьте `red satchel` в конце вместо начала. Сохраните все остальные фрагменты, затем отдельно проверьте повтор слов.','red satchel, adult woman courier, round glasses, yellow coat, teal newsstand, rainy night',NOMIRA,'focus'),
    ('03.04','Скобки · усиление и ослабление','Смените только `red bag` на `(red bag:1.2)`, затем на `(red bag:0.8)`. Проверьте, где ещё появится красный.','adult woman courier, short black hair, yellow raincoat, red bag, standing at a small kiosk, medium shot, rainy night, anime illustration',NOMIRA,'focus'),
    ('03.05','Проверка отрицательного текста','Сравните пустой текст и `rain` сначала при CFG 5, затем при CFG 1. Не отключайте провод negative. Сравните PNG внутри каждой пары.',POS,'','focus'),
    ('03.06','Крупность · ракурс · свет','Исходная фраза содержит medium shot, eye level, light from the left. Меняйте одно свойство, возвращайте контроль перед новым опытом.','adult woman courier with short black bob, round glasses, buttoned yellow raincoat, red satchel, teal newsstand at night, medium shot, eye level, light from the left, anime illustration',NOMIRA,'focus'),
    ('03.11','Сначала словесный контроль','Здесь нет чужого embedding. Для второй части нужен свой совместимый файл в models/embeddings. Добавьте его точное имя в нужную строку.',POS,NEG,'base'),
    ('03.12','Сумка отдельно от плаща','Сравните текущий вес 1.3, короткую фразу и вес 1.0. Для зоны откройте 03.09. Повторите на двух seed.',MIRA.replace('large red canvas satchel','(red satchel:1.3)'),NOMIRA,'base'),
    ('03.13','Место · действие · улика','Подготовьте общий, средний и крупный планы. Сначала опишите цель каждой картинки без графа. Затем используйте это решение как старт.',MIRA.replace('medium shot','wide shot, full kiosk, wet plaza'),NOMIRA,'base'),
    ('03.15','Строка, попавшая в очередь','Сохраните буквальную строку для контроля. В редакторе замените rain, night на `{rain|snow}, {dawn|night}`. Смотрите фактический prompt задания.','small newspaper kiosk, rain, night, wet street, anime background, no humans',NEG,'focus')]:yield basic(id,desc,title,text=s,negative=neg,kind=kind)
    for sel in ('combine','concat','average'):
        g=Graph('03.07',{'combine':'Combine · список','concat':'Concat · последовательность','average':'Average · смешивание'}[sel],'Тексты одинаковы для трёх схем. Сравните одиночные A и B с каждым оператором. У Average регулируйте долю A.',filename='03.07-'+sel)
        c=g.ck();a=g.text(c[1],'a small newspaper kiosk with a glowing amber window, front view',1,235,'Условие A',1,[350,125]);b=g.text(c[1],'a dark blue street in the rain, wet cobblestones, front view',1,433,'Условие B',1,[350,125]);q=g.text(c[1],NEG,1,636,'Негатив',4,[350,125]);z=g.latent()
        if sel=='combine':p=g.n('ConditioningCombine','Список A и B',2,283,[320,92],2,conditioning_1=a,conditioning_2=b)
        elif sel=='concat':p=g.n('ConditioningConcat','B к последовательности A',2,283,[320,95],2,conditioning_to=a,conditioning_from=b)
        else:p=g.n('ConditioningAverage','Доля A · от 0 до 1',2,283,[320,122],2,conditioning_to=a,conditioning_from=b,conditioning_to_strength=.5)
        s=g.sam(c,p,q,z,2,493);yield finishcard(g,c,s,3,259,sel)
    for id in ('03.08','03.09','03.10'):
        mask=id=='03.09';timed=id=='03.10';g=Graph(id,'Прямоугольники по 512' if id=='03.08' else ('Маска и инверсия' if mask else 'Окно по времени'),{'03.08':'Слева тёплое окно, справа синяя вывеска. Поменяйте x у обеих областей, не меняя текст. Холст 1024 × 768.','03.09':'Вход NP-left.png: красный канал. Белая сторона получает тёплый текст, инверсия — синий. Сравните с обменом масок.','03.10':'Проверьте start/end 0–0.5 и 0.5–1 на дополнительном условии. Общий фон прежний. Это интервал генерации одного кадра.'}[id]);c=g.ck();l=g.latent(y=441,w=832 if mask or timed else 1024,h=832 if mask or timed else 768);globalp=g.text(c[1],'quiet street with two storefronts at night, wet pavement, front view',1,241,'Вся улица',1,[344,117]);q=g.text(c[1],NEG,1,852,'Негатив',4,[346,120]);warm=g.text(c[1],'bright orange canvas awning' if timed else 'warm amber shop window, interior lights',1,446,'Навес' if timed else 'Тёплое окно',2,[346,116]);cold=None if timed else g.text(c[1],'cool blue neon sign, bright blue letters',1,645,'Синяя вывеска',1,[346,119]);
        if timed:locs=[g.n('ConditioningSetTimestepRange','Активная часть шкалы',2,368,[343,125],2,conditioning=warm,start=0.,end=.5)]
        elif mask:
            a=g.image('NP-left.png',0,646,'Чёрно-белый RGB',[325,252]);m=g.n('ImageToMask','Красный канал',0,997,[325,89],3,image=a,channel='red');inv=g.n('InvertMask','Вторая половина',1,1073,[335,77],3,mask=m);vi=g.n('MaskToImage','Что выделено',2,963,[328,76],1,mask=m);g.prev(vi,3,929,'Белое = тёплая область',[330,206]);locs=[g.n('ConditioningSetMask',title,2,y,[344,148],2,conditioning=cond,mask=mm,strength=1.,set_cond_area='default') for title,y,cond,mm in [('Светлая область',357,warm,m),('Инверсия',659,cold,inv)]]
        else:locs=[g.n('ConditioningSetArea',title,2,274+320*idx,[343,211],2,conditioning=cond,width=512,height=768,x=512*idx,y=0,strength=1.) for idx,(title,cond) in enumerate([('x = 0 · слева',warm),('x = 512 · справа',cold)])]
        cc=globalp
        for i,k in enumerate(locs):cc=g.n('ConditioningCombine','Фон + условие '+str(i+1),3,254+i*196,[334,109],3,conditioning_1=cc,conditioning_2=k)
        out=g.sam(c,cc,q,l,4,311);yield finishcard(g,c,out,5,277,'scene')
    g=Graph('03.14','Выбор слоя · обе ветки','Сравните прямой CLIP, слой −2 и слой −1, если поддерживается. Меняется только путь CLIP. Отрицательную ветку тоже проведите через него.');c=g.ck();mod=g.n('CLIPSetLastLayer','Выбор слоя',0,448,[345,92],2,clip=c[1],stop_at_clip_layer=-2);l=g.latent(y=648);p=g.text(mod,MIRA);q=g.text(mod,NOMIRA,1,540,'Отрицательное условие',4,[350,156]);z=g.sam(c,p,q,l);yield finishcard(g,c,z)
