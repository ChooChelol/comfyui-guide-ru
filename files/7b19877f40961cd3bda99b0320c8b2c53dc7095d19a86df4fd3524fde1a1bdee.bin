"""Только фикстуры: HTTP и WebSocket заменены, настоящей очереди нет."""
from contextlib import redirect_stdout, redirect_stderr
import io
import json
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import patch, Mock

from PIL import Image
import client as c


def sample(size):
    out = io.BytesIO()
    Image.new('RGB', size, 'red').save(out, 'PNG')
    return out.getvalue()


class Offline(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.source = self.root / 'sample.png'
        self.source.write_bytes(sample((960, 640)))
        self.log = io.StringIO()
        self.calls = []
        self.posts = []
        self.ws = Mock()
        self.ws.recv.side_effect = [b'preview', '{"type":"execution_error","data":{"prompt_id":"other"}}', OSError()]
        self.mode = ''
        for p in (patch.object(c, 'ROOT', self.root), patch.object(c, 'request', self.fake),
                  patch.object(c, 'listen', lambda cid: self.calls.append('ws') or self.ws),
                  patch.object(c, 'check'), patch.object(c.time, 'sleep'),
                  patch.object(c.socket, 'create_connection', side_effect=AssertionError('Сеть запрещена'))):
            p.start()
            self.addCleanup(p.stop)

    def cli(self, *args, error=0):
        with redirect_stdout(self.log), redirect_stderr(self.log):
            if not error:
                c.main(list(map(str, args)))
            else:
                with self.assertRaises(SystemExit) as exc:
                    c.main(list(map(str, args)))
                self.assertEqual(exc.exception.code, error)

    def fake(self, path, body=None, mime=None):
        self.calls.append(path)
        if path == '/queue':
            if self.mode == 'pending':
                return {'queue_running': [], 'queue_pending': [[1, self.pid]]}
            return {'queue_running': [[1, 'other']] if self.mode == 'busy' else [], 'queue_pending': []}
        if path == '/upload/image':
            self.assertIn(b'\r\nfalse\r\n', body)
            self.assertIn(self.source.read_bytes(), body)
            self.name = re.search(rb'filename="(.*?)\.png"', body)[1].decode() + ' (1).png'
            return dict(name=self.name, type='input', subfolder='')
        if path == '/object_info/LoadImage':
            return {'LoadImage': {'input': {'required': {'image': [[self.name]]}}}}
        if path == '/prompt':
            payload = json.loads(body)
            self.posts.append(payload)
            self.pid = payload['prompt_id']
            self.prefix = payload['prompt']['3']['inputs']['filename_prefix']
            jobs = [json.loads(p.read_text()) for p in self.root.glob('*/job.json')]
            self.assertIn((self.pid, self.prefix), [(j['prompt_id'], j['prefix']) for j in jobs])
            if self.mode == 'lost':
                raise TimeoutError('Тестовый обрыв')
            if self.mode == 'invalid':
                return {'http_error': 400, 'node_errors': {'1': {}}}
            return {'prompt_id': 'other' if self.mode == 'wrong' else self.pid, 'node_errors': {}}
        if path == '/history/' + self.pid:
            if self.mode in ('unknown', 'pending') or (self.mode == 'between' and self.calls.count(path) == 1):
                return {}
            item = dict(type='output', subfolder='', filename=self.prefix + '_00001_.png')
            if self.mode == 'foreign':
                item['filename'] = '../other.png'
            status = dict(status_str='error' if self.mode == 'failed' else 'success', completed=True)
            return {self.pid: dict(status=status, outputs={'3': {'images': [item]}})}
        if path.startswith('/view?'):
            self.assertIn('filename=' + self.prefix + '_00001_.png', path)
            fields = self.posts[-1]['prompt']
            node = fields.get('2', fields['1'])['inputs']
            return sample((node['width'], node['height']))
        self.fail(path)

    def test_preview(self):
        self.cli('empty', 'a')
        self.cli('series', 'b', self.source)
        self.cli('resize', 'c', self.source, '--sub', error=2)
        self.cli('resize', 'c', self.source, '--size', '8000x8000', error=2)
        self.cli('recover', '../bad', error=1)
        self.assertFalse(self.calls)
        self.assertFalse(list(self.root.glob('*/job.json')))

    def test_series(self):
        self.cli('series', 's', self.source, '--submit')
        self.assertEqual(self.calls.count('/upload/image'), 1)
        self.assertLess(self.calls.index('ws'), self.calls.index('/prompt'))
        self.assertNotIn('WS: execution_error', self.log.getvalue())
        self.assertIn('Обрыв WS', self.log.getvalue())
        self.assertEqual(len(set(p['prompt_id'] for p in self.posts)), 2)
        for payload, size in zip(self.posts, c.SIZES):
            prefix = payload['prompt']['3']['inputs']['filename_prefix']
            self.assertEqual(payload['prompt'], c.graph(size, prefix, self.name))
            c.png((self.root / ('s-' + size) / (prefix + '.png')).read_bytes(), c.SIZES[size])
        self.cli('series', 's', self.source, '--submit', error=1)
        self.assertEqual(len(self.posts), 2)

    def test_busy(self):
        self.mode = 'busy'
        self.cli('resize', 'busy', self.source, '--submit', error=1)
        self.assertEqual(self.calls, ['/queue'])

    def test_lost(self):
        self.mode = 'lost'
        self.cli('empty', 'a', '--submit', error=1)
        self.mode = 'unknown'
        self.cli('recover', 'a', error=1)
        self.assertIn('Статус неизвестен', self.log.getvalue())
        self.assertEqual(self.calls[-3:], ['/history/' + self.pid, '/queue', '/history/' + self.pid])
        self.mode = ''
        self.cli('recover', 'a')
        self.cli('recover', 'a')
        self.assertEqual(len(self.posts), 1)
        self.assertEqual(len(list(self.root.glob('a/*.png'))), 1)

    def test_finished_between_reads(self):
        self.mode = 'lost'
        self.cli('empty', 'race', '--submit', error=1)
        self.mode = 'between'
        self.cli('recover', 'race')
        self.assertEqual(len(self.posts), 1)
        self.assertIn('Готово:', self.log.getvalue())
        c.png((self.root / 'race' / (self.prefix + '.png')).read_bytes(), (480, 320))

    def test_pending(self):
        self.mode = 'lost'
        self.cli('empty', 'waiting', '--submit', error=1)
        self.mode = 'pending'
        self.cli('recover', 'waiting', error=1)
        self.assertIn('queue_pending', self.log.getvalue())
        self.assertNotIn('Статус неизвестен', self.log.getvalue())
        self.assertEqual(len(self.posts), 1)
        self.assertFalse(list(self.root.glob('waiting/*.png')))

    def test_validation(self):
        self.mode = 'invalid'
        self.cli('empty', 'a', '--submit', error=1)
        self.assertIn('node_errors', (self.root / 'a/reply.json').read_text())
        self.assertEqual(self.calls[-1], '/prompt')

    def test_rejections(self):
        for mode in ('wrong', 'failed', 'foreign', 'unknown'):
            self.mode = mode
            self.cli('empty', mode, '--submit', error=1)
        self.assertFalse(any(s.startswith('/view') for s in self.calls))
        self.assertEqual(len(self.posts), 4)

    def test_png(self):
        for data in (b'not PNG', sample((2049, 1)), sample((1, 1)), sample((480, 320))[:45]):
            with self.assertRaises((ValueError, OSError, SyntaxError)):
                c.png(data, (480, 320))


class Transport(unittest.TestCase):
    def test_redirect(self):
        with patch.object(c.http.client, 'HTTPConnection') as conn, redirect_stdout(io.StringIO()):
            conn.return_value.getresponse.return_value.status = 302
            conn.return_value.getresponse.return_value.read.return_value = b''
            with self.assertRaisesRegex(ValueError, '302'):
                c.request('/models')
            conn.assert_called_once_with('127.0.0.1', 8188, timeout=8)
            self.assertEqual(conn.return_value.request.call_count, 1)


if __name__ == '__main__':
    unittest.main()
