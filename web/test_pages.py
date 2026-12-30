"""Exercise the v1.0 web edition through public controls at the project URL."""
from __future__ import annotations

import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import shutil
from urllib.parse import urlsplit
from zipfile import ZipFile

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://choochelol.github.io/comfyui-guide-ru/'


def receive(page, element):
    with page.expect_download(timeout=60000) as event:
        element.click()
    download = event.value
    buf = download.path().read_bytes()
    download.delete()
    return download.suggested_filename, buf


def play_sample(page, kind):
    player = page.locator('.player').first
    media = player.locator(kind)
    player.get_by_role('button', name=re.compile('^Воспроизвести')).click()
    # The play event switches the label even if the HTTP response is still pending.
    # Wait for decoded media and an advancing clock before using the pause control.
    media.evaluate('''el => new Promise((resolve, reject) => {
      const limit = performance.now() + 18000;
      function check() {
        if (el.error) return reject(new Error(el.error.message));
        if (el.readyState >= 2 && el.currentTime > 0.05 &&
            (el.tagName !== 'VIDEO' || el.videoWidth > 0)) return resolve(true);
        if (performance.now() > limit) return reject(new Error('No media playback'));
        requestAnimationFrame(check);
      }
      check();
    })''')
    player.get_by_role('button', name=re.compile('^Пауза')).click()
    expect(media).to_have_js_property('paused', True)
    assert media.evaluate('el => !el.error && el.currentTime > 0')


def main(url, folder):
    if not __debug__:
        raise SystemExit('Run without -O')
    errors, requests = [], []
    expected = (folder / 'index.html').read_bytes() if folder else None
    lesson = 'book/workflows/00/00.03.json'
    expected_json = (ROOT / 'workshop' / lesson).read_bytes()
    marker = 'Журнал: проверка границы выгрузки 5e31b'
    results = {}
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which('chromium'), headless=True)
        context = browser.new_context(accept_downloads=True, viewport={'width': 1440, 'height': 950})
        page = context.new_page()
        page.set_default_timeout(20000)
        page.on('pageerror', lambda e: errors.append(str(e)[:140]))
        page.on('console', lambda m: errors.append(m.text[:140]) if m.type == 'error' else None)
        page.on('response', lambda r: errors.append('HTTP ' + str(r.status)) if r.status >= 400 else None)
        page.on('request', lambda r: requests.append((r.method, r.url)) if r.url.startswith(('http:', 'https:')) else None)
        response = page.goto(url, wait_until='load', timeout=65000)
        assert response.ok and response.url == url
        html = response.body()
        if expected is not None:
            assert html == expected, 'Unexpected deployed HTML revision'
        results['index'] = hashlib.sha256(html).hexdigest()
        page.get_by_role('heading', name='Ночная почта', exact=True).wait_for()
        page.locator('.cover img').evaluate('img => img.decode()')
        assert page.get_by_role('link', name='Учебник офлайн · HTML').get_attribute('href').endswith('/v1.0/START.html')
        page.get_by_role('link', name='Начать · 00.03').click()
        expect(page).to_have_url(url + '#00.03')
        page.get_by_role('heading', name='Первый PNG без нейросети').wait_for()
        name, buf = receive(page, page.get_by_role('button', name='Скачать JSON · 00.03', exact=True))
        assert name == '00.03.json' and buf == expected_json
        page.get_by_text('Проследить связи · 00.03 ·', exact=False).first.click()
        expect(page.get_by_role('combobox', name='Выбрать ноду · 00.03')).to_be_visible()
        page.get_by_label('Запись в журнале · 00.03').fill(marker)
        page.locator('#complete').click()
        page.reload()
        expect(page.get_by_label('Запись в журнале · 00.03')).to_have_value(marker)
        expect(page.locator('#complete')).to_have_attribute('aria-pressed', 'true')
        name, buf = receive(page, page.get_by_role('button', name='Все файлы урока · ZIP'))
        assert name == 'NightPost-00.03.zip'
        with ZipFile(io.BytesIO(buf)) as z:
            assert z.testzip() is None and z.read(lesson) == expected_json
            assert 'lessons/00.03.txt' in z.namelist() and marker.encode() not in buf
            results['lesson_files'] = len(z.namelist())
        page.get_by_role('link', name='Журнал', exact=True).first.click()
        name, buf = receive(page, page.get_by_role('button', name='Скачать журнал JSON'))
        assert json.loads(buf)['state']['note']['00.03'] == marker
        page.get_by_role('searchbox', name='Поиск по урокам').fill('02.03')
        page.locator('main a[href="#02.03"]').first.click()
        page.get_by_role('button', name='Показать CFG 7', exact=True).click()
        expect(page.locator('#cfgview')).to_contain_text('CFG 7')
        page.locator('#cfgview img').evaluate('img => img.decode()')
        page.goto(url + '#r/start')
        name, buf = receive(page, page.get_by_role('button', name='Материалы маршрута · ZIP'))
        assert name == 'NightPost-route-start.zip'
        with ZipFile(io.BytesIO(buf)) as z:
            assert z.testzip() is None and z.read(lesson) == expected_json
            assert sorted(k for k in z.namelist() if k.startswith('lessons/')) == [f'lessons/00.0{i}.txt' for i in range(1, 5)]
            results['route_files'] = len(z.namelist())
        for topic, kind in [('10.14', 'video'), ('11.02', 'audio')]:
            page.goto(url + '#' + topic)
            expect(page).to_have_title(re.compile('^' + re.escape(topic)))
            play_sample(page, kind)
            results[kind] = 'played and paused'
        context.close()
        # A new reader can open a direct lesson URL, with no inherited storage.
        phone = browser.new_context(viewport={'width': 375, 'height': 812}, has_touch=True,
                                    is_mobile=True, color_scheme='dark', user_agent=pw.devices['Pixel 5']['user_agent'])
        p = phone.new_page()
        p.on('pageerror', lambda e: errors.append(str(e)[:140]))
        p.on('request', lambda r: requests.append((r.method, r.url)) if r.url.startswith(('http:', 'https:')) else None)
        p.goto(url + '#00.03', timeout=60000)
        expect(p.locator('#memo')).to_have_value('')
        p.get_by_role('combobox', name='Раздел или урок').select_option('00.04')
        p.get_by_role('button', name='Перейти', exact=True).tap()
        expect(p).to_have_title(re.compile(r'^00\.04'))
        assert p.evaluate('innerWidth === 375 && document.documentElement.scrollWidth <= innerWidth')
        phone.close()
        browser.close()
    assert all(method == 'GET' and target.startswith(url) and not urlsplit(target).query for method, target in requests)
    assert not errors, errors[:4]
    results.update(requests=len(requests), browser_errors=len(errors), remote_writes=0)
    print(json.dumps(results, ensure_ascii=False))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url', default=BASE)
    parser.add_argument('--compare', type=Path, help='Directory with the expected index.html')
    args = parser.parse_args()
    main(args.url.rstrip('/') + '/', args.compare)
