"""13.04 · Нода V3 + CLI. Только свой сервер на loopback, ручной режим по умолчанию."""
import argparse
import http.client
import json
from math import isfinite

HOST='127.0.0.1'
PORT=8080
LIMIT=131072
DEFAULT='adult courier in a yellow raincoat, a red satchel, warm light at a teal kiosk, rainy evening'


def extract(data):
    if not isinstance(data,dict):raise ValueError('ожидался объект JSON')
    choices=data.get('choices')
    if not isinstance(choices,list) or not choices or not isinstance(choices[0],dict):raise ValueError('нет первого варианта')
    choice=choices[0]
    if choice.get('finish_reason')!='stop':raise ValueError('ответ не завершён: проверьте лимит и сервер')
    msg=choice.get('message');v=msg.get('content') if isinstance(msg,dict) and msg.get('role')=='assistant' else None
    if not isinstance(v,str) or not v.strip() or len(v)>2400:raise ValueError('нет итогового текста нужной длины')
    if '<think' in v.lower() or '</think>' in v.lower():raise ValueError('сначала отделите служебные поля')
    return v.strip()


def request(endpoint,timeout,body=None):
    # HTTPConnection не переходит по редиректам и не берёт системный прокси.
    if endpoint not in ('/v1/models','/v1/chat/completions'):raise ValueError('другой путь не поддерживается')
    if not isfinite(timeout) or not 1<=timeout<=120:raise ValueError('тайм-аут от 1 до 120 с')
    client=http.client.HTTPConnection(HOST,PORT,timeout=timeout)
    try:
        raw=json.dumps(body,ensure_ascii=False).encode() if body is not None else None
        client.request('POST' if raw else 'GET',endpoint,body=raw,headers={'Accept':'application/json','Content-Type':'application/json','Connection':'close'})
        reply=client.getresponse()
        if reply.status!=200:raise ValueError('локальный HTTP '+str(reply.status))
        data=reply.read(LIMIT+1)
        if len(data)>LIMIT:raise ValueError('неожиданно большой ответ')
        return json.loads(data.decode('utf-8'))
    finally:client.close()


def available(timeout=8):
    v=request('/v1/models',timeout)
    if not isinstance(v,dict) or not isinstance(v.get('data'),list):raise ValueError('нет списка моделей')
    return [x['id'] for x in v['data'] if isinstance(x,dict) and isinstance(x.get('id'),str) and x['id'].strip()]


def draft(brief,manual,model,timeout=30,send=False):
    if not manual.strip():raise ValueError('нужна запасная строка')
    if not send:return manual,'Ручная версия. Запрос не выполнялся.'
    if not 0<len(brief.strip())<=2000:return manual,'Ручная версия. Проверьте длину брифа.'
    try:
        if not model or model not in available(timeout):raise ValueError('имя не найдено в /v1/models')
        obj={'model':model,'stream':False,'max_tokens':128,'temperature':.2,'messages':[{'role':'system','content':'Rewrite the brief as one short visual prompt in English. Preserve the subject, colours and action. Output only the prompt.'},{'role':'user','content':brief}]}
        return extract(request('/v1/chat/completions',timeout,obj)),'Получен черновик. Прочитайте перед переносом.'
    except (ValueError,OSError,http.client.HTTPException,RecursionError) as e:
        detail=str(e) if type(e) is ValueError else type(e).__name__
        return manual,'Ручная версия. '+detail[:160]+'; повторного запроса нет.'


async def comfy_entrypoint():
    from comfy_api.latest import ComfyExtension, io
    class LocalDraft(io.ComfyNode):
        @classmethod
        def define_schema(cls):
            return io.Schema(node_id='NightPostLocalDraft',display_name='Ночная почта · локальный черновик',category='NightPost',inputs=[
                io.String.Input('brief',multiline=True,default='Курьерка в жёлтом плаще у киоска с красной сумкой.'),
                io.String.Input('manual',multiline=True,default=DEFAULT),io.String.Input('model',default='nightpost'),
                io.Int.Input('timeout',default=30,min=1,max=120),io.Boolean.Input('send',default=False)],
                outputs=[io.String.Output(display_name='draft'),io.String.Output(display_name='status')])
        @classmethod
        def execute(cls,brief,manual,model,timeout,send):
            return io.NodeOutput(*draft(brief,manual,model,timeout,send))
    class Extension(ComfyExtension):
        async def get_node_list(self):return [LocalDraft]
    return Extension()

if __name__=='__main__':
    p=argparse.ArgumentParser(description='Без флагов сеть не используется. Адрес 127.0.0.1:8080. Не вводите секреты.',allow_abbrev=False)
    g=p.add_mutually_exclusive_group();g.add_argument('--models',action='store_true');g.add_argument('--send',action='store_true')
    p.add_argument('--brief',default='Курьерка в жёлтом плаще ставит одну посылку на стойку киоска. Дождь за стеклом.');p.add_argument('--model',default='nightpost');p.add_argument('--timeout',type=int,default=30);p.add_argument('--manual',default=DEFAULT);a=p.parse_args()
    if a.models:
        try:print('\n'.join(available(a.timeout)))
        except (ValueError,OSError,http.client.HTTPException,RecursionError) as e:p.error('не удалось прочитать список: '+type(e).__name__)
    else:
        text,status=draft(a.brief,a.manual,a.model,a.timeout,a.send);print(status);print(text)
        if a.send and not status.startswith('Получен'):raise SystemExit(2)
