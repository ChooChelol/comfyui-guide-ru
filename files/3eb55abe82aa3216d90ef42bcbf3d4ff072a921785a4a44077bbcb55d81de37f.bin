"""13.06 · Зрение через llama.cpp. Только четыре известных PNG, localhost и явный --send.

Скопируйте вместе с local_draft.py, сохраняя структуру tools/ и assets/.
Без --send строит план и проверяет вход, сеть не использует. Не нода ComfyUI.
"""
import argparse
import base64
import hashlib
import http.client
import json
from pathlib import Path
import sys

import local_draft as client

SAMPLES = {
    'product': '7dfda47d561c7a5fe8a353b80e3feaad1ddb28b0bb6c6316afa7e50fa6142da0',
    'label': '64000ca74b4cde600b01f4517a22856c6c2845d20cf923662196a3bf1e760c33',
    'archive': 'dfb9a018ded780199d4e453f39209b7bef73f067ca2f09243b283b8bcf51a9d5',
    'mira': '5beaa52182dcd2979429aff950c8ff6217b9dc2991590ca1675100187ed8cc42',
}
ASSETS = Path(__file__).resolve().parents[1] / 'assets'
QUESTION = ('List only visible things. Count people. What object is present and what letters can you '
            'actually read? If anything is hidden or unclear, say so. Reply in one short sentence.')


def build(sample, model):
    # Не подсказываем ответ именем файла. data: содержит байты, серверу не нужен путь к PNG.
    content = []
    if sample != 'control':
        if sample not in SAMPLES:
            raise ValueError('Выберите один из учебных примеров.')
        f = ASSETS / ('NP-' + sample + '.png')
        if not f.is_file() or f.is_symlink() or f.stat().st_size > 2 * 1024**2:
            raise ValueError('Нужен оригинал учебного PNG из assets.')
        with f.open('rb') as stream:
            raw = stream.read(2 * 1024**2 + 1)
        if hashlib.sha256(raw).hexdigest() != SAMPLES[sample]:
            raise ValueError('Учебный PNG изменён. Отправка запрещена.')
        url = 'data:image/png;base64,' + base64.b64encode(raw).decode('ascii')
        content.append({'type': 'image_url', 'image_url': {'url': url}})
    content.append({'type': 'text', 'text': QUESTION})
    return {'model': model, 'stream': False, 'max_tokens': 128, 'temperature': 0,
            'messages': [{'role': 'user', 'content': content}]}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument('sample', choices=[*SAMPLES, 'control'], help='control — тот же вопрос без изображения')
    p.add_argument('--model', default='nightpost', help='идентификатор из /v1/models')
    p.add_argument('--timeout', type=int, default=120)
    p.add_argument('--send', action='store_true', help='один запрос с выбранным примером своему серверу')
    args = p.parse_args(argv)
    try:
        body = build(args.sample, args.model)
        label = 'без изображения' if args.sample == 'control' else 'PNG ' + SAMPLES[args.sample][:12]
        if not args.send:
            print('План без сети:', label, '→ 127.0.0.1:8080 · модель', args.model)
            print(QUESTION)
            return 0
        if args.model not in client.available(args.timeout):
            raise ValueError('нет такой модели в /v1/models')
        response = client.request('/v1/chat/completions', args.timeout, body)
        answer = client.extract(response)
        # Выводим как данные. Сетевой успех ещё не подтверждает достоверность описания.
        print(json.dumps({'sample': args.sample, 'image': SAMPLES.get(args.sample),
                          'finish': response['choices'][0]['finish_reason'], 'answer': answer},
                         ensure_ascii=False))
        return 0
    except (OSError, ValueError, http.client.HTTPException, RecursionError) as e:
        msg = str(e) if type(e) is ValueError else type(e).__name__
        print('Стоп:', msg[:160], 'Автоповтора нет. Проверка зрения не засчитана.', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
