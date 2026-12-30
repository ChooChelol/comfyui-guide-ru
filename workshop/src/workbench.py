"""Chapters 15 / local exercises. Core classes only. No HTTP, custom code or model in the default graphs."""
from graphs import *
from language import show,field,storetext,combine
from motion import batch

def wire(id,mode='layout',key=None):
    desc={'layout':'Исходник, преобразование, проверка. В копии отключите цвета и проследите подписи. Ширина и высота — в пикселях.',
          'fold':'До сворачивания. Выделите расчёт, ресайз и SaveImage. Оставьте снаружи только картинку и ширину. Сравните с отдельным примером после сворачивания.',
          'form':'Исходник и ширина — поля формы. Высота вычисляется для 3 : 2. Проверьте два значения и вернитесь к полному графу.',
          'debug':'Базовый граф для изоляции обрыва. После проверки 480 → 320 сверните ресайз. Удалите провод только в копии и восстановите его.',
          'api':'Один вход 960 × 640. Сопоставьте с API-клиентом на ширине 480, затем 240. Пересчёт пропорции для другой картинки выполните в 15.05.'}
    g=Graph(id,'Из 960 × 640 в 480 × 320',desc[mode],'base' if mode!='layout' else 'focus',filename=key)
    a=g.image('NP-chart.png',0,255,'01   /   Вход 3 : 2 · IMAGE');w=g.n('PrimitiveInt','02   /   Ширина · px',0,712,[340,153],2,value=480);h=g.n('ComfyMathExpression','03   /   Высота для 3 : 2',1,561,[339,219],2,expression='max(1, round(a * 2 / 3))',**{'values.a':w});r=g.scale(a,2,316,w,h[1],method='lanczos',title='04   /   Ресайз · px');g.save(r,'copy',3,269,'05   /   PNG · проверить вывод');return g

def switch(key):
    g=Graph(key,'Какой путь выбран?','false = исходник, true = инверсия. Не подключайте к инверсии отдельный выход. Сверьте сохранённые RGB и список выполненных нод, учитывайте кэш.')
    a=g.image('NP-chart.png');b=g.n('ImageInvert','B   /   Инверсия',1,606,[334,98],2,image=a);s=g.n('ComfySwitchNode','false: A   /   true: B',2,362,[344,165],3,switch=False,on_false=a,on_true=b);g.save(s,'chosen',3,263,'Сохранить только выбранное');return g

def shape():
    g=Graph('15.05','Не путать список, пакет и очередь','Два одинаковых входа в одном пакете. Стороны ограничены снизу. Для проверки другого формата замените картинку. Выход INT берём со второго разъёма.')
    src=g.image('NP-chart.png');row=batch(g,src,src,1,285,'Пакет из двух');sz=g.n('GetImageSize','Ширина, высота, количество',2,289,[336,138],1,image=row);show(g,sz[2],3.05,247,'Число элементов IMAGE');w=g.n('PrimitiveInt','Задать ширину · px',1,679,[329,123],2,value=477)
    nw=g.n('ComfyMathExpression','Ширина · сетка по 8',2,632,[342,216],2,expression='max(8, round(a / 8) * 8)',**{'values.a':w});h=g.n('ComfyMathExpression','Высота · сохранить пропорцию',3.08,623,[353,221],2,expression='max(8, round(a / 8) * 8)',**{'values.a':sz[1]});d=g.n('ComfyMathExpression','Пропорция · H / W',3.08,948,[351,217],2,expression='a / max(1, b)',**{'values.a':sz[1],'values.b':sz});z=g.n('ComfyMathExpression','Высота · для новой ширины',4.15,667,[354,211],1,expression='max(8, round(a * b / 8) * 8)',**{'values.a':nw[1],'values.b':d});show(g,h[1],4.15,293,'Исходная H по сетке');scaled=g.scale(row,5.25,531,nw[1],z[1],title='Обе картинки · Lanczos');g.save(scaled,'pair',6.3,418,'Проверить два файла');return g

def counted(acc):
    key='15.06-all' if acc else '15.06-last';g=Graph('15.06','Счётчик без обратного провода','Три итерации. Индекс 0, 1, 2 даёт ширину 128, 192, 256. Проверьте, какие элементы получил SaveImage. Лимит не увеличивайте при отладке.',filename=key)
    start=g.n('StartLoop','Начало · ровно 3 итерации',0,274,[346,251],0,mode='simple',cache_iterations=False,**{'mode.num_iterations':3});value=g.n('ComfyMathExpression','128 + 64 × индекс',1.14,314,[332,207],1,expression='128 + 64 * a',**{'values.a':start});e=g.n('EndLoop','Все значения' if acc else 'Только последнее',2.24,322,[346,179],2,output_value=value[1],accumulate=acc);pic=g.n('EmptyImage','Ширина из цикла · высота 128',3.35,306,[341,194],1,width=e,height=128,batch_size=1,color=0x167D86);g.save(pic,'cycle',4.43,262,'Проверить ширину каждого');return g

def checked():
    g=Graph('15.07','Проверка после ремонта','У исправной версии три входа: ширина, картинка и выбор результата. false сохраняет оригинал, true — меньшую копию. Сначала отладьте собственную схему.','answer','15.07-checked')
    a=g.image('NP-chart.png',0,259,'Вход · 3 : 2');w=g.n('PrimitiveInt','Ширина · px',0,717,[340,153],2,value=480);go=g.n('PrimitiveBoolean','Включить ресайз?',0,960,[338,108],2,value=True)
    h=g.n('ComfyMathExpression','Высота для 3 : 2',1,561,[339,219],2,expression='max(1, round(a * 2 / 3))',**{'values.a':w});r=g.scale(a,2,316,w,h[1],method='lanczos',title='Ресайз · px')
    v=g.n('ComfySwitchNode','false = исходник',3,399,[340,165],3,switch=go,on_false=a,on_true=r);g.save(v,'test',4,301,'Только выбранный вариант');return g

def recipes():
    yield wire('15.01');yield wire('15.02','fold','15.02-flat');
    a=wire('15.02','fold','15.02-fold');a.short='Два внешних входа · один подграф';a.desc='Откройте блок «Ресайз и PNG». Проверьте два назначения ширины внутри. Измените снаружи 480 на 240 и сравните с плоской версией.';a.kind='answer';yield a
    yield checked()
    yield wire('15.03','form');yield switch('15.04');yield shape();yield counted(False);yield counted(True);yield wire('15.07','debug')
    yield simple('15.08','Экспортируйте редакторский JSON с холстом. Отдельно сделайте экспорт API. Проверьте, что у трёх серверных нод есть class_type, а заметок в запросе нет.','Редактор → API')
    g=Graph('15.19','Эталон двух размеров','Обе ветки используют один и тот же оригинал. Сравните порядок по подписям A и B, а не по времени завершения. Для CLI используйте ту же интерполяцию.','answer','15.19-pair');im=g.image('NP-chart.png',0,422)
    for i,(w,h) in enumerate(((480,320),(240,160))):
        x=g.scale(im,1.08,280+440*i,w,h,method='area',title=f'{"AB"[i]}   /   {w} × {h}');g.save(x,'AB'[i],2.2,243+440*i,'AB'[i]+'   /   Контрольный PNG')
    yield g