"""Ночная почта, уроки 15.15–15.18. Никаких маршрутов HTTP или записи файлов."""
from hashlib import sha256
from math import isfinite
from pathlib import Path

import torch
from comfy_api.latest import ComfyExtension, io

__version__ = '1.0.0'
CATEGORY = 'Ночная почта/Лаборатория'


def shape(image):
    if (not isinstance(image, torch.Tensor) or image.ndim != 4
            or min(image.shape) < 1 or image.shape[-1] not in (3, 4)):
        raise ValueError('Ожидается IMAGE в порядке BHWC: RGB или RGBA, непустой пакет')
    if not image.is_floating_point():
        raise ValueError('IMAGE должен иметь вещественный тип')
    return image.shape


class NPDimensions(io.ComfyNode):
    @classmethod
    def define_schema(cls):
        return io.Schema(
            node_id='NPDimensions', display_name='NP · Размеры кадра', category=CATEGORY,
            inputs=[io.Image.Input('image')],
            outputs=[io.String.Output(display_name='подпись')],
        )

    @classmethod
    def execute(cls, image):
        batch, height, width, _ = shape(image)
        return io.NodeOutput(f'{width} × {height} · пакет {batch}')


class NPMaskedInvert(io.ComfyNode):
    @classmethod
    def define_schema(cls):
        return io.Schema(
            node_id='NPMaskedInvert', display_name='NP · Инверсия под маской', category=CATEGORY,
            inputs=[io.Image.Input('image'), io.Mask.Input('mask'),
                    io.Float.Input('strength', default=1., min=0., max=1., step=.05)],
            outputs=[io.Image.Output()],
        )

    @classmethod
    def validate_inputs(cls, strength=1.):
        # До вычисления тензоров здесь доступен литерал. При проводе проверим ещё в execute.
        if (type(strength) not in (float, int) or not isfinite(strength)
                or not 0 <= strength <= 1):
            return 'strength должен лежать в пределах от 0 до 1'
        return True

    @classmethod
    def execute(cls, image, mask, strength):
        batch, height, width, channels = shape(image)
        error = cls.validate_inputs(strength)
        if error is not True:
            raise ValueError(error)
        if not isinstance(mask, torch.Tensor) or mask.ndim != 3 or not mask.is_floating_point():
            raise ValueError('Нужна вещественная MASK в порядке BHW')
        if tuple(mask.shape[1:]) != (height, width):
            raise ValueError('У MASK и IMAGE разный размер: проверьте высоту и ширину')
        if mask.shape[0] not in (1, batch):
            raise ValueError('У MASK должен быть один кадр или такой же пакет, как у IMAGE')
        if not torch.all((mask >= 0.) & (mask <= 1.)).item():
            raise ValueError('Недопустимые значения MASK: ожидается диапазон 0…1')
        # Добавляем ось каналов, а не копируем маску на каждый цвет и кадр.
        weight = mask.to(device=image.device, dtype=image.dtype).unsqueeze(-1) * strength
        rgb = image[..., :3]
        result = torch.lerp(rgb, 1. - rgb, weight)
        if channels == 4:
            result = torch.cat((result, image[..., 3:]), dim=-1)
        return io.NodeOutput(result)


def read_label():
    # Ровно один фиксированный локальный ресурс. Никакого ввода пути с холста.
    file = Path(__file__).with_name('label.txt')
    if file.is_symlink() or not file.is_file():
        raise ValueError('Положите обычный label.txt рядом с модулем')
    with file.open('rb') as stream:
        raw = stream.read(257)
    if len(raw) > 256:
        raise ValueError('Файл label.txt длиннее 256 байт')
    label = raw.decode('utf-8').strip()
    if not label or len(label.splitlines()) != 1 or not label.isprintable():
        raise ValueError('Нужна одна непустая печатная строка в label.txt')
    return raw, label


class NPFileLabel(io.ComfyNode):
    @classmethod
    def define_schema(cls):
        return io.Schema(
            node_id='NPFileLabel', display_name='NP · Подпись из файла', category=CATEGORY,
            inputs=[io.String.Input('text', default='кадр')],
            outputs=[io.String.Output()],
        )

    @classmethod
    def fingerprint_inputs(cls, **kwargs):
        # Текст из виджета входит в обычный ключ. Учитываем ещё и внешние для графа байты.
        raw, _ = read_label()
        return sha256(raw).hexdigest()

    @classmethod
    def execute(cls, text):
        _, prefix = read_label()
        return io.NodeOutput(f'{prefix}: {text}')


class NightPost(ComfyExtension):
    async def get_node_list(self):
        return [NPDimensions, NPMaskedInvert, NPFileLabel]


async def comfy_entrypoint():
    return NightPost()
