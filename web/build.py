"""Build GitHub Pages from the published, self-contained book. No network or GPU."""
from __future__ import annotations

import argparse
import base64
import gzip
from hashlib import sha256
from html import escape
import io
import json
from pathlib import Path
import re
import shutil
from zipfile import ZipFile

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BOOK = ROOT / 'workshop'
START = BOOK / 'START.html'
REPO = 'https://github.com/ChooChelol/comfyui-guide-ru'
SITE = 'https://choochelol.github.io/comfyui-guide-ru/'
MATERIALS = 'NightPost-materials.zip'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def replace(text, old, new):
    require(text.count(old) == 1, 'Unexpected edition: ' + old[:64])
    return text.replace(old, new)


def sums(file):
    return {path: h for h, path in (line.split('  ', 1) for line in file.read_text('utf-8').splitlines())}


def content_address(raw, extension):
    return f'files/{sha256(raw).hexdigest()}.{extension}'


def load_edition():
    raw = START.read_bytes()
    require(sha256(raw).hexdigest() == sums(ROOT / 'SHA256SUMS')['START.html'], 'START.html is not the published edition')
    opening = '<script type="application/json" id="payload">'
    head, body = raw.decode('utf-8').split(opening)
    payload, tail = body.split('</script>', 1)
    model = json.loads(payload)
    require(model['version'] == '1.0' and len(model['rows']) == 235, 'Unexpected course')
    return head + opening + '@@BOOK@@</script>' + tail, model


def extract(model, out):
    """Publish the exact approved resources, never a recursive copy of the author tree."""
    manifest = sums(BOOK / 'SHA256SUMS')
    (out / 'files').mkdir()
    for key, (mime, encoded, length) in model['files'].items():
        require(key in manifest and re.fullmatch(r'[A-Za-z0-9._/-]+', key), 'Invalid resource name')
        require(not key.startswith('/') and not any(p in ('', '.', '..') for p in key.split('/')), key)
        raw = base64.b64decode(encoded, validate=True)
        require(len(raw) == length and sha256(raw).hexdigest() == manifest[key], key)
        ext = Path(key).suffix[1:]
        if ext not in ('png', 'webp', 'flac', 'wav', 'mp4', 'json', 'glb'):
            ext = 'bin'
        url = content_address(raw, ext)
        if not (out / url).exists():
            (out / url).write_bytes(raw)
        model['files'][key] = [mime, url, length]
    # The small links on the home page don't need four full resolution images.
    model['thumbnails'] = {}
    for key in ('00.06-2', '02.03-6', '03.01-1', '12.01-1'):
        full = model['files']['book/plates/' + key + '.webp'][1]
        with Image.open(out / full) as image:
            image.thumbnail((180, 180), Image.Resampling.LANCZOS)
            thumb = io.BytesIO()
            image.save(thumb, format='WEBP', quality=82, method=6)
        raw = thumb.getvalue()
        url = content_address(raw, 'webp')
        (out / url).write_bytes(raw)
        model['thumbnails'][key] = url


def export_all(out, model):
    """One direct download, not hundreds of requests for the complete collection."""
    target = out / MATERIALS
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which('chromium'), headless=True)
        ctx = browser.new_context(offline=True, accept_downloads=True)
        page = ctx.new_page()
        try:
            page.goto(START.as_uri(), timeout=60000)
            with page.expect_download(timeout=60000) as event:
                page.get_by_role('button', name='Скачать все материалы · ZIP', exact=True).click()
            require(event.value.suggested_filename == MATERIALS, 'Unexpected archive name')
            event.value.save_as(target)
        finally:
            ctx.close()
            browser.close()
    with ZipFile(target) as archive:
        expected = set(model['files']) | {'lessons/' + key + '.txt' for key in model['rows']} | {'NODES.txt', 'README.txt'}
        require(len(archive.namelist()) == len(expected) and set(archive.namelist()) == expected, 'Unexpected ZIP contents')
        require(archive.testzip() is None, 'Invalid ZIP')
        for path, (_, url, _) in model['files'].items():
            require(archive.read(path) == (out / url).read_bytes(), path)
    require(target.stat().st_size < 50 * 1024**2, 'Review archive size before publishing')


def scripts(shell):
    # Reuse the published parser, navigation, ZIP manifest, player and journal.
    # Only the IO boundary changes; missing anchors fail the build, never silently drift.
    src = BOOK / 'src'
    lab = (src / 'lab.js').read_text('utf-8')
    reader = (src / 'reader.js').read_text('utf-8')
    network = (HERE / 'downloads.js').read_text('utf-8')
    require('</script' not in network.lower(), 'Invalid inline module')
    web_lab = replace(lab, lab[lab.index('function bytesOf('):lab.index('function zipFiles(')], '')
    web_lab = replace(web_lab, "bytes=typeof val==='string'?bytesOf(val):val", 'bytes=val')
    web_lab = replace(web_lab, 'function pack(id){', 'function packEntries(id){')
    web_lab = replace(web_lab, next(x for x in lab.splitlines() if 'const payload=zipFiles(entries)' in x), '  return entries;')
    web_lab = replace(web_lab, next(x for x in lab.splitlines() if 'if(el.dataset.pack)' in x), '   if(el.dataset.pack) requestDownload(el);')
    # Keep exported lessons identical; clarify the offline note in the hosted view only.
    web_lab = replace(web_lab, 'function linkLessons(s){', '''function linkLessons(s){
  s = s.replace('Просмотр этого учебника работает офлайн.', 'Для чтения без сети скачайте с главной страницы файл START.html.');''')
    shell = replace(shell, lab, web_lab)
    web = replace(reader, next(x for x in reader.splitlines() if x.startswith('const data=')), network)
    web = replace(web, next(x for x in reader.splitlines() if x.startswith('function grab(')), '')
    web = replace(web, 'if(t.load)grab(t.load)', 'if(t.load)requestDownload(b)')
    web = replace(web, "data('book/plates/'+img+'.webp')", 'D.thumbnails[img]')
    web = replace(web, '<img src="${data(fil)}"', '<img fetchpriority="high" src="${data(fil)}"')
    web = replace(web, "+'Ночная почта';for(const el", "+'Ночная почта · Практикум ComfyUI';for(const el")
    web = replace(web, "${packButton('all','Скачать все материалы · ZIP')}",
                  f'''<a class="btn primary" href="{MATERIALS}" download>${{icon('load')}}Скачать все материалы · ZIP</a>'''
                  f'''<a class="btn" href="{REPO}/releases/download/v1.0/START.html">Учебник офлайн · HTML</a>'''
                  f'''<a class="btn" href="{REPO}/releases/download/v1.0/ComfyUI-Workshop-RU-1.0.zip">Полное издание · ZIP</a></div>'''
                  f'''<div class="actions"><a class="btn" href="{REPO}" rel="noopener noreferrer" target="_blank">GitHub ↗</a>''')
    web = replace(web, 'В архиве будут графы, исходники, программы, замеры и текстовые уроки. Этот HTML и ваш журнал сохраняйте отдельно.',
                  'Материалы (48 МиБ) включают графы, примеры и тексты уроков. Для чтения без сети нужен HTML (64 МиБ). В полном издании (85 МиБ) есть и книга, и файлы проекта.')
    web = replace(web, 'Читать и сравнивать примеры можно без интернета.',
                  'На сайте иллюстрации и файлы загружаются по мере чтения. Для переноса записей между сайтом и офлайн-книгой используйте JSON в разделе «Журнал».')
    web = replace(web, 'Данные хранятся в этом браузере. При переносе HTML сохраните журнал отдельно.',
                  'Записи хранятся в этом браузере. Для переноса в офлайн-книгу или на другое устройство скачайте журнал в JSON и импортируйте его там.')
    return replace(shell, reader, web)


def metadata(shell, model):
    title = 'Ночная почта · Практикум ComfyUI на русском'
    desc = '235 уроков и 19 маршрутов: от первого PNG без модели до видео, 3D и собственных нод. Скачивайте графы ComfyUI и сравнивайте результаты.'
    image = SITE + model['files']['book/examples/00.06.png'][1]
    cover = model['files']['book/plates/00.06-2.webp'][1]
    meta = f'''<meta name="description" content="{escape(desc)}">
<meta name="referrer" content="no-referrer">
<link rel="canonical" href="{SITE}">
<meta property="og:locale" content="ru_RU"><meta property="og:type" content="website">
<meta property="og:title" content="{title}"><meta property="og:description" content="{escape(desc)}">
<meta property="og:url" content="{SITE}"><meta property="og:image" content="{image}">
<meta property="og:image:alt" content="Освещённый киоск под дождём из урока 00.06">
<meta name="twitter:card" content="summary_large_image">
<script>if (!location.hash || location.hash === '#home') {{
 const heroLink = document.createElement('link');
 heroLink.rel='preload'; heroLink.as='image'; heroLink.href='{cover}'; document.head.append(heroLink);
}}</script>'''
    shell = replace(shell, '<title>Ночная почта · Практикум ComfyUI</title>', f'<title>{title}</title>')
    shell = replace(shell, shell[shell.index('<meta name="description"'):shell.index('<link rel="icon"')], meta)
    fallback = (f'<noscript><h1>{title}</h1><p>Для интерактивной книги нужен JavaScript. '
                f'Без него можно <a href="{REPO}/blob/main/workshop/LESSONS.md">читать уроки на GitHub</a> '
                f'или <a href="{REPO}/releases/download/v1.0/ComfyUI-Workshop-RU-1.0.zip">скачать полное издание</a>.</p></noscript>')
    shell = replace(shell, shell[shell.index('<noscript>'):shell.index('</noscript>') + len('</noscript>')], fallback)
    shell = replace(shell, '</style>', '''
.search input{min-height:44px}
.actions + .actions{margin-top:12px}
button[aria-busy="true"]{cursor:progress}
</style>''')
    # Permit the three literal scripts and the bundled Pretext blob, not arbitrary inline JS.
    blocks = re.findall(r'<script(?: type="module")?>(.*?)</script>', shell, re.S)
    require(len(blocks) == 3, 'Unexpected scripts')
    hashes = ' '.join("'sha256-" + base64.b64encode(sha256(b.encode()).digest()).decode() + "'" for b in blocks)
    shell = replace(shell, "script-src 'unsafe-inline' blob:", f'script-src {hashes} blob:')
    shell = replace(shell, "img-src data: blob:; media-src data: blob:; connect-src 'none'",
                    "img-src 'self' data:; media-src 'self'; connect-src 'self'")
    return shell


def build(out):
    require(not out.is_symlink() and (not out.exists() or not any(p.name != '.git' for p in out.iterdir())),
            'Choose an empty directory or a fresh orphan worktree')
    out.mkdir(parents=True, exist_ok=True)
    shell, model = load_edition()
    extract(model, out)
    export_all(out, model)
    shell = metadata(scripts(shell), model)
    data = json.dumps(model, ensure_ascii=False, separators=(',', ':'))
    encoded = data.replace('<', r'\u003c').replace('>', r'\u003e').replace('&', r'\u0026')
    index = replace(shell, '@@BOOK@@', encoded).encode('utf-8')
    require(len(index) < 3 * 1024**2 and 'noindex' not in shell, 'Unexpected web entry point')
    (out / 'index.html').write_bytes(index)
    (out / '.nojekyll').write_bytes(b'')
    print(json.dumps({'lessons': len(model['rows']), 'routes': len(model['routes']),
                      'assets': len(model['files']), 'index': len(index),
                      'gzip': len(gzip.compress(index, mtime=0)), 'sha256': sha256(index).hexdigest(),
                      'materials_zip': (out / MATERIALS).stat().st_size}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination', type=Path, help='Empty directory for the static site')
    build(parser.parse_args().destination)
