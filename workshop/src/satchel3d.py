"""Ночная почта. Из workshop: python src/satchel3d.py [--stills-only]

Перезаписывает учебные NP-3d* в assets. Нужны NumPy, Pillow, для ролика —
ffmpeg с libx264. Это моделирование по мотивам NP-bag.png, не реконструкция.
Размеры ниже в см; +Y вверх, +Z к зрителю. В GLB переводим в метры.
"""
import argparse
import io
import json
from pathlib import Path
import struct
import subprocess

import numpy as np
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parents[1] / 'assets'
VIEWS = {'front': (0, 0), 'side': (90, 0), 'back': (180, 0),
         'left': (-90, 0), 'angle': (35, 14), 'bottom': (0, -90)}
# Цвет sRGB, металличность, шероховатость. Для клапана цвет берём из PNG.
MATS = {'Корпус': ('ad2838', 0, .66), 'Кант': ('661c30', 0, .54),
        'Клапан': ('ffffff', 0, .48), 'Кожа': ('723632', 0, .5),
        'Латунь': ('edaa51', .88, .26), 'Блик латуни': ('ffd589', .72, .32),
        'Тесьма': ('d73b3d', 0, .58), 'Нить': ('ffd3a0', 0, .84)}


def texture(check):
    # Один тайл 40×40 см. На фасаде клапана видна центральная полоса 34×15.
    y, x = np.indices((1024, 1024))
    if check:
        tiles = ((x // 64 + y // 64) % 2).astype(bool)
        return Image.fromarray(np.where(tiles[..., None], [255, 216, 139], [29, 86, 102]).astype('u1'))
    grain = np.random.default_rng(12).normal(0, 4, x.shape) + 2 * np.sin((x+y)*1.6)
    im = Image.fromarray(np.clip([226, 65, 58] + grain[..., None], 0, 255).astype('u1'))
    d = ImageDraw.Draw(im)
    for i in range(120, 905, 18):
        for j in (345, 679):
            d.line((i, j, i+10, j), '#ffcd99', 3)
    for j in range(361, 665, 18):
        for i in (105, 919):
            d.line((i, j, i, j+10), '#ffcd99', 3)
    for i in (105, 919):
        for j in (345, 679):
            dx, dy = (1 if i < 512 else -1), (1 if j < 512 else -1)
            d.line((i+3*dx, j+11*dy, i+10*dx, j+3*dy), '#ffcd99', 3)
    return im


def grid(p, n, uv):
    # Соседние строки и столбцы образуют прямоугольники из двух треугольников.
    rows, cols = p.shape[:2]
    a = np.arange(rows*cols).reshape(rows, cols)[:-1, :-1].ravel()
    faces = a[:, None] + [0, 1, cols, cols, 1, cols+1]
    return (p.reshape(-1, 3), n.reshape(-1, 3), uv.reshape(-1, 2), faces.reshape(-1, 3))


def box(center, size, r, steps=3):
    # Каждую грань проецируем на скруглённое ребро и сферический угол.
    half = np.array(size)/2
    core = half-r
    for axis in range(3):
        u, v = (axis+1)%3, (axis+2)%3
        def ticks(k):
            t = np.linspace(core[k], half[k], steps+1)
            return np.r_[-t[::-1], t]
        x, y = np.meshgrid(ticks(u), ticks(v))
        for sign in (-1, 1):
            q = np.empty(x.shape+(3,))
            q[..., axis], q[..., u], q[..., v] = sign*half[axis], x*sign, y
            base = q.clip(-core, core)
            n = q-base
            n /= np.linalg.norm(n, axis=2, keepdims=True)
            uv = .5 + np.stack([x, -y], axis=2)/40
            yield grid(center+base+r*n, n, uv)


def handle():
    # Изгиб вдоль параболы; концы утоплены в креплениях.
    t, a = np.meshgrid(np.linspace(-1, 1, 41), np.linspace(2*np.pi, 0, 17))
    length = np.hypot(12, 21*t)
    n = np.stack([21*t/length*np.cos(a), 12/length*np.cos(a), np.sin(a)], 2)
    path = np.stack([12*t, 17-10.5*t*t, 0*t], 2)
    return grid(path+1.12*n, n, np.stack([.5+.37*t, .1+1.12*a/40], 2))


def model():
    parts = []
    def add(name, mat, *surfaces):
        offsets = np.cumsum([0]+[len(s[0]) for s in surfaces])
        vertices = [np.vstack(channel).astype('<f4') for channel in list(zip(*surfaces))[:3]]
        indices = np.vstack([s[3]+i for i, s in zip(offsets, surfaces)]).astype('<u2')
        parts.append((name, mat, *vertices, indices))

    def block(name, mat, xyz, size, r, steps=2):
        add(name, mat, *box(xyz, size, r, steps))

    block('Саквояж', 'Корпус', (0,-5,0), (34,25,11), 2.7, 5)
    block('Карман', 'Тесьма', (0,-8,5.25), (29,15,2), .95, 4)
    block('Обод', 'Кант', (0,0,6), (34.3,15.7,1.9), .93, 4)
    block('Откидной верх', 'Клапан', (0,.25,6.6), (34,15,1.65), .81, 4)
    block('Сгиб', 'Тесьма', (0,6.7,.6), (33.4,2.1,12.3), 1, 4)
    block('Язычок', 'Кант', (0,-5.7,7), (6.6,12.4,1.8), .88, 4)
    block('Накладка', 'Корпус', (0,-5.7,7.8), (5.6,11.4,.78), .37)
    block('Замок', 'Латунь', (0,-6.5,8.35), (3.9,5.1,.95), .46, 3)
    block('Защёлка', 'Блик латуни', (0,-5.5,8.85), (3,1.85,.56), .27)
    block('Скважина', 'Кант', (0,-7.55,8.82), (1.25,1.05,.35), .17)
    add('Ручка', 'Кожа', handle())
    block('Задний карман', 'Кант', (0,-6,-5.43), (26,14,1.4), .68, 3)
    block('Вставка', 'Корпус', (0,-6.3,-6), (25,12.4,.7), .34)
    block('Молния', 'Кожа', (0,-2,-6.35), (22,.85,.45), .2)
    block('Бегунок', 'Латунь', (9,-3,-6.68), (1.1,2.9,.56), .26)
    block('Днище', 'Кожа', (0,-17.35,0), (30,.92,8), .45)
    for s in (-1, 1):
        block('Крепление', 'Латунь', (11.7*s,7.8,0), (3.8,1.1,3.8), .53)
        block('Боковина', 'Кант', (16.75*s,-5,0), (1.35,19,7.3), .66)
        block('Ремешок', 'Кожа', (17.4*s,-3,0), (1,14,4), .49)
        block('Пряжка', 'Латунь', (17.9*s,.5,0), (.64,2,4.7), .3)
        for z in (-2.6, 2.6):
            block('Опора', 'Латунь', (12*s,-17.94,z), (2,.85,1.8), .41)
        for j in range(12):
            block('Стежок', 'Нить', (17.42*s,-12+j*1.25,2.8), (.1,.66,.13), .04, 1)
    for x,y,z in [(-14,2,7.43),(14,2,7.43),(0,-2,8.19)]:
        block('Заклёпка', 'Латунь', (x,y,z), (1.16,1.16,1.1), .54, 4)
    return parts


def glb(parts, image, check):
    data = bytearray()
    doc = dict(asset=dict(version='2.0', generator='Ночная почта'), scene=0,
               scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[],
               accessors=[], bufferViews=[], textures=[dict(source=0)])

    def view(raw, **fields):
        data.extend(bytes(-len(data)%4))
        doc['bufferViews'].append(dict(buffer=0, byteLength=len(raw), byteOffset=len(data), **fields))
        data.extend(raw)
        return len(doc['bufferViews'])-1

    def accessor(a, kind):
        index = kind == 'SCALAR'
        doc['accessors'].append(dict(bufferView=view(a.tobytes(), target=34963 if index else 34962),
            type=kind, count=len(a), componentType=5123 if index else 5126,
            min=a.min(0).tolist(), max=a.max(0).tolist()))
        return len(doc['accessors'])-1

    png = io.BytesIO()
    image.save(png, 'PNG')
    doc['images'] = [dict(bufferView=view(png.getvalue()), mimeType='image/png')]
    for mat, (color, metal, rough) in MATS.items():
        rgb = (np.array(list(bytes.fromhex(color)))/255)**2.2
        pbr = dict(baseColorFactor=[*rgb.tolist(), 1], metallicFactor=metal, roughnessFactor=rough)
        if check or mat == 'Клапан':
            pbr.update(baseColorTexture=dict(index=0), baseColorFactor=[1]*4)
        doc['materials'].append(dict(name=mat, pbrMetallicRoughness=pbr))
    for i, (name, mat, p, n, uv, faces) in enumerate(parts):
        attrs = dict(POSITION=accessor(p/100, 'VEC3'), NORMAL=accessor(n, 'VEC3'),
                     TEXCOORD_0=accessor(uv, 'VEC2'))
        prim = dict(attributes=attrs, material=list(MATS).index(mat), indices=accessor(faces.reshape(-1,1), 'SCALAR'))
        doc['meshes'].append(dict(primitives=[prim]))
        doc['nodes'].append(dict(name=f'{name} {i}', mesh=i))
        doc['scenes'][0]['nodes'].append(i)
    doc['buffers'] = [dict(byteLength=len(data))]
    text = json.dumps(doc, ensure_ascii=False, separators=(',', ':')).encode()
    text += b' '*(-len(text)%4)
    data.extend(bytes(-len(data)%4))
    chunks = struct.pack('<I4s', len(text), b'JSON')+text+struct.pack('<I4s', len(data), b'BIN\0')+data
    return struct.pack('<4sII', b'glTF', 2, 12+len(chunks))+chunks


def render(parts, image, az, el, size, check=False):
    # Ортографическая камера. Z-буфер хранит ближайший фрагмент.
    a, b = np.radians([az, el])
    right = np.array([np.cos(a), 0, -np.sin(a)])
    eye = np.array([np.sin(a)*np.cos(b), np.sin(b), np.cos(a)*np.cos(b)])
    cam = np.stack([right, np.cross(eye, right), eye], 1).astype('f')
    depth = np.full((size,size), -np.inf, 'f')
    frame = np.zeros((size,size,4), 'u1')
    tex = np.asarray(image)
    axis = np.arange(size, dtype='f')+.5
    for _, mat, p, n, uv, faces in parts:
        q = p@cam
        q[:,:2] = q[:,:2]*[size/46,-size/46] + size/2
        normals = n@cam
        color, metal, rough = MATS[mat]
        rgb = np.array(list(bytes.fromhex(color)), 'f')
        # Простой студийный свет относительно кадра, не полноценный PBR.
        diffuse = normals@np.array([-.45,.65,.61], 'f')
        spec = np.maximum(0, normals@np.array([-.25,.36,.899], 'f'))**(10/rough)
        light = .68+.41*diffuse.clip(-.55,1)
        shine = spec*(35+135*metal)
        tri = q[faces]
        o, u, v = tri[:,0], tri[:,1]-tri[:,0], tri[:,2]-tri[:,0]
        det = u[:,0]*v[:,1]-u[:,1]*v[:,0]
        lo = np.floor(tri[:,:,:2].min(1)).astype(int).clip(0,size)
        hi = np.ceil(tri[:,:,:2].max(1)).astype(int).clip(0,size)
        for i in np.flatnonzero(det < -1e-5):
            x,y = lo[i]
            X,Y = hi[i]
            dx,dy = axis[x:X]-o[i,0], axis[y:Y,None]-o[i,1]
            s = (dx*v[i,1]-dy*v[i,0])/det[i]
            t = (dy*u[i,0]-dx*u[i,1])/det[i]
            z = o[i,2]+s*u[i,2]+t*v[i,2]
            area = depth[y:Y,x:X]
            mask = (s>=-1e-6)&(t>=-1e-6)&(s+t<=1.000001)&(z>area)
            if not mask.any():
                continue
            area[mask] = z[mask]
            h,k = s[mask], t[mask]
            w = np.stack([1-h-k,h,k], 1)
            f = faces[i]
            base = rgb
            if check or mat == 'Клапан':
                tx, ty = ((w@uv[f])*len(tex)).astype(int).T % len(tex)
                base = tex[ty,tx]
            shaded = base*(w@light[f])[:,None]+(w@shine[f])[:,None]
            patch = frame[y:Y,x:X]
            patch[mask,:3] = shaded.clip(0,255)
            patch[mask,3] = 255
    return Image.fromarray(frame)


def movie(parts, image):
    cmd = ['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24',
           '-s','512x512','-r','24','-i','-','-an','-c:v','libx264','-threads','2',
           '-crf','16','-pix_fmt','yuv420p',str(OUT/'NP-3d-turn.mp4')]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as encoder:
        for i in range(48):
            # Один оборот. В середине опускаемся под сумку, затем возвращаемся.
            az = 360*i/48
            el = 10-42*np.sin(np.radians(az/2))**4
            im = render(parts, image, az, el, 768).resize((512,512), Image.Resampling.LANCZOS)
            bg = Image.new('RGB', im.size, '#eef0e9')
            bg.paste(im, mask=im.getchannel('A'))
            encoder.stdin.write(bg.tobytes())
    if encoder.returncode:
        raise RuntimeError('Ошибка ffmpeg')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stills-only', action='store_true', help='не собирать видео')
    args = parser.parse_args()
    parts = model()
    for check, suffix in [(True, 'checker'), (False, 'bag')]:
        image = texture(check)
        (OUT/f'NP-3d-{suffix}.glb').write_bytes(glb(parts, image, check))
        views = {'checker': VIEWS['angle']} if check else VIEWS
        for name, angles in views.items():
            im = render(parts, image, *angles, 1536, check)
            im.resize((768,768), Image.Resampling.LANCZOS).save(OUT/f'NP-3d-{name}.png')
    if not args.stills_only:
        movie(parts, image)


if __name__ == '__main__':
    main()
