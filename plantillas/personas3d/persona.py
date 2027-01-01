"""Persona realista: cuerpo Rocketbox (Microsoft, MIT) -> malla limpia, subdividida, con piel PBR, ojos humedos y gestos FACS.
carga(nombre, dir) regresa (armadura, malla). Ver LEEME.md."""
import bpy, os, glob, numpy as np
from mathutils import Vector, Matrix, Quaternion, Euler
def nodo(t, tipo, **k):
    n = t.nodes.new(tipo)
    for a, v in k.items(): setattr(n, a, v)
    return n
def img(p, color=True):
    i = bpy.data.images.load(p, check_existing=True); i.colorspace_settings.name = 'sRGB' if color else 'Non-Color'; return i
def material(nombre): 
    m = bpy.data.materials.new(nombre); m.use_nodes = True; t = m.node_tree; return m, t, t.nodes['Principled BSDF']
def piel(nombre, d, pre, suf='', tono=(1, 1, 1), poros=1., brillo=1.):
    """color de foto + normal + especular; poros y vello procedurales; dispersion bajo la piel; el ojo se detecta por su lugar en el UV"""
    m, t, b = material(nombre); L = t.links.new; uv = nodo(t, 'ShaderNodeTexCoord'); c = nodo(t, 'ShaderNodeTexImage', image=img(f'{d}/{pre}_color{suf}.tga')); s = nodo(t, 'ShaderNodeTexImage', image=img(f'{d}/{pre}_specular{suf}.tga', False)); n = nodo(t, 'ShaderNodeTexImage', image=img(f'{d}/{pre}_normal{suf}.tga', False))
    mul = nodo(t, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); mul.inputs[0].default_value = 1; mul.inputs[7].default_value = (*tono, 1); L(c.outputs[0], mul.inputs[6]); ma = nodo(t, 'ShaderNodeTexNoise'); ma.inputs['Scale'].default_value = 28; ma.inputs['Detail'].default_value = 6; L(uv.outputs['Object'], ma.inputs[0])  # manchas leves de la piel
    hs = nodo(t, 'ShaderNodeHueSaturation'); mr = nodo(t, 'ShaderNodeMapRange'); mr.inputs[3].default_value = .90; mr.inputs[4].default_value = 1.10; L(ma.outputs[0], mr.inputs[0]); L(mr.outputs[0], hs.inputs['Value']); L(mul.outputs[2], hs.inputs['Color'])
    # ojo: UV cerca de (.265, .068)
    sx = nodo(t, 'ShaderNodeSeparateXYZ'); L(uv.outputs['UV'], sx.inputs[0]); dist = nodo(t, 'ShaderNodeVectorMath', operation='DISTANCE'); L(uv.outputs['UV'], dist.inputs[0]); dist.inputs[1].default_value = (.265, .075, 0); ojo = nodo(t, 'ShaderNodeMath', operation='LESS_THAN'); L(dist.outputs['Value'], ojo.inputs[0]); ojo.inputs[1].default_value = .082 if 'head' in pre else -1
    mc = nodo(t, 'ShaderNodeMix', data_type='RGBA'); L(ojo.outputs[0], mc.inputs[0]); L(hs.outputs[0], mc.inputs[6]); oj = nodo(t, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); oj.inputs[0].default_value = 1; oj.inputs[7].default_value = (.62, .56, .54, 1); L(c.outputs[0], oj.inputs[6]); L(oj.outputs[2], mc.inputs[7]); L(mc.outputs[2], b.inputs['Base Color'])
    ro = nodo(t, 'ShaderNodeMapRange'); ro.inputs[1].default_value = .0; ro.inputs[2].default_value = .5; ro.inputs[3].default_value = .62 / brillo; ro.inputs[4].default_value = .36 / brillo; L(s.outputs[0], ro.inputs[0]); mo = nodo(t, 'ShaderNodeMix'); L(ojo.outputs[0], mo.inputs[0]); L(ro.outputs[0], mo.inputs[2]); mo.inputs[3].default_value = .03; L(mo.outputs[0], b.inputs['Roughness'])
    nm = nodo(t, 'ShaderNodeNormalMap'); nm.inputs[0].default_value = .9; L(n.outputs[0], nm.inputs[1]); po = nodo(t, 'ShaderNodeTexVoronoi'); po.inputs['Scale'].default_value = 900; L(uv.outputs['Object'], po.inputs['Vector']); pn = nodo(t, 'ShaderNodeTexNoise'); pn.inputs['Scale'].default_value = 420; pn.inputs['Detail'].default_value = 4; L(uv.outputs['Object'], pn.inputs[0])
    su = nodo(t, 'ShaderNodeMath', operation='ADD'); L(po.outputs[0], su.inputs[0]); L(pn.outputs[0], su.inputs[1]); bu = nodo(t, 'ShaderNodeBump'); inv = nodo(t, 'ShaderNodeMath', operation='MULTIPLY_ADD'); L(ojo.outputs[0], inv.inputs[0]); inv.inputs[1].default_value = -.30 * poros; inv.inputs[2].default_value = .30 * poros; L(inv.outputs[0], bu.inputs['Strength']); bu.inputs['Distance'].default_value = .0009; L(su.outputs[0], bu.inputs['Height']); L(nm.outputs[0], bu.inputs['Normal']); L(bu.outputs[0], b.inputs['Normal'])
    b.subsurface_method = 'RANDOM_WALK_SKIN' if hasattr(b, 'subsurface_method') else None
    ss = nodo(t, 'ShaderNodeMath', operation='MULTIPLY_ADD'); L(ojo.outputs[0], ss.inputs[0]); ss.inputs[1].default_value = -.85; ss.inputs[2].default_value = .9; L(ss.outputs[0], b.inputs['Subsurface Weight']); b.inputs['Subsurface Radius'].default_value = (1., .36, .18); b.inputs['Subsurface Scale'].default_value = .0045; b.inputs['Specular IOR Level'].default_value = .45; return m
def alfa(nombre, d, pre, tono=(1, 1, 1)):
    m, t, b = material(nombre); c = nodo(t, 'ShaderNodeTexImage', image=img(f'{d}/{pre}_color.tga')); t.links.new(c.outputs[0], b.inputs['Base Color']); t.links.new(c.outputs[1], b.inputs['Alpha']); b.inputs['Roughness'].default_value = .5; return m
def carga(nombre, dr, facial=True, sub=2, tono=(1, 1, 1), suf=''):
    d = f'{dr}/{nombre}'; antes = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=f'{d}/{nombre}' + ('_facial' if facial else '') + '.fbx', use_anim=False); nu = [o for o in bpy.data.objects if o not in antes]
    A = next(o for o in nu if o.type == 'ARMATURE'); M = next(o for o in nu if o.type == 'MESH'); pre = M.data.materials[0].name.split('_')[0]
    for o in nu:
        if o.type == 'EMPTY': bpy.data.objects.remove(o)
    for i, mt in enumerate(list(M.data.materials)):
        k = 'body' if 'body' in mt.name else 'opacity' if 'opac' in mt.name else 'head'; M.data.materials[i] = alfa(k, d, f'{pre}_opacity') if k == 'opacity' else piel(k, d, f'{pre}_{k}', suf if k == 'head' else '', tono)
    if A.animation_data: A.animation_data_clear()
    if sub:
        s = M.modifiers.new('sub', 'SUBSURF'); s.levels = 0; s.render_levels = sub; s.boundary_smooth = 'PRESERVE_CORNERS'
    for p in M.data.polygons: p.use_smooth = True
    return A, M
def gesto(M, **k):
    for a, v in k.items():
        q = [b for b in M.data.shape_keys.key_blocks if b.name.lower().endswith(a.lower())]
        assert q, a; q[0].value = v
def motor(muestras, x=1080, y=1920, esc=100, hilos=4, ruido=.04):
    S = bpy.context.scene; S.render.engine = 'CYCLES'; c = S.cycles; c.device = 'CPU'; c.samples = muestras; c.use_adaptive_sampling = True; c.adaptive_threshold = ruido; c.use_denoising = True; c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 4; c.volume_bounces = 0; c.transparent_max_bounces = 12; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4
    S.render.threads_mode = 'FIXED'; S.render.threads = hilos; S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = x, y, esc; S.render.use_persistent_data = True; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.render.image_settings.file_format = 'PNG'; S.render.fps = 30; return S
def camara(pos, mira, mm, fstop=None, foco=None):
    c = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', c); bpy.context.collection.objects.link(o); o.location = pos; o.rotation_euler = (Vector(mira) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); c.sensor_fit = 'VERTICAL'; c.sensor_height = 36; c.lens = mm
    if fstop: c.dof.use_dof = True; c.dof.aperture_fstop = fstop; c.dof.focus_distance = (Vector(foco) - Vector(pos)).length if isinstance(foco, tuple) else foco or (Vector(mira) - Vector(pos)).length; c.dof.aperture_blades = 7
    bpy.context.scene.camera = o; return o
def area(pos, mira, tam, W, col=(1, 1, 1)):
    l = bpy.data.lights.new('a', 'AREA'); l.size = tam; l.energy = W; l.color = col; o = bpy.data.objects.new('a', l); bpy.context.collection.objects.link(o); o.location = pos; o.rotation_euler = (Vector(mira) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); return o
