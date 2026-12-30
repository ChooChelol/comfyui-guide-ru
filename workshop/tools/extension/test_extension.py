"""Тесты настоящего API V3, без запуска сервера. Выполнять Python из среды ComfyUI."""
import argparse
import asyncio
import importlib.util
import os
from pathlib import Path
import shutil
import sys
import tempfile
import unittest


def load(folder):
    spec = importlib.util.spec_from_file_location('nightpost_copy', folder / '__init__.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Protocol(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        folder = Path(tmp.name) / 'nightpost_lab'
        shutil.copytree(Path(__file__).with_name('nightpost_lab'), folder)
        cls.file = folder / 'label.txt'
        cls.mod = load(folder)
        ext = asyncio.run(cls.mod.comfy_entrypoint())
        cls.nodes = {cls_.define_schema().node_id: cls_ for cls_ in asyncio.run(ext.get_node_list())}

    def test_registration(self):
        self.assertEqual(set(self.nodes), {'NPDimensions', 'NPMaskedInvert', 'NPFileLabel'})
        self.assertEqual(self.nodes['NPDimensions'].define_schema().inputs[0].id, 'image')

    def test_sizes(self):
        for shape, expected in [((1, 320, 480, 3), '480 × 320 · пакет 1'),
                                ((3, 64, 128, 4), '128 × 64 · пакет 3')]:
            value = self.nodes['NPDimensions'].execute(torch.zeros(shape)).result
            self.assertEqual(value, (expected,))

    def test_values(self):
        src = torch.tensor([[[[.25, .75, .5, .2], [1., .5, 0., 1.]]]]).repeat(2, 1, 1, 1)
        mask = torch.tensor([[[1., 0.]]], dtype=torch.float64)
        clone = src.clone()
        out = self.nodes['NPMaskedInvert'].execute(src, mask, 1.).result[0]
        expected = torch.tensor([[[[.75, .25, .5, .2], [1., .5, 0., 1.]]]]).repeat(2, 1, 1, 1)
        self.assertTrue(torch.equal(out, expected))
        self.assertTrue(torch.equal(src, clone))
        self.assertNotEqual(out.data_ptr(), src.data_ptr())
        self.assertEqual((out.device, out.dtype), (src.device, src.dtype))
        self.assertEqual(mask.dtype, torch.float64)
        both = torch.tensor([[[1., 0.]], [[0., 1.]]])
        out = self.nodes['NPMaskedInvert'].execute(src, both, .5).result[0]
        self.assertTrue(torch.equal(out[0, 0, 0, :3], torch.full((3,), .5)))
        self.assertTrue(torch.equal(out[1, 0, 0], src[1, 0, 0]))
        self.assertTrue(torch.equal(out[1, 0, 1, :3], torch.full((3,), .5)))

    def test_invalid(self):
        image = torch.ones(2, 3, 5, 3)
        inv = self.nodes['NPMaskedInvert']
        for mask, part in [(torch.ones(1, 4, 5), 'размер'), (torch.ones(3, 3, 5), 'пакет'),
                           (torch.ones(3, 5), 'BHW'), (torch.full((1, 3, 5), float('nan')), 'значения'),
                           (torch.full((1, 3, 5), 1.1), 'значения')]:
            with self.assertRaisesRegex(ValueError, part):
                inv.execute(image, mask, 1.)
        for bad in [image[0], torch.ones(1, 3, 5, 1), torch.ones(1, 3, 5, 5)]:
            with self.assertRaisesRegex(ValueError, 'BHWC'):
                self.nodes['NPDimensions'].execute(bad)
        for bad in [-.1, float('nan'), 1.01]:
            self.assertIsNot(inv.validate_inputs(bad), True)
            with self.assertRaisesRegex(ValueError, 'strength'):
                inv.execute(image, torch.ones(1, 3, 5), bad)

    def test_file_dependency(self):
        cls = self.nodes['NPFileLabel']
        original = self.file.read_bytes()
        self.addCleanup(self.file.write_bytes, original)
        first = cls.fingerprint_inputs(text='кадр')
        self.assertEqual(cls.execute('кадр').result[0], 'Почта: кадр')
        self.assertEqual(self.file.read_bytes(), original)
        self.assertEqual(first, cls.fingerprint_inputs(text='кадр'))
        # Равная длина и то же время записи: ключ обязан различить содержимое.
        stamp = self.file.stat()
        self.file.write_bytes('Смена\n'.encode('utf-8'))
        self.assertEqual(len(original), self.file.stat().st_size)
        os.utime(self.file, ns=(stamp.st_atime_ns, stamp.st_mtime_ns))
        self.assertNotEqual(first, cls.fingerprint_inputs(text='кадр'))
        self.assertEqual(cls.execute('кадр').result[0], 'Смена: кадр')
        self.file.write_bytes(b'a' * 257)
        with self.assertRaisesRegex(ValueError, '256'):
            cls.execute('кадр')
        self.file.write_text('   ', encoding='utf8')
        with self.assertRaisesRegex(ValueError, 'строк'):
            cls.execute('кадр')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--comfy', required=True, type=Path, help='корень вашей проверенной копии ComfyUI')
    args = p.parse_args()
    root = args.comfy.resolve(strict=True)
    if not (root / 'comfy_api/latest/__init__.py').is_file():
        p.error('Не найден API V3')
    sys.path.insert(0, str(root))
    sys.argv[:] = [sys.argv[0]]
    import torch
    unittest.main(verbosity=2)
