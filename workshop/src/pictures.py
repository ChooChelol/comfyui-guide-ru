"""SDXL, LoRA and data handling. Variants for specific locally indexed component sets."""
from graphs import *
from foundation import finishcard,i2i,vae_cycle,pair

def sdtext(g,c,text,q,y):
    return g.n('CLIPTextEncodeSDXL','Положительное · G / L' if not q else 'Отрицательное · G / L',1,y,[367,359],4 if q else 1,clip=c,width=832,height=832,crop_w=0,crop_h=0,target_width=832,target_height=832,text_g=text,text_l=text)

def with_lora(id,desc,weight=.6,title='Два пути LoRA',modelonly=False,lora=LORA,pose=MIRA,negative=NOMIRA,kind='focus',filename=None,**sam):
    g=Graph(id,title,desc,kind,filename=filename);c=g.ck();z=g.latent(y=489)
    if modelonly:mod=g.n('LoraLoaderModelOnly','Только MODEL',1,251,[350,141],2,model=c,lora_name=lora,strength_model=weight);clip=c[1]
    else:mod=g.n('LoraLoader','Сравните MODEL и CLIP',1,253,[368,187],2,model=c,clip=c[1],lora_name=lora,strength_model=weight,strength_clip=weight);clip=mod[1]
    p=g.text(clip,pose,1,527,'Условие   /   +',1,[350,175]);q=g.text(clip,negative,1,779,'Условие   /   −',4,[350,114]);s=g.sam(mod,p,q,z,2,350,**sam);return finishcard(g,c,s,3,259,'lora')

def advanced_models():
    g=Graph('04.03','SDXL · два текста','Начните с одинаковых text_g и text_l. Затем меняйте один из них. Форма результата задаётся пустым латентом.');c=g.ck();p=sdtext(g,c[1],POS,False,249);q=sdtext(g,c[1],NEG,True,688);z=g.latent();s=g.sam(c,p,q,z);yield finishcard(g,c,s)
    yield basic('04.05','Старт без LoRA. Сравните с предложением из текста и только потом проверьте рекомендованный профиль автора.','Illustrious · теги','scenery, no humans, newspaper kiosk, striped awning, single yellow lantern, rainy night, wet pavement, front view')
    g=Graph('04.16','FreeU · контроль патча','Сначала обойдите FreeU_V2, затем включите. Сравните мокрое дерево, свет и мелкие границы на том же шуме.');c=g.ck();mod=g.n('FreeU_V2','Патч · только MODEL',0,477,[341,163],2,model=c,b1=1.3,b2=1.4,s1=.9,s2=.2);p=g.text(c[1]);q=g.text(c[1],NEG,1,530,'Негатив',4,[349,135]);z=g.latent(y=729);s=g.sam(mod,p,q,z);yield finishcard(g,c,s)
    for id in ('04.06','04.10'):
        qwen=id=='04.10';g=Graph(id,'Qwen-Image 2.1 · вывеска' if qwen else 'Три отдельных файла · Krea 2', 'Тяжёлые веса. Проверьте память. Это текстовый контроль без усилителя. Для правки подключите изображение и VAE по уроку.' if qwen else 'Учебный пример с RAW и переходом в Turbo. Не применяйте к готовой Turbo. Проверьте три разных загрузчика и память.','large')
        unet=g.n('UNETLoader','01 · Денойзер',0,235,[368,135],0,unet_name='qwen_image_2.1_int8_convrot.safetensors' if qwen else 'krea-2-raw-int8-convrot.safetensors',weight_dtype='default');clip=g.n('CLIPLoader','02 · Текст',0,458,[368,148],0,clip_name='qwen3vl_8b_int8_convrot.safetensors' if qwen else 'Huihui-Qwen3-VL-4B-Instruct-abliterated-fp8_scaled.safetensors',type='qwen_image' if qwen else 'krea2',device='default');vae=g.n('VAELoader','03 · Декодер',0,711,[368,102],0,vae_name='qwen_image_2.1_vae_bf16.safetensors' if qwen else 'qwen_image_vae.safetensors')
        if qwen:
            model=g.n('QwenImage21Cache','Подготовка модели',1,250,[354,126],2,model=unet,device='auto',dtype='default');p=g.n('TextEncodeQwenImage21','Описание → условия, латент',1,479,[362,340],1,clip=clip,prompt='Front view of a single rectangular enamel sign above a night kiosk. The only visible text is the exact uppercase Cyrillic word «МАЯК», four bold white letters, centered on a matte teal background. No additional text.',negative_prompt='',resolution=640);q=p[1];l=p[2];s=g.sam(model,p,q,l,2,275,cfg=1.,steps=25,sampler='euler',sched='simple')
        else:
            model=g.n('LoraLoaderModelOnly','Только для RAW',1,240,[365,120],2,model=unet,lora_name='krea2_raw_to_turbo_r256_comfy.safetensors',strength_model=1.)
            p=g.text(clip,'A blue newspaper kiosk in the rain at night. A yellow lantern hanging from its striped awning illuminates the wood and the puddles below.',1,443);q=g.n('ConditioningZeroOut','Нулевое условие',1,721,[357,79],4,conditioning=p);l=g.n('EmptySD3LatentImage','Размер Krea 2',2,703,[334,126],2,width=768,height=768,batch_size=1);s=g.sam(model,p,q,l,2,278,cfg=1.,steps=8,sampler='ddim',sched='beta57')
        v=g.dec(s,vae,3,254);g.save(v,'image',3,410,'Результат',[350,397]);yield g
    g=Graph('04.11','Krea 2 · только RAW + адаптер','Эта версия для конкретных весов RAW, не для native Turbo. Перед запуском сверьте имена. Полный RAW и native Turbo разбираются по отдельным шаблонам.','large');
    base=next(x for x in split_krea());base.id='04.11';base.name='04.11';base.short=g.short;base.desc=g.desc;fix_output_label(base,'04-06','04-11');yield base

def split_krea():
    # The first split-loading graph appears before 04.11 in the above generator.
    for graph in advanced_models():
        if graph.id=='04.06':yield graph;return

def fix_output_label(g,old,new):
    for n in g.nodes:
        if n['type']=='SaveImage':
            v=g.api[str(n['id'])]['inputs'];v['filename_prefix']=v['filename_prefix'].replace('/'+old+'/', '/'+new+'/');n['widgets_values'][0]=v['filename_prefix']

def adaptations():
    yield with_lora('05.01','Проверьте обход, нулевой контроль и 0.6/0.6. Текст и seed не меняйте. Имя в списке не доказывает применение.')
    yield with_lora('05.02','Сравните 0/0, 0.6/0, 0/0.6 и 0.6/0.6. Проверьте, где реально подключён текстовый путь.',title='Изоляция двух каналов',filename='05.02-both')
    yield with_lora('05.02','Отдельная проверка: этот загрузчик меняет только MODEL. Сравните с 0.6/0 в основном графе.',title='Путь без поправок CLIP',modelonly=True,filename='05.02-model')
    yield with_lora('05.03','Четыре сочетания включения и ключевой фразы. Уточните слово в карточке автора; иначе проверяйте только обычное описание.',weight=0.,title='Триггер · четыре клетки')
    yield with_lora('05.04','Схема содержит первый адаптер. Второй, совместимый с той же базой, добавьте только после одиночных проб. Не дублируйте первый файл.',title='Старт для цепочки',kind='base')
    yield with_lora('05.05','Этот пример на базе WAI, не эталон автора SDXL Base. Нужен именно 8-step файл. Снимите любые другие ускорители.',weight=1.,title='Lightning · 8 переходов',modelonly=True,lora='sdxl_lightning_8step_lora.safetensors',pose=POS,negative=NEG,steps=8,cfg=1.,sampler='euler',sched='sgm_uniform')
    yield with_lora('05.06','Проверьте путь от KSampler назад до адаптера. Намеренно обойдите его в копии. Верните рабочую пару по одному действию.',title='Контроль применения',kind='base')
    g=Graph('05.08','Кадрирование объекта','Вход NP-product.png. Сохраните квадрат, затем испытайте центрированный кроп. Убедитесь, что ремень и ручка не исчезли. Подпись составьте отдельно.','base');a=g.image('NP-product.png');b=g.scale(a,1,290,640,640,'lanczos','center');g.save(b,'sample',2.13,251,'Сверить с подписью',[361,349]);yield g
    yield with_lora('05.12','Сверьте этот граф со своим паспортом. Замените файл и настройки под выбранную версию. Не пересылайте чужие веса.',title='Паспорт адаптера',kind='base')

def recipes():
    yield from advanced_models();yield from adaptations()
    for mod in ('masks','photo','characters'):
        if (SRC/(mod+'.py')).exists():yield from __import__(mod).recipes()
