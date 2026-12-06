"""Photoreal 3D objects for whiteboard reels, rendered with Blender Cycles (the `bpy` module) as transparent sprites.

    <venv-3d>/bin/python objects.py [kind ...]   ->  assets/objects/<kind>.webp (800x800, alpha) + <kind>.json

Each object is modelled in px units (K blender units per px) and seen by an orthographic camera tilted 15 degrees
down, so circles read as ellipses about 0.26 tall like the vector sketches; 1 sprite px = 1 board px at s = 1, and
the sprite centre is the object's (x, y) in OBJ(). A studio softbox from the upper left (the board's light), a fill,
a rim and a gradient world light it; a shadow catcher keeps the real contact shadow in the alpha. A Workbench pass
with one flat colour per material and face orientation is traced with OpenCV into the polylines the hand draws
before the render wipes in (<kind>.json: {size, bounds, lines}).
"""
import json
import math
import os
import sys

import bpy  # first: the bpy wheel puts bmesh and mathutils on the path
import bmesh
import cv2
import numpy as np

K = .01                       # blender units per px
TH = math.radians(15)         # camera tilt
SZ, RES = 400, 800            # sprite size in px at s = 1, render resolution (2x)
OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'objects'))
TMP = os.path.join(OUT, '_tmp')


def zof(sy):
    """World z of a point on the object axis that appears at screen y = sy px (down positive)."""
    return -sy * K / math.cos(TH)


# ---------- scene ----------
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = 96
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 16
    sc.cycles.transmission_bounces = 16
    sc.cycles.glossy_bounces = 8
    sc.cycles.transparent_max_bounces = 16
    sc.render.film_transparent = True
    sc.cycles.film_transparent_glass = True
    sc.render.resolution_x = sc.render.resolution_y = RES
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'
    # Khronos PBR Neutral keeps base colours true (lemon yellow stays yellow); AgX washes bright saturated colours out.
    sc.view_settings.view_transform = 'Khronos PBR Neutral'
    sc.view_settings.exposure = -.9   # the softbox key is strong; keep yellows and reds from clipping
    # Camera: orthographic, tilted down 15 degrees, centred on the world origin.
    cd = bpy.data.cameras.new('cam'); cd.type = 'ORTHO'; cd.ortho_scale = SZ * K
    cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam)
    cam.rotation_euler = (math.pi / 2 - TH, 0, 0)
    cam.location = (0, -30 * math.cos(TH), 30 * math.sin(TH))
    cd.clip_end = 100
    sc.camera = cam
    # World: soft studio gradient (bright above, darker below) for believable reflections.
    w = bpy.data.worlds.new('studio'); sc.world = w
    nt = w.node_tree; nt.nodes.clear()
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    ramp = nt.nodes.new('ShaderNodeValToRGB'); bg = nt.nodes.new('ShaderNodeBackground'); out = nt.nodes.new('ShaderNodeOutputWorld')
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -1   # direction z -1..1 -> 0..1
    nt.links.new(tc.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], mr.inputs['Value'])
    nt.links.new(mr.outputs['Result'], ramp.inputs[0])
    # A bright room: light grey floor and walls at the horizon, a brighter ceiling (the board's room, not a void).
    ramp.color_ramp.elements[0].position = .3; ramp.color_ramp.elements[0].color = (.42, .43, .45, 1)
    ramp.color_ramp.elements[1].position = .7; ramp.color_ramp.elements[1].color = (.95, .96, 1, 1)
    nt.links.new(ramp.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = .2
    nt.links.new(bg.outputs[0], out.inputs[0])
    # Lights (blender units are metres; the objects are about 2-3 m tall here).
    def area(name, loc, energy, size, color=(1, 1, 1), shadow=True):
        ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.size = size; ld.color = color
        ld.use_shadow = shadow   # only the key casts, so every object's shadow falls right like the board's
        ob = bpy.data.objects.new(name, ld); sc.collection.objects.link(ob); ob.location = loc
        d = -np.array(loc); d /= np.linalg.norm(d)
        ob.rotation_euler = _look(d)
        return ob
    area('key', (-5.5, -6.5, 7.5), 3000, 4.5, (1, .97, .92))
    area('fill', (6.5, -5, 2.5), 220, 6, (.92, .96, 1), shadow=False)
    area('rim', (2.5, 6, 5), 1400, 3, shadow=False)
    return sc


def _look(d):
    from mathutils import Vector
    return Vector(d).to_track_quat('-Z', 'Y').to_euler()


def ground(zg):
    """Shadow catcher under the object, and a white board behind it that only reflections and refraction see, so
    glass and water show a whiteboard through them instead of the dark lower half of the studio sky."""
    white = mat('board_white', (.95, .95, .94), rough=.5)
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, zg))
    g = bpy.context.active_object; g.name = 'ground'; g.is_shadow_catcher = True; g.data.materials.append(white)
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 3.5, zg + 10), rotation=(math.pi / 2, 0, 0))
    b = bpy.context.active_object; b.name = 'backdrop'; b.data.materials.append(white)
    b.visible_camera = False; b.visible_shadow = False
    return g


# ---------- materials ----------
def mat(name, color, rough=.4, metal=0., coat=0., trans=0., ior=1.45, sss=0., sss_r=(1, .5, .3), bump=None, alpha=1.):
    m = bpy.data.materials.new(name)
    nt = m.node_tree; p = nt.nodes.get('Principled BSDF')
    c = color if len(color) == 4 else (*color, 1)
    p.inputs['Base Color'].default_value = c
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    p.inputs['Coat Weight'].default_value = coat
    p.inputs['Coat Roughness'].default_value = .05
    p.inputs['Transmission Weight'].default_value = trans
    p.inputs['IOR'].default_value = ior
    p.inputs['Subsurface Weight'].default_value = sss
    p.inputs['Subsurface Radius'].default_value = sss_r
    p.inputs['Subsurface Scale'].default_value = .05
    p.inputs['Alpha'].default_value = alpha
    if bump:   # (kind, scale, strength, distance): fine surface detail
        kind, scale, strength, dist = bump
        tex = nt.nodes.new('ShaderNodeTexVoronoi' if kind == 'voronoi' else 'ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value = scale
        if kind == 'noise': tex.inputs['Detail'].default_value = 8
        tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], tex.inputs['Vector'])
        b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = strength; b.inputs['Distance'].default_value = dist
        nt.links.new(tex.outputs['Distance' if kind == 'voronoi' else 'Fac'], b.inputs['Height'])
        nt.links.new(b.outputs['Normal'], p.inputs['Normal'])
    m.diffuse_color = c
    return m


def flesh_mat():
    """Cut lemon face: juicy flesh in 8 segments, white pith ring, yellow peel rim (object-space radius 0..1)."""
    m = mat('flesh', (.98, .86, .36), rough=.25, sss=.4, sss_r=(1, .8, .3), coat=.6, bump=('voronoi', 160, .35, .003))
    nt = m.node_tree; p = nt.nodes.get('Principled BSDF')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    grad = nt.nodes.new('ShaderNodeTexGradient'); grad.gradient_type = 'RADIAL'
    nt.links.new(tc.outputs['Object'], grad.inputs['Vector'])
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 8
    nt.links.new(grad.outputs['Fac'], mul.inputs[0])
    fr = nt.nodes.new('ShaderNodeMath'); fr.operation = 'FRACT'; nt.links.new(mul.outputs[0], fr.inputs[0])
    seg = nt.nodes.new('ShaderNodeMapRange'); seg.inputs['From Min'].default_value = 0; seg.inputs['From Max'].default_value = .5
    pp = nt.nodes.new('ShaderNodeMath'); pp.operation = 'PINGPONG'; pp.inputs[1].default_value = .5
    nt.links.new(fr.outputs[0], pp.inputs[0]); nt.links.new(pp.outputs[0], seg.inputs['Value'])
    ln = nt.nodes.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; nt.links.new(tc.outputs['Object'], ln.inputs[0])
    ramp_r = nt.nodes.new('ShaderNodeValToRGB')      # radius: centre pith, flesh, pith ring, peel
    els = ramp_r.color_ramp.elements
    els[0].position = .0; els[0].color = (.99, .96, .85, 1)
    els[1].position = .1; els[1].color = (.96, .72, .1, 1)   # juicy flesh, deeper toward the rind
    for pos, col in ((.8, (.94, .66, .06, 1)), (.86, (.99, .97, .88, 1)), (.93, (.99, .97, .88, 1)), (.95, (.95, .76, .05, 1))):
        e = els.new(pos); e.color = col
    nt.links.new(ln.outputs['Value'], ramp_r.inputs[0])
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MIX'
    ramp_s = nt.nodes.new('ShaderNodeMapRange'); ramp_s.inputs['From Min'].default_value = .04; ramp_s.inputs['From Max'].default_value = .0
    nt.links.new(seg.outputs['Result'], ramp_s.inputs['Value'])
    nt.links.new(ramp_s.outputs['Result'], mix.inputs['Factor'])
    nt.links.new(ramp_r.outputs['Color'], mix.inputs['A'])
    mix.inputs['B'].default_value = (.99, .96, .86, 1)
    nt.links.new(mix.outputs['Result'], p.inputs['Base Color'])
    return m


# ---------- geometry ----------
def finish(ob, m, sharp=40, flat=False, organic=False):
    """flat: box-like, so the outline separates its faces; organic: one smooth surface, no lines across it."""
    ob.data.materials.append(m) if m else None
    ob.data.shade_smooth(); ob.data.set_sharp_from_angle(angle=math.radians(sharp))
    ob['flat'] = flat; ob['organic'] = organic
    return ob


def link(name, me):
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob


def lathe(name, prof, m, seg=128, sharp=40):
    """prof: [(radius_px, screen_y_px)] from top to bottom, on the axis x = 0."""
    # Split long segments: with smooth shading a wall made of one tall segment interpolates its corner normals over
    # its whole height, which bends refraction in glass into black streaks.
    fine = [prof[0]]
    for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
        n = max(1, math.ceil(math.hypot(r1 - r0, y1 - y0) / 6))
        fine += [(r0 + (r1 - r0) * i / n, y0 + (y1 - y0) * i / n) for i in range(1, n + 1)]
    bm = bmesh.new()
    vs = [bm.verts.new((r * K, 0, zof(sy))) for r, sy in fine]
    es = [bm.edges.new((vs[i], vs[i + 1])) for i in range(len(vs) - 1)]
    bmesh.ops.spin(bm, geom=vs + es, cent=(0, 0, 0), axis=(0, 0, 1), angle=2 * math.pi, steps=seg, use_duplicate=False)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return finish(link(name, me), m, sharp)


def rbox(name, w, d, h, loc, m, bev=4, rot=0., flat=True):
    """Rounded box, sizes in px; loc in blender units."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=(0, 0, rot))
    ob = bpy.context.active_object; ob.name = name; ob.scale = (w * K, d * K, h * K)
    bpy.ops.object.transform_apply(scale=True)
    md = ob.modifiers.new('bevel', 'BEVEL'); md.width = bev * K; md.segments = 4; md.limit_method = 'ANGLE'
    bpy.ops.object.modifier_apply(modifier='bevel')
    return finish(ob, m, 35, flat)


def ellipsoid(name, a, b, c, loc, m, shape=None, cut=None, seg=96):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=1, location=(0, 0, 0))
    ob = bpy.context.active_object; ob.name = name
    me = ob.data
    if shape:
        for v in me.vertices: v.co = shape(v.co)
    if cut is not None:   # keep the part below z = cut (object space) and cap it
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, cut), plane_no=(0, 0, 1), clear_outer=True)
        edges = [e for e in bm.edges if e.is_boundary]
        f = bmesh.ops.edgeloop_fill(bm, edges=edges)
        bm.to_mesh(me); bm.free()
    ob.scale = (a * K, b * K, c * K); ob.location = loc
    return finish(ob, m, 60, organic=True)


# ---------- the objects (dimensions follow the vector sketches in engine.html) ----------
def jar():
    glass = mat('jar_glass', (1, 1, 1), rough=.02, trans=1, ior=1.5)
    sh = lathe('jar', [(0, -60), (63, -60), (69, -55), (70, -50), (70, 93), (67, 99), (60, 101), (0, 101)], glass)
    md = sh.modifiers.new('wall', 'SOLIDIFY'); md.thickness = 3 * K; md.offset = -1
    honey = mat('honey', (.8, .3, .01), rough=.08, coat=.3, sss=1, sss_r=(1, .32, .04))
    honey.node_tree.nodes.get('Principled BSDF').inputs['Subsurface Scale'].default_value = .2
    lathe('honey', [(0, -44), (65.5, -44), (66.5, -40), (66.5, 92), (63, 96), (0, 96)], honey)
    lid = mat('lid', (.72, .08, .06), rough=.32, metal=.55, coat=.4, bump=('noise', 220, .08, .002))
    lathe('lid', [(0, -98), (70, -98), (74, -95), (75, -90), (75, -66), (73, -62), (0, -62)], lid, sharp=50)
    paper = mat('label', (.96, .92, .82), rough=.7, bump=('noise', 120, .05, .002))
    lathe('label', [(70.9, 2), (70.9, 54)], paper)
    return zof(101)


def mug():
    cer = mat('ceramic', (.5, .05, .04), rough=.16, coat=.8)
    lathe('mug', [(0, -56), (57, -56), (57.5, -66), (60, -70.5), (64, -71), (68, -68.5), (66.5, 40), (63, 78), (58, 83), (0, 83)], cer, sharp=55)
    tea = mat('tea', (.25, .1, .03), rough=.03, coat=1)
    lathe('tea', [(0, -60), (57.6, -60)], tea)
    bpy.ops.mesh.primitive_torus_add(major_radius=34 * K, minor_radius=9 * K, major_segments=96, minor_segments=32,
                                     location=(64 * K, 0, zof(4)), rotation=(math.pi / 2, 0, 0))
    h = bpy.context.active_object; h.name = 'handle'; h.scale = (1, 1.28, 1)
    bpy.ops.object.transform_apply(scale=True)
    bm = bmesh.new(); bm.from_mesh(h.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.x < -10 * K], context='VERTS')
    bm.to_mesh(h.data); bm.free()
    finish(h, cer, 60)
    return zof(83)


def glass():
    gl = mat('glass', (1, 1, 1), rough=.01, trans=1, ior=1.5)
    lathe('glass', [(0, 86), (48, 86), (60, -99), (62, -101), (64, -99), (52, 96), (49, 100), (0, 100)], gl, sharp=70)
    water = mat('water', (.55, .8, 1), rough=0, trans=1, ior=1.33)
    lathe('water', [(0, -15), (54.4, -15), (47.6, 85), (0, 85)], water, sharp=50)
    return zof(100)


def bottle():
    gl = mat('bottle_glass', (.18, .45, .22), rough=.04, trans=.95, ior=1.5)
    lathe('bottle', [(0, -112), (17, -112), (19, -110), (19, -72), (24, -62), (34, -52), (44, -40), (49, -26), (50, -10),
                     (50, 130), (47, 135), (0, 135)], gl, sharp=70)
    liquid = mat('vinegar', (1, .78, .45), rough=0, trans=1, ior=1.34)
    lathe('liquid', [(0, -30), (46.5, -30), (46.5, 130), (0, 130)], liquid)
    cap = mat('cap', (.03, .03, .035), rough=.35, bump=('noise', 300, .15, .003))
    lathe('cap', [(0, -140), (20, -140), (22, -137), (22, -112), (0, -112)], cap)
    paper = mat('label', (.96, .93, .84), rough=.7)
    lathe('label', [(50.9, 22), (50.9, 88)], paper)
    return zof(135)


def lemon():
    """A whole lemon lying on its side: lathed along x with a small nub at each end, a stem and a leaf."""
    peel = mat('peel', (.85, .6, .02), rough=.5, sss=.1, sss_r=(1, .75, .2), bump=('voronoi', 75, .45, .006))
    prof = []
    for i in range(61):
        x = -100 + 200 * i / 60
        body = 64 * math.sqrt(max(0., 1 - (x / 90) ** 2))
        nub = 9 * math.sqrt(max(0., 1 - ((abs(x) - 86) / 14) ** 2)) if abs(x) > 72 else 0
        prof.append(((body ** 4 + nub ** 4) ** .25, x))
    ob = lathe('lemon', prof, peel, seg=96, sharp=80); ob['organic'] = True
    ob.rotation_euler = (0, math.pi / 2, 0)
    stem = mat('stem', (.32, .3, .12), rough=.7)
    bpy.ops.mesh.primitive_cylinder_add(radius=4 * K, depth=12 * K, location=(104 * K, 0, 0), rotation=(0, math.pi / 2, 0))
    finish(bpy.context.active_object, stem, 40, organic=True)
    leafm = mat('leaf', (.1, .36, .08), rough=.35, coat=.5)
    bpy.ops.mesh.primitive_circle_add(vertices=64, radius=1, fill_type='NGON', location=(0, 0, 0))
    lf = bpy.context.active_object; lf.name = 'leaf'
    for v in lf.data.vertices:   # pointed leaf: widest a third of the way from the stem
        v.co.y *= .42 * (1 - .45 * max(0., v.co.x)) * (1 - .25 * max(0., -v.co.x))
    lf.scale = (40 * K, 40 * K, 1)
    lf.rotation_euler = (math.radians(55), math.radians(-35), 0)
    lf.location = ((108 + 40 * math.cos(math.radians(35))) * K, 0, 40 * math.sin(math.radians(35)) * K)
    md = lf.modifiers.new('s', 'SOLIDIFY'); md.thickness = 1.5 * K
    finish(lf, leafm, 60, organic=True)
    from mathutils import Matrix
    turn = Matrix.Rotation(math.radians(-22), 4, 'Z')   # three-quarter view
    bpy.context.view_layer.update()   # matrix_world is stale until the scene updates
    for o in bpy.context.scene.objects:
        if o.type == 'MESH': o.matrix_world = turn @ o.matrix_world
    return -64 * K


def lemon_half():
    peel = mat('peel', (.95, .72, .04), rough=.42, sss=.15, sss_r=(1, .7, .2), bump=('voronoi', 70, .35, .004))
    ob = ellipsoid('half', 100, 100, 78, (0, 0, zof(0)), peel, cut=0)
    fm = flesh_mat(); ob.data.materials.append(fm)
    # The cap face made by the cut is the face with the most vertices pointing up: give it the flesh.
    cap = max(ob.data.polygons, key=lambda p: len(p.vertices))
    cap.material_index = 1; cap.use_smooth = False
    return zof(0) - .78


def drop():
    water = mat('drop', (.3, .62, .98), rough=0, trans=.9, ior=1.33)
    prof = [(0, -80), (12, -62), (24, -44), (36, -26), (47.6, -7.5)]
    for a in range(-25, 91, 5):
        r = math.radians(a); prof.append((55 * math.cos(r), 20 + 55 * math.sin(r)))
    lathe('drop', prof, water, sharp=80)['organic'] = True
    return zof(75)


def box():
    card = mat('carton', (.85, .33, .08), rough=.55, bump=('noise', 90, .06, .002))
    rot = math.radians(-28)
    rbox('box', 150, 96, 200, (12 * K, 0, zof(8)), card, bev=3, rot=rot)
    paper = mat('label', (.97, .94, .86), rough=.6)
    lab = rbox('labelplate', 110, 1.2, 76, (0, 0, 0), paper, bev=.4, rot=0)
    from mathutils import Matrix, Vector
    n = Vector((math.sin(rot), -math.cos(rot), 0))   # the box's front normal
    lab.rotation_euler = (0, 0, rot); lab.location = Vector((12 * K, 0, zof(8) + 4 * K)) + n * (48.6 * K)
    return zof(8) - 100 * K


def sponge():
    rot = math.radians(-20)
    soft = mat('sponge', (.95, .78, .12), rough=.95, sss=.1, bump=('voronoi', 45, .9, .02))
    rbox('sponge', 205, 100, 58, (0, 0, zof(18)), soft, bev=6, rot=rot)
    scrub = mat('scrub', (.08, .45, .2), rough=1, bump=('noise', 140, .7, .01))
    rbox('scrub', 205, 100, 22, (0, 0, zof(18) + 40 * K), scrub, bev=3, rot=rot)
    return zof(18) - 29 * K


def bowl():
    cer = mat('bowl', (.13, .25, .66), rough=.18, coat=.8)
    prof = [(0, 50), (40, 46), (76, 30), (102, 4), (116, -20), (119, -30), (121, -33), (124, -32), (125, -29),
            (119, 0), (102, 28), (76, 50), (48, 63), (45, 72), (0, 72)]
    lathe('bowl', prof, cer, sharp=50)
    soup = mat('broth', (.78, .55, .2), rough=.04, coat=1, sss=.3)
    lathe('soup', [(0, -20), (115.5, -20)], soup)
    return zof(72)


def spray():
    plastic = mat('bottle_plastic', (.16, .38, .85), rough=.22, trans=.55, ior=1.46, coat=.5)
    lathe('spray', [(0, -80), (20, -80), (22, -77), (22, -40), (34, -35), (48, -30), (55, -21), (55, 134), (51, 140), (0, 140)], plastic, sharp=60)
    white = mat('head', (.93, .93, .92), rough=.3, coat=.3)
    head = [(-40, -76), (-40, -122), (-34, -126), (58, -126), (88, -112), (60, -96), (26, -96), (26, -76)]
    bm = bmesh.new()
    vs = [bm.verts.new((x * K, 0, zof(y))) for x, y in head]
    f = bm.faces.new(vs)
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [g for g in ext['geom'] if isinstance(g, bmesh.types.BMVert)]: v.co.y += 44 * K
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, -22 * K, 0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('head'); bm.to_mesh(me); bm.free()
    ob = link('head', me); md = ob.modifiers.new('b', 'BEVEL'); md.width = 3 * K; md.segments = 3; md.limit_method = 'ANGLE'
    finish(ob, white, 35, flat=True)
    trig = [(26, -96), (48, -58), (34, -52), (24, -80)]
    bm = bmesh.new(); vs = [bm.verts.new((x * K, 0, zof(y))) for x, y in trig]; f = bm.faces.new(vs)
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [g for g in ext['geom'] if isinstance(g, bmesh.types.BMVert)]: v.co.y += 22 * K
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, -11 * K, 0)); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('trigger'); bm.to_mesh(me); bm.free()
    finish(link('trigger', me), mat('trig', (.75, .76, .78), rough=.35), 35, flat=True)
    paper = mat('label', (.97, .97, .95), rough=.6)
    lathe('label', [(55.9, 18), (55.9, 86)], paper)
    return zof(140)


def germ():
    g = mat('germ', (.18, .62, .22), rough=.3, coat=.4, sss=.4, sss_r=(.4, 1, .3), bump=('noise', 14, .5, .03))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=50 * K, location=(0, 0, 0))
    finish(bpy.context.active_object, g, 80, organic=True)
    n = 18
    for i in range(n):   # spikes on a Fibonacci sphere, each with a knob
        y = 1 - 2 * (i + .5) / n; r = math.sqrt(1 - y * y); a = i * math.pi * (3 - math.sqrt(5))
        d = np.array([math.cos(a) * r, y, math.sin(a) * r])
        mid = d * 62 * K; tip = d * 76 * K
        bpy.ops.mesh.primitive_cylinder_add(radius=4 * K, depth=26 * K, location=tuple(mid))
        c = bpy.context.active_object; c.rotation_euler = _look(-d); finish(c, g, 40, organic=True)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=8 * K, location=tuple(tip))
        finish(bpy.context.active_object, g, 80, organic=True)
    return -80 * K


KINDS = {'jar': jar, 'mug': mug, 'glass': glass, 'bottle': bottle, 'lemon': lemon, 'lemonHalf': lemon_half, 'drop': drop,
         'box': box, 'sponge': sponge, 'bowl': bowl, 'spray': spray, 'germ': germ}
SEE_THROUGH = {'glass', 'bottle', 'drop', 'spray'}   # their insides (water, liquid) get traced too


# ---------- outline tracing ----------
def label_pass(path, hide=()):
    """Flat colours per material and face orientation (Cycles emission, 1 sample, no pixel filter), for edge tracing.
    Workbench would be simpler but needs an OpenGL (EGL) context, which headless servers often lack."""
    sc = bpy.context.scene
    sc.cycles.samples = 1; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = False
    sc.cycles.filter_width = .01; sc.cycles.max_bounces = 0
    sc.render.dither_intensity = 0   # dither noise would split each flat colour into speckles
    sc.render.film_transparent = True
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    for ob in sc.objects:
        if ob.type == 'LIGHT': ob.hide_render = True
    rng = np.random.default_rng(7); cache = {}

    def flat(rgb):
        m = bpy.data.materials.new('lbl'); nt = m.node_tree; nt.nodes.clear()
        e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*rgb, 1)
        o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs['Surface'])
        return m
    for ob in sc.objects:
        if ob.type != 'MESH': continue
        ob.hide_render = ob.name in ('ground', 'backdrop') or ob.name in hide
        if ob.hide_render: continue
        me = ob.data
        nm = ob.matrix_world.to_3x3().normalized()
        new_idx = []
        for p in me.polygons:
            n = nm @ p.normal
            if ob.get('organic'): b = 'side'
            elif n.z > .55: b = 'top'
            elif n.z < -.55: b = 'bot'
            elif ob.get('flat'): b = ('x+' if n.x > 0 else 'x-') if abs(n.x) > abs(n.y) else ('y+' if n.y > 0 else 'y-')
            else: b = 'side'
            src = me.materials[p.material_index].name if me.materials else 'none'
            key = (ob.name, src, b)
            if key not in cache: cache[key] = flat(rng.uniform(.05, .95, 3))
            new_idx.append(key)
        keys = list(dict.fromkeys(new_idx)); me.materials.clear()
        for k in keys: me.materials.append(cache[k])
        for p, k in zip(me.polygons, new_idx): p.material_index = keys.index(k)
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def trace(paths, bounds_from):
    imgs = [cv2.imread(p, cv2.IMREAD_UNCHANGED) for p in paths]
    beauty = cv2.imread(bounds_from, cv2.IMREAD_UNCHANGED)
    a = imgs[0][..., 3] > 127
    drawn = np.zeros(a.shape, np.uint8)
    lines = []

    def add_runs(cnt, closed, min_len=10):
        pts = cnt[:, 0, :]
        ok = drawn[pts[:, 1], pts[:, 0]] == 0
        runs, cur = [], []
        for p, k in zip(pts, ok):
            if k: cur.append(p)
            elif cur: runs.append(cur); cur = []
        if cur:
            if closed and runs and ok[0]: runs[0] = cur + runs[0]
            else: runs.append(cur)
        loop = closed and len(runs) == 1 and len(runs[0]) == len(pts)
        for r in runs:
            if len(r) < min_len: continue
            r = np.array(r, np.int32).reshape(-1, 1, 2)
            s = cv2.approxPolyDP(r, 1.3, loop)[:, 0, :]
            if loop: s = np.vstack([s, s[:1]])   # an open curve that ends where it starts loses its last segment
            lines.append(s)
            cv2.polylines(drawn, [r], loop, 255, 7)

    sil, _ = cv2.findContours(a.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    for c in sorted(sil, key=cv2.contourArea, reverse=True):
        if cv2.contourArea(c) > 120: add_runs(c, True)
    for im in imgs:
        al = im[..., 3] > 127
        rgb = im[..., :3].reshape(-1, 3)[al.reshape(-1)]
        cols, counts = np.unique(rgb, axis=0, return_counts=True)
        regs = []
        for col, n in zip(cols, counts):
            if n < 140: continue
            m = (np.all(im[..., :3] == col, axis=-1) & al).astype(np.uint8)
            m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
            cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
            regs += [c for c in cs if cv2.contourArea(c) > 140]
        for c in sorted(regs, key=cv2.contourArea, reverse=True): add_runs(c, True)
    k = SZ / RES
    out = [[[round(float(x) * k - SZ / 2, 1), round(float(y) * k - SZ / 2, 1)] for x, y in ln] for ln in lines]
    ys, xs = np.nonzero(beauty[..., 3] > 20)
    b = [round(float(xs.min()) * k - SZ / 2, 1), round(float(ys.min()) * k - SZ / 2, 1),
         round(float(xs.max() - xs.min()) * k, 1), round(float(ys.max() - ys.min()) * k, 1)]
    # Where the object meets the board, for the engine's contact shadow: [centre x, bottom y, half width].
    oy, ox = np.nonzero(a)
    low = ox[oy >= oy.max() - RES * .03]
    base = [round((float(low.min() + low.max()) / 2) * k - SZ / 2, 1), round(float(oy.max()) * k - SZ / 2, 1),
            round(float(low.max() - low.min()) / 2 * k, 1)]
    return out, b, base


def build(kind):
    reset()
    zg = KINDS[kind]()
    ground(zg)
    os.makedirs(TMP, exist_ok=True)
    sc = bpy.context.scene
    beauty = os.path.join(TMP, f'{kind}.png'); sc.render.filepath = beauty
    bpy.ops.render.render(write_still=True)
    lab = [os.path.join(TMP, f'{kind}_lbl.png')]
    see = [o.name for o in sc.objects if o.type == 'MESH' and o.name.split('.')[0] in ('glass', 'bottle', 'drop', 'spray')]
    label_pass(lab[0])
    if kind in SEE_THROUGH and kind != 'drop':
        lab.append(os.path.join(TMP, f'{kind}_lbl2.png')); label_pass(lab[1], hide=set(see))
    im = cv2.imread(beauty, cv2.IMREAD_UNCHANGED)
    # Keep the contact shadow and a short cast shadow; the shadow catcher also catches the darkened world dome far
    # from the object, which would print a grey haze over the board.
    obj = (cv2.imread(lab[0], cv2.IMREAD_UNCHANGED)[..., 3] > 127).astype(np.uint8)
    d = cv2.distanceTransform(1 - obj, cv2.DIST_L2, 5)
    fall = np.clip(1 - d / (RES * .14), 0, 1) ** 1.6
    im[..., 3] = np.where(obj > 0, im[..., 3], im[..., 3] * fall).astype(np.uint8)
    cv2.imwrite(beauty, im)
    lines, bounds, base = trace(lab, beauty)
    cv2.imwrite(os.path.join(OUT, f'{kind}.webp'), im, [cv2.IMWRITE_WEBP_QUALITY, 92])
    with open(os.path.join(OUT, f'{kind}.json'), 'w') as fh:
        json.dump({'size': SZ, 'bounds': bounds, 'base': base, 'lines': lines}, fh, separators=(',', ':'))
    print(f'{kind}: {len(lines)} lines, {sum(len(l) for l in lines)} points, bounds {bounds}', flush=True)


def retrace(kind):
    """Trace the outline again from the last renders in _tmp (after changing trace(), without rendering)."""
    lab = [p for p in (os.path.join(TMP, f'{kind}_lbl.png'), os.path.join(TMP, f'{kind}_lbl2.png')) if os.path.exists(p)]
    lines, bounds, base = trace(lab, os.path.join(TMP, f'{kind}.png'))
    with open(os.path.join(OUT, f'{kind}.json'), 'w') as fh:
        json.dump({'size': SZ, 'bounds': bounds, 'base': base, 'lines': lines}, fh, separators=(',', ':'))
    print(f'{kind}: retraced, {len(lines)} lines', flush=True)


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if a != '--retrace']
    for kd in (args or list(KINDS)):
        retrace(kd) if '--retrace' in sys.argv else build(kd)
