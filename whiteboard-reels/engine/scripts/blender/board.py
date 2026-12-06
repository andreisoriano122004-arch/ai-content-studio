"""The real whiteboard plate for config "paper": "whiteboard", path traced in Blender Cycles.

    <venv-3d>/bin/python board.py [width] [height]   ->  assets/boards/whiteboard-<width>x<height>.png (default 1080x1920)

Same board as board3d.html (the three.js fallback): melamine surface with faint ghosting of old marker, brushed
aluminium frame with a rubber gasket, a tray with three markers and an eraser, lit by a soft window from the upper
left and a key light whose shadows match the objects from objects.py. Layout numbers are output pixels; the camera
sits above the board's centre (shifted lens), so the board maps to the frame without keystone while the tray is
seen a little from above, like a phone held at chest height.
"""
import math
import os
import sys

import bpy  # first: the bpy wheel puts bmesh and mathutils on the path
import cv2
import numpy as np

from objects import mat, _look

W = int(sys.argv[1]) if len(sys.argv) > 1 else 1080
H = int(sys.argv[2]) if len(sys.argv) > 2 else 1920
K = .01                                   # blender units per px
FR, TRAY = 30, 110
HB = H - TRAY
D, CY = 3000, H * .26
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'boards'))
TMP = os.path.join(ROOT, '_tmp')
rng = np.random.default_rng(20261206)


def P(x, y, z):
    """Board px (x right from the centre, y up from the centre, z toward the viewer) -> blender location."""
    return (x * K, -z * K, y * K)


def Y(py):
    return H / 2 - py


# ---------- textures (numpy) ----------
def surface_maps():
    os.makedirs(TMP, exist_ok=True)
    col = np.zeros((H, W, 3), np.float32); col[:] = (253 / 255, 252 / 255, 251 / 255)   # BGR of #fbfcfd
    ghost = np.zeros((H, W, 3), np.float32); ga = np.zeros((H, W), np.float32)
    for i in range(14):   # faint ghosts of old marker loops
        x, y, L = 60 + rng.random() * (W - 120), 80 + rng.random() * (HB - 160), 80 + rng.random() * 260
        pts = [(x, y)]
        for _ in range(5):
            cx, cy = x + (rng.random() - .5) * L * 2, y + (rng.random() - .5) * L
            ex, ey = x + (rng.random() - .5) * L * 1.7, y + (rng.random() - .5) * L * .8
            sx, sy = pts[-1]
            for t in np.linspace(0, 1, 24)[1:]:
                pts.append(((1 - t) ** 2 * sx + 2 * (1 - t) * t * cx + t * t * ex, (1 - t) ** 2 * sy + 2 * (1 - t) * t * cy + t * t * ey))
        c = [(95, 80, 70), (140, 80, 60), (70, 70, 150)][i % 3]
        m = np.zeros((H, W), np.float32)
        cv2.polylines(m, [np.array(pts, np.int32)], False, 1, int(10 + rng.random() * 16), cv2.LINE_AA)
        a = (.025 + rng.random() * .03) * m
        ghost += a[..., None] * np.array(c, np.float32) / 255; ga += a
    for _ in range(6):   # eraser swipes: wide, very faint arcs
        m = np.zeros((H, W), np.float32)
        r = int(120 + rng.random() * 160); a0 = rng.random() * 360
        cv2.ellipse(m, (int(rng.random() * W), int(rng.random() * H * .85)), (r, r), 0, a0, a0 + 92, 1, int(50 + rng.random() * 30), cv2.LINE_AA)
        a = (.025 + rng.random() * .02) * m
        ghost += a[..., None] * np.array((138, 128, 120), np.float32) / 255; ga += a
    ghost = cv2.GaussianBlur(ghost, (0, 0), 10); ga = cv2.GaussianBlur(ga, (0, 0), 10)
    col = col * (1 - ga[..., None]) + ghost
    col += (rng.random((H, W, 1)).astype(np.float32) - .5) * (3.2 / 255)
    cv2.imwrite(os.path.join(TMP, 'surface.png'), np.clip(col * 255, 0, 255).astype(np.uint8))
    rough = np.full((H // 2, W // 2), 52, np.float32)   # mostly glossy, duller where it has been wiped a lot
    for _ in range(26):
        m = np.zeros_like(rough)
        cv2.ellipse(m, (int(rng.random() * W / 2), int(rng.random() * H / 2)), (int(20 + rng.random() * 70), int(10 + rng.random() * 40)),
                    rng.random() * 180, 0, 360, 1, -1)
        rough = rough * (1 - m * (.15 + rng.random() * .25)) + 150 * m * (.15 + rng.random() * .25)
    cv2.imwrite(os.path.join(TMP, 'rough.png'), cv2.GaussianBlur(rough, (0, 0), 18).astype(np.uint8))


def img_tex(nt, path, non_color=False):
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path)
    if non_color: t.image.colorspace_settings.name = 'Non-Color'
    return t


# ---------- scene ----------
def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    sc.cycles.samples = 160; sc.cycles.use_adaptive_sampling = True; sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'
    sc.view_settings.view_transform = 'Khronos PBR Neutral'   # keeps whites white, like three.js NeutralToneMapping
    cd = bpy.data.cameras.new('cam'); cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 36
    cd.lens = 36 * D / W; cd.shift_y = -CY / W;   # shift is measured in frame widths with a horizontal sensor fit
    cd.clip_start = .1; cd.clip_end = 200
    cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam)
    cam.location = P(0, CY, D); cam.rotation_euler = (math.pi / 2, 0, 0); sc.camera = cam
    w = bpy.data.worlds.new('room'); sc.world = w
    bg = w.node_tree.nodes.get('Background'); bg.inputs['Color'].default_value = (.82, .84, .87, 1); bg.inputs['Strength'].default_value = .55
    # Soft window light from the upper left (falls off toward the lower right) and a key light for crisp shadows.
    ld = bpy.data.lights.new('window', 'AREA'); ld.shape = 'RECTANGLE'; ld.size = 9; ld.size_y = 14
    ld.energy = 26000; ld.color = (1, .97, .93)
    ob = bpy.data.objects.new('window', ld); sc.collection.objects.link(ob)
    ob.location = P(-W * 1.1, H * .9, 2600)
    ob.rotation_euler = _look(np.array(P(-W * .1, H * .12, 0)) - np.array(ob.location))
    sd = bpy.data.lights.new('key', 'SUN'); sd.energy = 1.1; sd.angle = math.radians(4)
    so = bpy.data.objects.new('key', sd); sc.collection.objects.link(so)
    so.rotation_euler = _look(-np.array(P(-900, 1400, 1800)) / np.linalg.norm(P(-900, 1400, 1800)))
    return sc


def box(name, w, h, d, x, y, z, m, bev=4):
    """Rounded box; w, h, d along board x, y (up) and z (toward the viewer), all in px."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=P(x, y, z))
    ob = bpy.context.active_object; ob.name = name; ob.scale = (w * K, d * K, h * K)
    bpy.ops.object.transform_apply(scale=True)
    if bev:
        md = ob.modifiers.new('b', 'BEVEL'); md.width = min(bev, w / 2.1, h / 2.1, d / 2.1) * K; md.segments = 4
    ob.data.materials.append(m); ob.data.shade_smooth(); ob.data.set_sharp_from_angle(angle=math.radians(40))
    return ob


def cyl(name, r1, r2, length, x, y, z, m, cap=True):
    """Cylinder lying along board x."""
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=r1 * K, radius2=r2 * K, depth=length * K, end_fill_type='NGON' if cap else 'NOTHING',
                                    location=P(x, y, z), rotation=(0, math.pi / 2, 0))
    ob = bpy.context.active_object; ob.name = name
    ob.data.materials.append(m); ob.data.shade_smooth(); ob.data.set_sharp_from_angle(angle=math.radians(40))
    return ob


def brushed(name, along_x):
    m = mat(name, (.83, .84, .86), rough=.32, metal=1, coat=.2)
    nt = m.node_tree; p = nt.nodes.get('Principled BSDF')
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (.4, 90, 90) if along_x else (90, 90, .4)
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 6; nz.inputs['Detail'].default_value = 4
    rr = nt.nodes.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = .2; rr.inputs['To Max'].default_value = .45
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
    nt.links.new(nz.outputs['Fac'], rr.inputs['Value']); nt.links.new(rr.outputs['Result'], p.inputs['Roughness'])
    return m


def build():
    sc = setup()
    surface_maps()
    # Board surface: melamine, glossy coat, duller wiped patches.
    sm = mat('melamine', (.97, .97, .97), rough=.2, coat=.8)
    nt = sm.node_tree; p = nt.nodes.get('Principled BSDF')
    nt.links.new(img_tex(nt, os.path.join(TMP, 'surface.png')).outputs['Color'], p.inputs['Base Color'])
    rt = img_tex(nt, os.path.join(TMP, 'rough.png'), True)
    nt.links.new(rt.outputs['Color'], p.inputs['Roughness'])
    p.inputs['Coat Roughness'].default_value = .1; p.inputs['Specular IOR Level'].default_value = .4
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0), rotation=(math.pi / 2, 0, 0))
    pl = bpy.context.active_object; pl.scale = (W * K, H * K, 1); pl.data.materials.append(sm)
    # Frame: top, left and right aluminium bars with a dark rubber gasket on the inner edge.
    ah, av = brushed('alu_h', True), brushed('alu_v', False)
    box('top', W + 40, FR + 6, 26, 0, Y(FR / 2 - 3), 10, ah, 9)
    for sx in (-1, 1):
        box('side', FR + 6, HB + 10, 26, sx * (W / 2 - FR / 2 + 3), Y(HB / 2), 10, av, 9)
    rub = mat('rubber', (.11, .12, .14), rough=.7)
    box('g_top', W - 2 * FR, 4, 4, 0, Y(FR + 1), 2, rub, 0)
    for sx in (-1, 1):
        box('g_side', 4, HB - FR, 4, sx * (W / 2 - FR - 1), Y((HB + FR) / 2), 2, rub, 0)
    # Tray: back rail, shelf and front lip, grey plastic end and corner caps.
    box('rail', W + 40, 26, 30, 0, Y(HB + 10), 12, ah, 8)
    box('shelf', W + 40, 40, 112, 0, Y(H - 18), 56, ah, 8)
    box('lip', W + 40, 20, 10, 0, Y(H - 44), 108, ah, 4)
    cap = mat('cap', (.042, .05, .06), rough=.45, coat=.35)
    for sx in (-1, 1):
        box('corner', 52, 52, 34, sx * (W / 2 - 18), Y(18), 14, cap, 12)
        box('endcap', 44, TRAY + 10, 124, sx * (W / 2 - 14), Y(HB + TRAY / 2), 58, cap, 12)
    # Markers lying in the tray, and an eraser.
    barrel = mat('barrel', (.89, .9, .91), rough=.35, coat=.6)
    marks = [((.012, .013, .016), -560), ((.012, .12, .52), -300), ((.65, .028, .028), -40), ((.012, .25, .07), 220)] if W > 1200 else \
            [((.012, .013, .016), -380), ((.012, .12, .52), -150), ((.65, .028, .028), 80)]
    ry = Y(H - 38 - 13)
    for c, x in marks:
        pm = mat('marker', c, rough=.3, coat=.6)
        cyl('barrel', 12, 12, 150, x, ry, 50, barrel)
        cyl('band', 12.4, 12.4, 46, x + 18, ry, 50, pm, cap=False)
        cyl('mcap', 13.5, 13.5, 54, x + 100, ry, 50, pm)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=13.5 * K, location=P(x + 127, ry, 50))
        s = bpy.context.active_object; s.data.materials.append(pm); s.data.shade_smooth()
        cyl('end', 12, 9, 10, x - 79, ry, 50, pm)
        box('clip', 40, 5, 6, x + 100, ry, 65, pm, 1.5)
    ex = 560 if W > 1200 else 330
    box('eraser', 170, 26, 58, ex, ry + 4, 50, mat('eraser', (.025, .03, .035), rough=.4, coat=.4), 8)
    box('felt', 164, 12, 54, ex, ry - 12, 50, mat('felt', (.27, .29, .31), rough=1), 4)
    out = os.path.join(ROOT, f'whiteboard-{W}x{H}.png')
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)
    print('board', out, flush=True)


if __name__ == '__main__':
    build()
