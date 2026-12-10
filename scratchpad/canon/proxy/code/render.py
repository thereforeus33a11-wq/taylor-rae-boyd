"""W2 part 2, step 3 (headless Blender 4.5 on Pod B): orthographic renders of the fitted proxy at the front's rows.

  blender -b --factory-startup -noaudio --python render.py -- <pose>   (pose = front | hiphand)
For each view: normal (camera space, RGB = 0.5 + 0.5 n, OpenGL axes: x right, y up, z toward the camera; alpha =
coverage) and depth (16-bit, near = bright: v = (D_FAR - d) / (D_FAR - D_NEAR), d = view distance in metres).
Frame 1936x2903, 1 px = 1 px of the front (1448.1 px per metre), same camera height for every view, so every view
sits on the front's rows. Views turn the body about the vertical axis through the centre line (x 950.5) at the
pelvis joint's depth: front 0, side_r +90 (his right toward the viewer, facing image-right), side_l -90, back 180
(his right on image-right), tq_l -37 (his left toward the viewer), tq_r +37.
"""
import bpy, sys, json, math, time
t0 = time.time()
pose = sys.argv[sys.argv.index('--') + 1]
R = '/root/art/proxy'
OUT = f'{R}/renders/{pose}'
import os
os.makedirs(OUT, exist_ok=True)
W, H, P_M, CX = 1936, 2903, 1448.1, 950.5
rep = json.load(open(f'{R}/fit/fit_report.json'))
AXZ = rep['axis_z_px']
CAM_D = 20.0
D_NEAR, D_FAR = CAM_D - 0.7, CAM_D + 0.7
VIEWS = {'front': 0, 'side_r': 90, 'side_l': -90, 'back': 180, 'tq_l': -37, 'tq_r': 37}

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.wm.ply_import(filepath=f'{R}/fit/proxy_{pose}.ply')
ob = [o for o in sc.objects if o.type == 'MESH'][0]
me = ob.data
me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
me.update()
piv = bpy.data.objects.new('pivot', None); sc.collection.objects.link(piv)
px = (CX + 0.5 - W / 2) / P_M; py = -AXZ / P_M
piv.location = (px, py, 0.0)
ob.parent = piv
import mathutils
ob.matrix_parent_inverse = mathutils.Matrix.Translation((-px, -py, 0.0))   # mesh stays where the fit put it

cam_d = bpy.data.cameras.new('cam'); cam_d.type = 'ORTHO'; cam_d.sensor_fit = 'VERTICAL'
cam_d.ortho_scale = H / P_M; cam_d.clip_start = 1.0; cam_d.clip_end = 100.0
cam = bpy.data.objects.new('cam', cam_d); sc.collection.objects.link(cam)
cam.location = (0.0, -CAM_D, 0.0); cam.rotation_euler = (math.pi / 2, 0.0, 0.0)
sc.camera = cam
sc.render.resolution_x = W; sc.render.resolution_y = H; sc.render.resolution_percentage = 100
sc.render.engine = 'CYCLES'
try:
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'CUDA'; prefs.get_devices()
    for d in prefs.devices:
        d.use = True
    sc.cycles.device = 'GPU'
except Exception as e:
    print('GPU setup failed, CPU render:', e)
sc.cycles.samples = 16; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0
sc.cycles.filter_width = 1.0
sc.render.film_transparent = True
sc.view_settings.view_transform = 'Raw'; sc.view_settings.look = 'None'
sc.display_settings.display_device = 'sRGB'
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
sc.render.image_settings.color_depth = '16'
sc.world = bpy.data.worlds.new('w'); sc.world.color = (0, 0, 0)


def material(kind):
    m = bpy.data.materials.new(kind); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.0
    nt.links.new(em.outputs['Emission'], out.inputs['Surface'])
    if kind == 'normal':
        geo = nt.nodes.new('ShaderNodeNewGeometry')
        vt = nt.nodes.new('ShaderNodeVectorTransform'); vt.vector_type = 'NORMAL'
        vt.convert_from = 'WORLD'; vt.convert_to = 'CAMERA'
        nt.links.new(geo.outputs['Normal'], vt.inputs['Vector'])
        # Blender camera space: x right, y up, z toward the viewer? (camera looks down -z) -> a normal facing the
        # camera has +z; encode 0.5 + 0.5 n
        mul = nt.nodes.new('ShaderNodeVectorMath'); mul.operation = 'MULTIPLY_ADD'
        mul.inputs[1].default_value = (0.5, 0.5, 0.5); mul.inputs[2].default_value = (0.5, 0.5, 0.5)
        nt.links.new(vt.outputs['Vector'], mul.inputs[0])
        nt.links.new(mul.outputs['Vector'], em.inputs['Color'])
    else:
        cd = nt.nodes.new('ShaderNodeCameraData')
        mr = nt.nodes.new('ShaderNodeMapRange'); mr.clamp = True
        mr.inputs['From Min'].default_value = D_FAR; mr.inputs['From Max'].default_value = D_NEAR
        mr.inputs['To Min'].default_value = 0.0; mr.inputs['To Max'].default_value = 1.0
        nt.links.new(cd.outputs['View Z Depth'], mr.inputs['Value'])
        comb = nt.nodes.new('ShaderNodeCombineColor')
        for k in ('Red', 'Green', 'Blue'):
            nt.links.new(mr.outputs['Result'], comb.inputs[k])
        nt.links.new(comb.outputs['Color'], em.inputs['Color'])
    return m


mats = {k: material(k) for k in ('normal', 'depth')}
me.materials.clear(); me.materials.append(mats['normal'])
times = {}
for view, deg in VIEWS.items():
    piv.rotation_euler = (0.0, 0.0, math.radians(deg))
    bpy.context.view_layer.update()
    for kind in ('normal', 'depth'):
        me.materials[0] = mats[kind]
        sc.render.filepath = f'{OUT}/{view}_{kind}.png'
        ts = time.time()
        bpy.ops.render.render(write_still=True)
        times[f'{view}_{kind}'] = round(time.time() - ts, 2)
json.dump(dict(pose=pose, views=VIEWS, cam_distance_m=CAM_D, depth_near_m=D_NEAR, depth_far_m=D_FAR,
               depth_encoding='v16/65535 = (D_FAR - d) / (D_FAR - D_NEAR); d = view-axis distance in metres; '
                              'straight alpha (edge pixels hold the surface value)',
               normal_encoding='RGB16/65535 = 0.5 + 0.5 n, camera space: x right, y up, z toward the camera; straight alpha',
               px_per_m=P_M, pivot_px=[CX, AXZ], device=sc.cycles.device, samples=sc.cycles.samples, seconds=times,
               total_s=round(time.time() - t0, 1)), open(f'{OUT}/render_info.json', 'w'), indent=1)
print('RENDER_DONE', pose, round(time.time() - t0, 1), sc.cycles.device)
