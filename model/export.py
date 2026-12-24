# blender -b yacht.blend -P export.py: запекает AO в общий атлас (UV2) и пишет GLB для сайта
import os
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sc = bpy.context.scene
SKIP = ('glass', 'clear', 'light', 'uwlight', 'navred', 'navgreen', 'uwscreen', 'ceiling')
baked = []
for col in bpy.data.collections:
    for o in col.objects:
        mat = o.name.split('__')[1]
        if col.name in ('frames', 'engines') or mat in SKIP:
            o.hide_render = True
        else:
            baked.append(o)

bpy.ops.object.select_all(action='DESELECT')
for o in baked:
    o.data.uv_layers.active = o.data.uv_layers.new(name='ao')
    o.select_set(True)
bpy.context.view_layer.objects.active = baked[0]
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.0006, area_weight=0, scale_to_bounds=False)
# smart_project накладывает часть островов друг на друга, поэтому укладываем заново
bpy.ops.uv.select_all(action='SELECT')
bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=.0012, shape_method='CONCAVE')
bpy.ops.object.mode_set(mode='OBJECT')

img = bpy.data.images.new('ao', 2048, 2048)
img.colorspace_settings.name = 'Non-Color'
for o in baked:
    t = o.data.materials[0].node_tree
    n = t.nodes.get('ao') or t.nodes.new('ShaderNodeTexImage')
    n.name, n.image = 'ao', img
    t.nodes.active = n
sc.world = sc.world or bpy.data.worlds.new('w')
sc.world.light_settings.distance = 2.5
sc.render.engine = 'CYCLES'
sc.cycles.samples = 64
sc.render.bake.margin = 3
bpy.ops.object.bake(type='AO')
img.filepath_raw, img.file_format = HERE + '/ao.png', 'PNG'
img.save()

# Экспортёр glTF берёт AO из группы с этим именем
grp = bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree')
grp.interface.new_socket('Occlusion', in_out='INPUT', socket_type='NodeSocketFloat')
for m in {o.data.materials[0] for o in baked}:
    t = m.node_tree
    g, uv, sep = t.nodes.new('ShaderNodeGroup'), t.nodes.new('ShaderNodeUVMap'), t.nodes.new('ShaderNodeSeparateColor')
    g.node_tree, uv.uv_map = grp, 'ao'
    t.links.new(uv.outputs[0], t.nodes['ao'].inputs[0])
    t.links.new(t.nodes['ao'].outputs[0], sep.inputs[0])
    t.links.new(sep.outputs[0], g.inputs[0])
    # Bump экспортёр пишет цветной текстурой в normalTexture, это ломает свет
    for l in list(t.nodes['Principled BSDF'].inputs['Normal'].links):
        t.links.remove(l)
for o in baked:
    o.data.uv_layers.active_index = 0
bpy.ops.export_scene.gltf(filepath=HERE + '/yacht.glb', export_image_format='WEBP', export_yup=True, export_cameras=False, export_lights=False)
