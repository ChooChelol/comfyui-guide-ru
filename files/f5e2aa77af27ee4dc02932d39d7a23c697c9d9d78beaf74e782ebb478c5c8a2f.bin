"""Ночная почта: два фиксированных графа для локального ComfyUI 0.46.0."""
import argparse
from contextlib import suppress
import hashlib
import http.client
import io
import json
from pathlib import Path
import re
import socket
import time
from urllib.parse import urlencode
import uuid

from PIL import Image

HOST, PORT = '127.0.0.1', 8188
LIMIT = 8 * 1024 * 1024
SIZES = {'480x320': (480, 320), '240x160': (240, 160)}
ROOT = Path('np-runs')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def graph(size, prefix, image=None):
    w, h = SIZES[size]
    if image is None:
        nodes = {'1': {'class_type': 'EmptyImage', 'inputs': {
            'width': w, 'height': h, 'batch_size': 1, 'color': 0xAD3040}}}
        source = '1'
    else:
        nodes = {'1': {'class_type': 'LoadImage', 'inputs': {'image': image}},
                 '2': {'class_type': 'ImageScale', 'inputs': {
                     'image': ['1', 0], 'upscale_method': 'area',
                     'width': w, 'height': h, 'crop': 'disabled'}}}
        source = '2'
    nodes['3'] = {'class_type': 'SaveImage', 'inputs': {
        'images': [source, 0], 'filename_prefix': prefix}}
    return nodes


def request(path, body=None, mime='application/json'):
    # HTTPConnection не использует системный прокси и не следует Location.
    method = 'GET' if body is None else 'POST'
    print(method, path, flush=True)
    conn = http.client.HTTPConnection(HOST, PORT, timeout=8)
    try:
        conn.request(method, path, body, {'Content-Type': mime} if body else {})
        reply = conn.getresponse()
        raw = reply.read(LIMIT + 1)
        require(len(raw) <= LIMIT, 'Ответ больше 8 МиБ')
        if reply.status == 400 and path == '/prompt':
            return {**json.loads(raw), 'http_error': 400}
        require(reply.status == 200, f'HTTP {reply.status}; переходы запрещены')
        if path.startswith('/view?'):
            require(reply.headers.get_content_type() == 'image/png', 'Ожидался image/png')
            return raw
        return json.loads(raw)
    finally:
        conn.close()


def check(missing=False):
    version = request('/system_stats')['system']['comfyui_version']
    models = request('/models')
    require(isinstance(models, list), 'Нет списка категорий')
    print(f'ComfyUI {version}; категорий моделей: {len(models)}; веса не нужны')
    classes = {'EmptyImage': dict(width='INT', height='INT', batch_size='INT', color='INT'),
               'LoadImage': dict(image=list),
               'ImageScale': dict(image='IMAGE', upscale_method=list, width='INT', height='INT', crop=list),
               'SaveImage': dict(images='IMAGE', filename_prefix='STRING')}
    if missing:
        classes['NP_Missing_Example'] = {}
    for name, fields in classes.items():
        schema = request('/object_info/' + name).get(name)
        require(schema, f'Нет класса {name}')
        actual = schema['input']['required']
        require(fields.keys() == actual.keys(), f'{name}: изменились обязательные поля')
        for field, kind in fields.items():
            value = actual[field][0]
            require(isinstance(value, list) if kind is list else value == kind,
                    f'{name}.{field}: другой тип')
        if name == 'ImageScale':
            require('area' in actual['upscale_method'][0] and 'disabled' in actual['crop'][0],
                    'Нет area или disabled')
        if name == 'SaveImage':
            require(schema['output_node'], 'SaveImage не выходная нода')
        else:
            require(schema['output'][0] == 'IMAGE', f'{name}: выход 0 не IMAGE')
        print(name, ', '.join(fields))
    require(version == '0.46.0', 'Проверьте поддержку клиентского prompt_id в этой версии')


def png(data, expected=None):
    require(len(data) <= LIMIT, 'PNG больше 8 МиБ')
    with Image.open(io.BytesIO(data), formats=['PNG']) as im:
        require(max(im.size) <= 2048 and im.n_frames == 1, 'Нужен один кадр до 2048×2048')
        require(not expected or im.size == expected, f'Размер {im.size}, ожидался {expected}')
        im.verify()
    with Image.open(io.BytesIO(data)) as im:
        im.load()
        return im.size


def upload(data, name):
    sep = uuid.uuid4().hex
    head = (f'--{sep}\r\nContent-Disposition: form-data; name="overwrite"\r\n\r\nfalse\r\n'
            f'--{sep}\r\nContent-Disposition: form-data; name="image"; filename="{name}"\r\n'
            'Content-Type: image/png\r\n\r\n')
    body = head.encode() + data + f'\r\n--{sep}--\r\n'.encode()
    reply = request('/upload/image', body, 'multipart/form-data; boundary=' + sep)
    require(reply['type'] == 'input' and reply['subfolder'] == '' and
            re.fullmatch(re.escape(name[:-4]) + r'(?: \([0-9]+\))?\.png', reply['name']),
            'Неожиданное имя входа')
    return reply['name']


def listen(client_id):
    print('WS /ws?clientId=' + client_id)
    try:
        from websockets.sync.client import connect  # необязательный websockets 15.x
        # Передаём уже подключённый сокет: никаких прокси из окружения.
        sock = socket.create_connection((HOST, PORT), timeout=3)
        try:
            return connect(f'ws://{HOST}:{PORT}/ws?clientId={client_id}', sock=sock,
                           proxy=None, open_timeout=3, close_timeout=1, max_size=LIMIT)
        except Exception:
            sock.close()
            raise
    except Exception:
        print('WS недоступен; сверка по истории')
        return None


def observe(ws, pid):
    # Событие — подсказка, а не доказательство записи файла.
    try:
        end = time.monotonic() + 4
        while time.monotonic() < end:
            msg = ws.recv(timeout=1)
            if not msg:
                break
            if isinstance(msg, bytes):
                continue
            event = json.loads(msg)
            if not isinstance(event, dict) or not isinstance(event.get('data'), dict):
                continue
            if event['data'].get('prompt_id') != pid:
                continue
            if event['type'] in ('execution_success', 'execution_interrupted', 'execution_error'):
                print('WS:', event['type'])
                return
    except Exception:
        print('Обрыв WS; сверка по истории')


def queue(pid=None):
    state = request('/queue')
    for key in ('queue_running', 'queue_pending'):
        rows = state[key]
        require(isinstance(rows, list), 'Неизвестный формат очереди')
        if pid is None:
            require(not rows, 'Очередь занята; отправка отменена')
        elif any(row[1] == pid for row in rows):
            return key
    return None


def write(path, obj):
    with path.open('x', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def fetch(folder, job, record):
    status = record['status']
    require(status['status_str'] == 'success' and status['completed'] is True,
            'История: ошибка выполнения, прерывание или незавершённое задание')
    images = record['outputs']['3']['images']
    require(len(images) == 1, 'Ожидался один результат SaveImage')
    item = images[0]
    prefix = job['prefix']
    require(item['type'] == 'output' and item['subfolder'] == '' and
            re.fullmatch(re.escape(prefix) + r'_[0-9]{5,}_\.png', item['filename']),
            'Чужой результат или неожиданный путь')
    query = urlencode({k: item[k] for k in ('filename', 'subfolder', 'type')})
    data = request('/view?' + query)
    png(data, SIZES[job['size']])
    target = folder / (prefix + '.png')
    if target.exists():
        require(target.read_bytes() == data, 'Локальная копия отличается; не перезаписываю')
    else:
        with target.open('xb') as f:
            f.write(data)
    print('Готово:', target, job['size'])


def recover(folder, attempts=1):
    job = json.loads((folder / 'job.json').read_text(encoding='utf-8'))
    pid = job['prompt_id']
    require(str(uuid.UUID(pid)) == pid and job['prefix'] == 'NP_' + uuid.UUID(pid).hex,
            'Повреждён журнал')
    print('prompt_id:', pid, 'префикс:', job['prefix'])
    for i in range(attempts):
        record = request('/history/' + pid).get(pid)
        if record is not None:
            return fetch(folder, job, record)
        if i + 1 < attempts:
            time.sleep(1)
    active = queue(pid)
    if active:
        raise ValueError('Задание в очереди: ' + active + '; позже повторите только recover')
    # Задание могло завершиться между снимками истории и очереди.
    record = request('/history/' + pid).get(pid)
    if record is not None:
        return fetch(folder, job, record)
    raise ValueError('Статус неизвестен; сверьте UUID и output по префиксу вручную, POST не повторяйте')


def run(args):
    if args.command == 'check':
        return check(args.missing)
    require(re.fullmatch('[a-zA-Z0-9_-]{1,48}', args.id), 'ID: 1–48 букв ASCII, цифр, _ или -')
    if args.command == 'recover':
        return recover(ROOT / args.id)
    data = None
    if args.command != 'empty':
        require(args.png.is_file(), 'Нет файла PNG')
        with args.png.open('rb') as f:
            data = f.read(LIMIT + 1)
        print('Вход:', png(data))
    series = args.command == 'series'
    sizes = list(SIZES) if series else [args.size]
    upload_name = 'NP_' + uuid.uuid4().hex + '.png' if data else None
    jobs = []
    for size in sizes:
        local = args.id + '-' + size if series else args.id
        require(len(local) <= 48, 'Сократите ID серии до 40 знаков')
        pid = uuid.uuid4()
        job = dict(id=local, size=size, prompt_id=str(pid), prefix='NP_' + pid.hex,
                   client_id=str(uuid.uuid4()), input_name=upload_name,
                   sha256=hashlib.sha256(data).hexdigest() if data else None)
        jobs.append(job)
        if not args.submit:
            print('План без сети:', local, json.dumps(graph(size, job['prefix'], upload_name), indent=2))
    if not args.submit:
        return
    require(not any((ROOT / j['id']).exists() for j in jobs), 'ID уже есть; используйте recover')
    check()
    image = None
    for job in jobs:
        queue()
        folder = ROOT / job['id']
        folder.mkdir(parents=True)
        write(folder / 'job.json', job)
        print('ID:', job['id'], 'prompt_id:', job['prompt_id'], 'префикс:', job['prefix'], flush=True)
        if data and not image:
            image = upload(data, upload_name)
            names = request('/object_info/LoadImage')['LoadImage']['input']['required']['image'][0]
            require(image in names, 'LoadImage не видит загруженный файл')
            queue()
        nodes = graph(job['size'], job['prefix'], image)
        write(folder / 'api.json', nodes)
        payload = dict(prompt=nodes, client_id=job['client_id'], prompt_id=job['prompt_id'])
        ws = listen(job['client_id']) if data and not args.poll else None
        try:
            reply = request('/prompt', json.dumps(payload).encode())
            write(folder / 'reply.json', reply)
            require('http_error' not in reply and not reply.get('node_errors'),
                    'Валидация: проверьте node_errors и error в reply.json, затем историю')
            require(reply['prompt_id'] == job['prompt_id'], 'Другой prompt_id; проверьте reply.json')
            print('Принято, результат ещё не проверен')
            if ws:
                observe(ws, job['prompt_id'])
        finally:
            if ws:
                with suppress(Exception):  # сбой закрытия не отменяет проверку истории
                    ws.close()
        recover(folder, attempts=15)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    commands = parser.add_subparsers(dest='command', required=True)
    for cmd in ('check', 'empty', 'resize', 'series', 'recover'):
        sub = commands.add_parser(cmd, allow_abbrev=False)
        if cmd == 'check':
            sub.add_argument('--missing', action='store_true', help='проверить отсутствующий класс')
            continue
        sub.add_argument('id', help='локальный ID строки или серии')
        if cmd == 'recover':
            continue
        if cmd != 'empty':
            sub.add_argument('png', type=Path)
            sub.add_argument('--poll', action='store_true', help='без WebSocket')
        if cmd == 'resize':
            sub.add_argument('--size', choices=SIZES, default='480x320')
        else:
            sub.set_defaults(size='480x320')
        sub.add_argument('--submit', action='store_true', help='разрешить отправку на локальный сервер')
    try:
        run(parser.parse_args(argv))
    except (OSError, ValueError, KeyError, TypeError, IndexError, AttributeError, SyntaxError,
            http.client.HTTPException, Image.DecompressionBombError) as error:
        parser.exit(1, f'Стоп: {error}. Автоповтора нет.\n')


if __name__ == '__main__':
    main()