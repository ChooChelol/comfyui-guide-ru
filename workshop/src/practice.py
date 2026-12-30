"""Task 14. Separate manual lab measurements from the declared model specification."""
from graphs import *

def budget():
    for key,cap,w,h,steps in [('14.02','Различайте холодный старт, прогретый расчёт и полный кэш. В B измените только seed. В C не меняйте ничего.',704,704,16),('14.03','Сначала один кадр. Испытайте размер 768 при том же пакете. Вернитесь к 640 и проверьте пакет из двух, если есть запас.',640,640,12),('14.04','Исправная контрольная схема. Стадию отказа определяйте по приложенным случаям. Не пытайтесь намеренно заполнить память.',640,640,12),('14.05','Сопоставляйте разные режимы только в тестовом профиле. Убедитесь, что менялся перенос весов, а не размер картинки.',704,704,16),('14.09','Схема одинакова для двух разрешённых профилей. Для нового измерения нужен реальный расчёт. Проверьте выбранный backend в журнале.',704,704,16)]:
        yield basic(key,cap,short=TOP[key]['title'][:45],w=w,h=h,kind='base',steps=steps,seed=141022)
    g=Graph('14.12','Цикл VAE как отдельный контроль','Сверху оригинал и обычный возврат. Снизу декодирование того же латента плитками. Сэмплера нет. Посмотрите изображения в полном размере.');im=g.image('NP-chart.png');ck=g.ck(0,703);z=g.enc(im,ck[2],1,382);v=g.dec(z,ck[2],2,286,'Проверка · обычный VAE');t=g.dec(z,ck[2],2,874,'Проверка · tiled',True);g.save(im,'A-input',3,234,'A   /   Вход');g.save(v,'B-full',3,665,'B   /   Обычный');g.save(t,'C-tiled',3,1090,'C   /   Плитки');yield g
    for name,w,h,steps,label in [('draft',640,640,12,'Черновик'),('final',832,832,24,'Финал'),('reserve',512,512,10,'Запас')]:
        g=basic('14.15',f'{w} × {h}, пакет 1, {steps} шагов. Не считайте поле памяти измерением. Снимите свой журнал; это разные режимы, а не опыт одной переменной.',short=label+' · SDXL',w=w,h=h,kind='base',steps=steps,seed=141515)
        g.name='14.15-'+name
        for n in g.nodes:
            if n['type']=='SaveImage':
                k=str(n['id']);v=f'NightPost/14-15-{name}/{name}';g.api[k]['inputs']['filename_prefix']=v;n['widgets_values'][0]=v
        yield g

def recipes():
    yield from budget()
    for name in ('workbench','studio','gaps'):
        if (SRC/(name+'.py')).exists():yield from __import__(name).recipes()
