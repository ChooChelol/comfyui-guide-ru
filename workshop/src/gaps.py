"""Extra lessons: editable, visible compositing control vs a failed inference. Reproducible without weights."""
from masks import *

def repairs():
    g=Graph('06.07','Вторая попытка · ручная замена','После трёх неудачных проб сравните отдельную нарисованную заплату и расширенную маску. Это другой метод, не новый seed. Сверьте кромку у ладони.','demo','06.07-paper')
    a=g.image('NP-mira.png',0,251,'Исходник · 832 × 832');b=g.image('NP-paper-patch.png',0,690,'Ручная заплата');m=mask(g,'NP-paper-permit.png',1,710,'Другая зона разрешения');c=paint(g,a,b,m,2,438);g.save(c,'paper',3,328,'Контроль · упаковка');yield g
    g=Graph('06.15','Ткань · управляемая замена','Маска корпуса осталась прежней. Под ней отдельная версия с синим переплетением. Проверьте прежнюю форму клапана, застёжку, лямку и пальцы.','answer','06.15-denim')
    a=g.image('NP-mira.png',0,250,'Исходная курьерка');b=g.image('NP-denim.png',0,688,'Текстурный слой');m=mask(g,'NP-satchel.png',1,667,'Исходное разрешение');v=paint(g,a,b,m,2,408);g.save(v,'denim',3,296,'Вариант с тканью');yield g
    g=Graph('05.01','Прямая база · обе линии без LoRA','Нет загрузчика адаптера. Сопоставьте с силой 0/0 в основном графе. Одинаковый seed сам по себе не обещает побитового совпадения.','base','05.01-direct');c=g.ck();z=g.latent();p=g.text(c[1],MIRA);q=g.text(c[1],NOMIRA,1,530,'Исключения',4);a=g.sam(c,p,q,z);v=g.dec(a,c[2]);g.save(v,'direct',3,253,'Сохранить A');yield g

def recipes():
    yield from repairs()
    from bridges import recipes as bridge_recipes
    yield from bridge_recipes()
    from optional import recipes as optional_recipes
    yield from optional_recipes()
    if (SRC/'specialists.py').exists():yield from __import__('specialists').recipes()