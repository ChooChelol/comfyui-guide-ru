"""Portable course library, offline download sets and a user-readable manifest. No HTTP."""
from course import *
import csv, io, re, json, zipfile

MANUAL={
 '07.02':'Проверена подготовка карты Canny. Для применения к генерации нужна схема 07.03 и согласованные веса.',
 '07.04':'Проверена обработка карты глубины, не генерация с Depth ControlNet.',
 '07.05':'Проверено наложение учебных карт, не распознавание позы и не генерация с ControlNet.',
 '07.09':'Проверено кадрирование портрета, не применение IP-Adapter к предмету.',
 '09.08':'Проверена текстовая основа без управления позой. Ветку Apply добавьте по 07.03 и 07.05.',
 '10.11':'Проверен только монтаж готовых видео и выборка кадров. Генерация LTX не проверялась.',
 '11.07':'Проверен только монтаж готовых WAV. Генерация LTX не проверялась.',
 '13.04':'В графе проверен локальный переключатель строк. Испытание llama.cpp через CLI описано отдельно.',
 '04.06':'Нужен комплект Krea 2: диффузионная модель RAW, совместимый текстовый энкодер, VAE и адаптер ускорения. Проверьте память до загрузки.',
 '04.10':'Нужны совместимые веса Qwen-Image 2.1, VAE и энкодер. Проверьте требования к памяти и размер выходного изображения.',
 '04.11':'RAW с адаптером ускорения и нативный Turbo — разные варианты. Стартовая схема требует указанный комплект Krea 2 и запас памяти.',
 '05.10':'Внимание: Run запустит обучение и запись LoRA. Только в своей тестовой среде. Не запускайте для проверки загрузки файла.',
 '07.06':'Два детектора могут запрашивать дополнительные файлы при первом запуске. Проверьте кэш и правила пакета до Run.',
 '08.07':'Ultimate SD Upscale: нужен установленный код, веса масштабирования и память на диффузию по плиткам.',
 '08.09':'Нужны Impact Pack и Subpack с доверенными весами детектора. Наличие класса не проверяет совпадение детектора с рисунком.',
 '10.06':'Полная сборка LTX-2.5 для видео и звука. Проверьте весовые файлы, длину и запас памяти перед запуском.',
 '10.08-ltx':'Ветка LTX с исходной картинкой. Для пробы кадрирования без весов используйте 10.08-crop.',
 '10.09':'Два опорных кадра для LTX. Не запускайте без совместимых компонентов и подходящего объёма памяти.',
 '13.03':'Нужны LLM Session и совместимая библиотека GGUF. Проверьте хранение истории. Дайте тесту собственный ID и не используйте рабочий разговор.'}
PACKS={'comfyui_controlnet_aux':'comfyui_controlnet_aux','ComfyUI-Impact-Pack':'Impact Pack','ComfyUI-Impact-Subpack':'Impact Subpack','ComfyUI_UltimateSDUpscale':'Ultimate SD Upscale','comfyui-llm-session':'LLM Session','nightpost_lab':'nightpost_lab · исходник в tools/extension'}


def describe(k,row,fact,ports):
    modules=list(dict.fromkeys(ports[c]['module'].split('.',1)[1] for c in row['classes'] if ports[c]['module'].startswith('custom_nodes.')))
    packs=[PACKS.get(m,m) for m in modules];warnings=[]
    if fact.get('missing'):
        warnings.append('На стенде не было всех указанных файлов модели. Ожидается предупреждение загрузчика. Сверьте семейство и выберите свои совместимые файлы до Run.')
    if k in MANUAL:warnings.append(MANUAL[k])
    if row['tag']=='extension':warnings.append('Работает только с учебным расширением в отдельной копии ComfyUI. Оно не установлено автоматически.')
    if k=='06.09':warnings.append('my-sdxl-inpaint.safetensors — условное имя полного специализированного чекпойнта, не рекомендация к скачиванию.')
    if k in ('12.01','12.06','12.08'):warnings.append('Дождитесь загрузки объекта в окне 3D. Временные снимки создаются в браузере при Run.')
    return dict(packs=packs,warnings=warnings,ran=bool(fact['ran']),missing=list(dict.fromkeys(v['file'] for v in fact.get('missing',[]))),where=fact.get('runtime',''),outputs=[{'ext':o['ext'],'size':o.get('size')}for o in fact.get('outputs',[])])


def toolfiles():
    return sorted(str(p.relative_to(ROOT)) for p in (ROOT/'tools').rglob('*') if p.is_file() and not p.is_symlink() and (p.suffix in ('.py','.txt','.md','.csv','.json','.toml') or p.name=='LICENSE') and not any(a.startswith('.') or a in ('__pycache__','np-runs') for a in p.relative_to(ROOT).parts))


def index(model):
    out=['# Уроки «Ночной почты»','', '[Начало](README.md) · [Интерактивная версия](START.html) · [Проверка графов](CHECKS.md) · [Тетрадь](WORKBOOK.md)','', 'Для чтения в ComfyUI есть два вида файлов. Рабочие схемы в `book/workflows/` содержат ноды, а `book/cards/` содержит только текст и переходы без Run. Для некоторых заданий нужно смотреть шаблон, использовать свой исходник или запускать внешнюю программу.','']
    for c in model['chapters']:
        out.extend([f"## {c['id']} · {c['title']}",'',c['goal'],''])
        for g in c['groups']:
            out.extend(['### '+g['title'],''])
            for k in g['items']:
                x=model['rows'][k];data=[f"[{v}]({model['graphs'][v]['path']})" for v in x.get('graphs',[])]
                if 'card' in x:data.append('[Карточка]('+x['card']+')')
                out.append(f"- [{k} · {x['title']}](book/lessons/{k}.md) · {x['minutes']} мин · "+' · '.join(data))
            out.append('')
    return '\n'.join(out)+'\n'


def resources(model):
    table=io.StringIO();w=csv.writer(table,delimiter=';',lineterminator='\n');w.writerow(['Урок','Тема','Артефакт','Файл','Проверка','Исходники','Веса по графу','Расширения','Что учитывать','SHA-256'])
    for k,r in model['rows'].items():
        if 'card'in r:w.writerow([k,r['title'],'Текстовая карточка',r['card'],'Без Run',' | '.join(r['files']),'','','Требования к занятию смотрите в тексте',digest(ROOT/r['card'])])
        for gid in r.get('graphs',[]):
            g=model['graphs'][gid];a=model['audit'][gid];w.writerow([k,r['title'],gid,g['path'],model['verified'][gid],' | '.join(g['inputs']),' | '.join(g['weights']),' | '.join(a['packs']),' '.join(a['warnings']),g['sha256']])
    return '\ufeff'+table.getvalue()


def workbook(model):
    out=['# Ночная почта · рабочая тетрадь','','[К урокам](LESSONS.md) · [Интерактивный журнал](START.html#journal)','', 'Работайте с копией. Отметьте, что сделали сами, а что только разобрали. Если на вашем стенде нет весов, запишите наблюдения по примеру и пометьте «только разбор». Для вывода о собственной генерации понадобится отдельный запуск.', '', '## Формат записи','','- Установка и версии. Названия ресурсов и права на входы. Без паролей, ключей и личных путей.','- Что именно проверяю? Какой результат опровергнет моё предположение?','- База: граф, вход, параметры, seed и режим после генерации. Для неслучайного опыта — ожидаемые значения.','- Изменение, результат, файл. Один параметр за раз, если это не явно названное сравнение целых схем.','- Моя ошибка, первая проверка и наблюдаемое подтверждение исправления.','- Как перенесу приём на другой вход?','', '## Дневник по урокам','']
    for c in model['chapters']:
        out+=['### '+c['id']+' · '+c['title'],'']
        for k in c['items']:
            x=model['rows'][k];out.extend([f"- [ ] [{k} · {x['title']}](book/lessons/{k}.md)",f"  - Проверка: {x['check']}",f"  - Перенос: {x['transfer']}",'  - Мой файл / вывод:',''])
    return '\n'.join(out)+'\n'


def routes(model):
    out=['# Маршруты','', '[К началу](README.md) · [Все уроки](LESSONS.md)','', 'Ориентиры включают ручную работу, без загрузки моделей, длительных запусков и согласований. Разбивайте маршрут на занятия по реальному времени. Пропускайте знакомое, только если уже проходите проверку этого урока.','']
    for n,r in enumerate(model['routes'],1):
        minutes=sum(model['rows'][i]['minutes'] for i in r['items']);out+=[f"## R{n:02} · {r['title']}",'',r['note'],'',f"Ориентир: {minutes//60} ч {minutes%60} мин. Требования: "+', '.join(r['assets'])+'.','',f"[Открыть маршрут в учебнике](START.html#r/{r['id']})",'']
        for idx,i in enumerate(r['items'],1):
            row=model['rows'][i];out.append(f"{idx}. [{i} · {row['title']}](book/lessons/{i}.md) · {row['minutes']} мин")
        out.append('')
    return '\n'.join(out)+'\n'


def summaries(model,check=False):
    for filename,fun in [('LESSONS.md',index),('WORKBOOK.md',workbook),('ROUTES.md',routes),('WORKFLOWS.csv',resources)]:store(ROOT/filename,fun(model),check)
