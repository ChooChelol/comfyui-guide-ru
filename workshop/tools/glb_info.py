"""Сводка по определениям mesh, не по экземплярам в сцене.
Только GLB 2.0, один BIN, треугольники, UV0 float, PNG/JPEG внутри.
Проверяет границы и сигнатуры, не декодирует изображения и не заменяет валидатор.
"""
import argparse
import json
from pathlib import Path
import struct


def require(ok, message):
    if not ok:
        raise ValueError(message)


def item(seq, index):
    require(type(index) is int and 0 <= index < len(seq), 'Индекс вне массива')
    return seq[index]


def unpack(raw):
    magic, version, length = struct.unpack_from('<4sII', raw)
    require((magic, version, length) == (b'glTF', 2, len(raw)), 'Неверный заголовок GLB 2')
    pos = 12
    chunks = []
    for tag in (b'JSON', b'BIN\0'):
        size, kind = struct.unpack_from('<I4s', raw, pos)
        pos += 8
        require(kind == tag and size % 4 == 0 and pos+size <= length, 'Ожидаются JSON и BIN')
        chunks.append(raw[pos:pos+size])
        pos += size
    require(pos == length, 'Лишние секции')
    doc = json.loads(chunks[0].decode('utf-8'))
    require(doc['asset']['version'] == '2.0' and not doc.get('extensionsUsed')
            and not doc.get('extensionsRequired'), 'Нужен glTF 2.0 без расширений')
    buf, = doc['buffers']
    size = buf['byteLength']
    require('uri' not in buf and 0 < size <= len(chunks[1]) <= size+3, 'Нужен встроенный BIN')
    return doc, memoryview(chunks[1])[:size]


def inspect(raw):
    doc, data = unpack(raw)

    def view(i):
        v = item(doc['bufferViews'], i)
        start, length = v.get('byteOffset', 0), v['byteLength']
        require(v['buffer'] == 0 and start >= 0 and length > 0 and start+length <= len(data),
                'bufferView за пределами BIN')
        return data[start:start+length], v.get('byteStride')

    def accessor(i, kind):
        a = item(doc['accessors'], i)
        require('sparse' not in a and a['type'] == kind, 'Не поддерживается этот accessor')
        payload, stride = view(a['bufferView'])
        n, off = a['count'], a.get('byteOffset', 0)
        if kind == 'SCALAR':
            fmt = {5121:'B', 5123:'H', 5125:'I'}[a['componentType']]
            require(stride is None, 'Шаг у индексов не поддерживается')
        else:
            require(a['componentType'] == 5126, 'Требуются координаты float32')
            fmt = kind[-1]+'f'
        width = struct.calcsize('<'+fmt)
        step = width if stride is None else stride
        require(n > 0 and off >= 0 and step >= width and off+(n-1)*step+width <= len(payload),
                'Данные accessor выходят за границы')
        if kind == 'SCALAR':
            return n, max(v for v, in struct.iter_unpack('<'+fmt, payload[off:off+n*width]))
        return n

    images = doc.get('images', [])
    for im in images:
        require('uri' not in im, 'URI не открываются: нужен встроенный PNG/JPEG')
        payload, _ = view(im['bufferView'])
        header = {'image/png': b'\x89PNG\r\n\x1a\n', 'image/jpeg': b'\xff\xd8\xff'}[im['mimeType']]
        require(payload[:len(header)] == header, 'Не совпадает сигнатура изображения')
    textures = doc.get('textures', [])
    for tex in textures:
        item(images, tex['source'])
    triangles = primitives = uv = normals = textured = 0
    for mesh in doc['meshes']:
        for p in mesh['primitives']:
            require(p.get('mode', 4) == 4, 'Поддерживаются только TRIANGLES')
            attrs = p['attributes']
            count = n = accessor(attrs['POSITION'], 'VEC3')
            if 'indices' in p:
                count, highest = accessor(p['indices'], 'SCALAR')
                require(highest < n, 'Индекс вне массива вершин')
            require(count % 3 == 0, 'Неполный треугольник')
            triangles += count//3
            primitives += 1
            for key, kind in [('TEXCOORD_0','VEC2'), ('NORMAL','VEC3')]:
                if key in attrs:
                    require(accessor(attrs[key], kind) == n, 'Число атрибутов не совпало')
            uv += 'TEXCOORD_0' in attrs
            normals += 'NORMAL' in attrs
            if 'material' in p:
                mat = item(doc['materials'], p['material'])
                pbr = mat.get('pbrMetallicRoughness', {})
                for key in ('baseColorTexture','metallicRoughnessTexture','normalTexture',
                            'occlusionTexture','emissiveTexture'):
                    ref = pbr.get(key, mat.get(key))
                    if ref is not None:
                        item(textures, ref['index'])
                        require(ref.get('texCoord',0) == 0 and 'TEXCOORD_0' in attrs, 'Нужен UV0')
                        textured += key == 'baseColorTexture'
    require(primitives, 'Нет примитивов')
    return dict(meshes=len(doc['meshes']), primitives=primitives, triangles=triangles,
                with_uv0=uv, with_normals=normals, materials=len(doc.get('materials', [])),
                embedded_images=len(images), textures=len(textures), with_base_texture=textured)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', type=Path, help='локальный файл .glb')
    args = parser.parse_args()
    try:
        print(json.dumps(inspect(args.file.read_bytes()), indent=2))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, IndexError, struct.error, RecursionError) as err:
        parser.error(f'Повреждённый или неподдерживаемый GLB: {err}')
