"""Изменения от программы 0.2 к практикуму. Применяются только при импорте оглавления.

Стабильный числовой адрес не задаёт учебный порядок. Для читателя без выделенного
маршрута и для каждой ветки строим устойчивую сортировку с учётом зависимостей.
"""
from copy import deepcopy


def order(rows, sequence, *, full=False):
    seen=set(); path=[]; active=set(); selected=set(sequence)
    def visit(k):
        if k in seen:return
        if k not in rows or k in active:raise ValueError('Неизвестный урок или цикл: '+k)
        active.add(k)
        row=rows[k]
        for dep in row['pre']:visit(dep)
        if row['one']:
            choices=[x for x in row['one'] if x in selected]
            if not full and len(choices)!=1:raise ValueError('Выберите ровно одну ветку: '+k)
            for dep in choices:visit(dep)
        active.remove(k);seen.add(k);path.append(k)
    for id in sequence:visit(id)
    return path


def updated(source):
    d=deepcopy(source);rows=d['rows']
    d['version']='1.0'
    d['summary']='Практикум «Ночная почта»: уроки, редакторские графы и проверяемые опыты.'
    for key in ('01.10','01.12'):
        rows[key].update(pre=['00.04'],res='0')
    rows['02.09']['task']='Из сетки 02.08 выберите два режима в одной строке или одном столбце: меняется только один параметр. Повторите пару на общей серии seed и перемешайте превью. В приложенной схеме один Run на seed даёт два PNG.'
    rows['02.10']['pre']=['02.03','02.06','02.11']
    rows['02.14']['task']='Сохраните латент через SaveLatent. В схеме A ищите step12*.latent в output/NightPost/02-14-a/. Скопируйте свой файл в корень input, обновите список LoadLatent и продолжите с той же границы.'
    rows['03.12']['pre']=['03.04','03.09']
    rows['16.07']['task']='Сравните четыре сочетания: без фразы и с ней, при LoRA 0/0 и при включённой LoRA. Словом активации называйте только документированный триггер. Определите рабочий диапазон и проблемный сценарий.'
    rows['16.07']['check']='Есть четыре ячейки, версия, база, источник, права и ограничения. Эффект обычной фразы отделён от проверки триггера. Чужие веса не приложены без разрешения.'
    rows['16.08']['check']='Сохранённый текст даёт картинку в отдельном графе без узлов LLM. Отказ сервиса проверяйте отдельно. Имена и скрытые данные референса в экспорт не попали.'
    d['study_order']=order(rows,list(rows),full=True)
    for key in d['study_order']:
        row=rows[key]
        for label,forbidden in [('zero',set('12')),('simple',set('2*+'))]:
            row[label]=(not forbidden.intersection(row['res']) and all(rows[x][label] for x in row['pre']) and (not row['one'] or any(rows[x][label] for x in row['one'])))
    for r in d['routes']:
        if r['id']=='llamacpp':
            r['note']='В 13.04 — текстовый клиент llama.cpp. Для 13.06 и 13.11 нужны зрительная модель, соответствующий проектор и отдельный клиент local_vision.py. Ручной разбор не заменяет проверку зрения.'
        if r['id']=='tuning':
            r['note']='Отделите эффекты seed, шагов, CFG и расписания. Сначала разделите проход в 02.11, затем диагностируйте ранний выход в 02.10. Выберите режим эскиза и финала.'
        r['items']=order(rows,r['items'])
        tags=set(''.join(rows[x]['res'] for x in r['items']))
        r['assets']=[d['resources'][k] for k in '12+*!' if k in tags]
        if not tags.intersection('12'):r['assets'].insert(0,d['resources']['0'])
    return d
