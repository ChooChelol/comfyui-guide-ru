"""Учебные двойники двух API-запросов и три ноды, доступные только в отдельной среде."""
from graphs import *


def client_graph(k,blank=False):
    g=Graph(k,'Контроль · '+('одна заливка' if blank else 'масштаб без обрезки'),
        ('Отдельное упражнение: перетащите JSON в редактор. Сверьте результат Python с этой схемой. Файл вывода у вариантов разный.' if blank else 'Визуальная пара к клиенту. Сначала 480 × 320. Затем 240 × 160. Не меняйте area, crop и исходник. Префикс записи клиента уникален.'),'base')
    if blank:
        a=g.n('EmptyImage','01   /   Красный контроль',0,259,[354,176],0,width=480,height=320,batch_size=1,color=0xAD3040)
        g.save(a,'tile',1.45,263,'03   /   PNG 480 × 320',[476,360])
        # Клиент сохраняет номер выхода после исключения узла масштабирования.
        g.nodes[-1]['id']=3;g.links[-1][3]=3
        g.api['3']=g.api.pop('2');g.widgets['3']=g.widgets.pop('2')
    else:
        im=g.image('NP-chart.png',0,252,'01   /   960 × 640');out=g.scale(im,1.12,314,480,320,'area','disabled','02   /   Две пары размеров');g.save(out,'area',2.24,255,'03   /   Контрольный PNG')
    return g


def dims(k):
    g=Graph(k,'BHWC · две формы','Только для изолированной копии ComfyUI с пакетом nightpost_lab. Проверьте два текста до любой правки. PreviewAny не сохраняет текст на диск.','extension')
    for i,(w,h,b,y) in enumerate(((480,320,1,242),(128,64,3,571))):
        im=g.n('EmptyImage',('A' if not i else 'B')+'   /   Прямоугольник',0,y,[340,165],0,width=w,height=h,batch_size=b,color=0x167D86)
        s=g.n('NPDimensions','NP · Ширина, высота и пакет',1.11,y+17,[352,98],2,image=im)
        g.n('PreviewAny','Сверьте с входом',2.23,y,[381,172],3,source=s)
    return g


def region():
    g=Graph('15.16','RGB · две картинки, одна маска','Нужен nightpost_lab. Оба исходника 832 × 832. Белая левая половина задаёт область инверсии. Проверьте правую часть обоих файлов.','extension');a=g.image('NP-panel.png',0,253);b=g.image('NP-alpha.png',0,686,'Сравните RGB, не альфу');b=g.n('ImageInvert','B · различим по цвету',1.11,741,[350,100],2,image=b);z=g.n('BatchImagesNode','Пакет A, B',1.11,429,[347,154],2,**{'images.image0':a,'images.image1':b});m=g.n('LoadImageMask','Разрешение · красный канал',1.11,984,[361,315],3,image='NP-left.png',channel='red');v=g.n('NPMaskedInvert','Инвертировать RGB',2.28,543,[365,177],1,image=z,mask=m,strength=1.);g.save(z,'original',3.42,260,'До · два изображения');g.save(v,'after',3.42,697,'После · два изображения');return g


def file_label():
    g=Graph('15.17','Что запомнил кэш','Нужен nightpost_lab. Меняйте label.txt только в тестовой копии между запусками. Нода возвращает строку без записи файлов.','extension');a=g.n('NPFileLabel','01   /   Строка из виджета и файла',0,277,[420,148],0,text='кадр');g.n('PreviewAny','02   /   Прочитайте строку',1.46,264,[495,192],3,source=a);return g


def recipes():
    for k in ('15.09','15.10','15.11','15.12','15.19'):yield client_graph(k,k=='15.10')
    yield dims('15.15');yield region();yield file_label();yield dims('15.18')