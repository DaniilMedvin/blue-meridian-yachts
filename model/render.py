# blender -b yacht.blend -P render.py -- <папка> <сэмплы> <ширина> <свет> <ракурс>...
import math, sys
import bpy
from mathutils import Vector

out, spp, width, mood, *shots = sys.argv[sys.argv.index('--') + 1:]
sc = bpy.context.scene

CAMS = {  # позиция, цель, фокусное, соотношение сторон
    'stern': ((-43, -27, 6.5), (-3, 0, 3.6), 42, 16 / 9),
    'bow': ((44, -24, 5), (3, 0, 4), 42, 16 / 9),
    'side': ((0, -95, 5), (0, 0, 5), 72, 2.2),
    'top': ((-30, -34, 38), (-1, 0, 3), 42, 16 / 9),
    'aft_deck': ((-20.5, -2.2, 4.6), (-10, .6, 3.9), 22, 16 / 9),
    'sun_deck': ((-14.5, -4.5, 11.2), (-3, .5, 8.8), 24, 16 / 9),
    'foredeck': ((19.5, -4.5, 8.2), (8, 0, 5.8), 24, 16 / 9),
    'layers': ((-52, -62, 34), (0, 0, 5.5), 50, 1.3),
    'hull_close': ((3, -17, 3.2), (9.5, -4, 3), 40, 16 / 9),
}
MOODS = {  # высота солнца, азимут, экспозиция, сила внутреннего света
    'day': (32, -60, -1.2, .4),
    'dawn': (3.2, -148, .3, 1.6),
    'dusk': (.3, 165, 2.0, 1.0),
}
elev, az, expo, glow = MOODS[mood]

w = bpy.data.worlds.new('w')
sc.world = w
w.use_nodes = True
nt = w.node_tree
sky = nt.nodes.new('ShaderNodeTexSky')
sky.sky_type = 'MULTIPLE_SCATTERING'
sky.sun_elevation, sky.sun_rotation = math.radians(elev), math.radians(90 - az)
sky.sun_size = math.radians(1.2)
nt.links.new(sky.outputs[0], nt.nodes['Background'].inputs[0])
nt.nodes['Background'].inputs[1].default_value = .12

for n in ('light', 'uwlight', 'navred', 'navgreen', 'uwscreen', 'ceiling'):
    b = bpy.data.materials[n].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    b.default_value *= glow

hg = bpy.data.materials['hullglass'].node_tree.nodes['Principled BSDF']
hg.inputs['Emission Color'].default_value = (1, .55, .25, 1)
# Свет в иллюминаторах неровный, как от ламп за стеклом
ht = bpy.data.materials['hullglass'].node_tree
hp, hn, hr = ht.nodes.new('ShaderNodeNewGeometry'), ht.nodes.new('ShaderNodeTexNoise'), ht.nodes.new('ShaderNodeMapRange')
hn.inputs['Scale'].default_value = .55
hr.inputs['From Min'].default_value, hr.inputs['From Max'].default_value = .2, .8
hr.inputs['To Max'].default_value = {'day': 0, 'dawn': .22, 'dusk': .12}[mood]
ht.links.new(hp.outputs['Position'], hn.inputs['Vector'])
ht.links.new(hn.outputs[0], hr.inputs['Value'])
ht.links.new(hr.outputs[0], hg.inputs['Emission Strength'])

# Океан: частая рябь рядом, тот же тайл до горизонта
me = bpy.data.meshes.new('sea')
sea = bpy.data.objects.new('sea', me)
sc.collection.objects.link(sea)
o = sea.modifiers.new('o', 'OCEAN')
o.geometry_mode, o.repeat_x, o.repeat_y = 'GENERATE', 9, 9
o.spatial_size, o.resolution, o.viewport_resolution = 70, 14, 14
o.wave_scale, o.choppiness, o.wind_velocity, o.wave_scale_min = .42, 1.1, 6.5, .02
o.time = 3
sea.location = (-315, -315, 0)
bpy.context.view_layer.update()
bb = [sea.matrix_world @ Vector(c) for c in sea.bound_box]
sea.location.x -= sum(p.x for p in bb) / 8
sea.location.y -= sum(p.y for p in bb) / 8
m = bpy.data.materials.new('sea')
m.use_nodes = True
b = m.node_tree.nodes['Principled BSDF']
b.inputs['Base Color'].default_value = (.004, .022, .038, 1)
b.inputs['Roughness'].default_value = .06
b.inputs['IOR'].default_value = 1.333
ns = m.node_tree.nodes.new('ShaderNodeTexNoise')
ns.inputs['Scale'].default_value, ns.inputs['Detail'].default_value = 2.2, 8
tc = m.node_tree.nodes.new('ShaderNodeNewGeometry')
bp = m.node_tree.nodes.new('ShaderNodeBump')
bp.inputs['Strength'].default_value, bp.inputs['Distance'].default_value = .35, .06
m.node_tree.links.new(tc.outputs['Position'], ns.inputs['Vector'])
m.node_tree.links.new(ns.outputs[0], bp.inputs['Height'])
m.node_tree.links.new(bp.outputs[0], b.inputs['Normal'])
sea.data.materials.append(m)
far = bpy.data.meshes.new('far')
R = 9000
far.from_pydata([(-R, -R, -.6), (R, -R, -.6), (R, R, -.6), (-R, R, -.6)], [], [(0, 1, 2, 3)])
far.materials.append(m)
sc.collection.objects.link(bpy.data.objects.new('far', far))

layers = 'layers' in shots
for c in ('frames', 'engines'):
    bpy.data.collections[c].hide_render = not layers
if layers:
    sea.hide_render = bpy.data.objects['far'].hide_render = True
    for c, dz in (('hull', -7), ('frames', 0), ('engines', 0), ('cabins', 6.5), ('deck', 13), ('super', 13)):
        for ob in bpy.data.collections[c].objects:
            ob.location.z += dz

sc.render.engine = 'CYCLES'
cy = sc.cycles
cy.samples, cy.use_denoising, cy.denoiser = int(spp), True, 'OPENIMAGEDENOISE'
cy.max_bounces, cy.transmission_bounces, cy.transparent_max_bounces = 8, 8, 8
cy.sample_clamp_indirect, cy.caustics_reflective, cy.caustics_refractive = 6, False, False
sc.view_settings.view_transform, sc.view_settings.look = 'AgX', 'AgX - Medium High Contrast'
sc.view_settings.exposure = expo
sc.render.use_persistent_data = True
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.clip_end = 20000
for s in shots:
    pos, tgt, lens, ar = CAMS[s]
    cam.location = pos
    cam.rotation_euler = (Vector(tgt) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens
    sc.render.resolution_x, sc.render.resolution_y = int(width), int(int(width) / ar)
    sc.render.filepath = f'{out}/{mood}_{s}.png'
    bpy.ops.render.render(write_still=True)
