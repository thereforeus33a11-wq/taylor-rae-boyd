"""Pod B first proxy render: import the open base mesh, orthographic front camera, render silhouette + depth with
Cycles on the GPU. Writes /root/art/smoke/first_proxy.png (and _depth.exr). Plain grey mesh, no texture."""
import time, bpy
t0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
try:
    bpy.ops.wm.obj_import(filepath='/root/art/proxy/base.obj')
except AttributeError:
    bpy.ops.import_scene.obj(filepath='/root/art/proxy/base.obj')
obj = [o for o in bpy.context.scene.objects if o.type == 'MESH'][0]
bpy.context.view_layer.update()
xs = [obj.matrix_world @ v.co for v in obj.data.vertices]
zmin = min(v.z for v in xs); zmax = max(v.z for v in xs); ymin = min(v.y for v in xs); ymax = max(v.y for v in xs)
up_is_y = (ymax - ymin) > (zmax - zmin)
h = (ymax - ymin) if up_is_y else (zmax - zmin)
cam_data = bpy.data.cameras.new('cam'); cam_data.type = 'ORTHO'; cam_data.ortho_scale = h * 1.1
cam = bpy.data.objects.new('cam', cam_data); bpy.context.scene.collection.objects.link(cam)
mid = (ymin + ymax) / 2 if up_is_y else (zmin + zmax) / 2
if up_is_y:   # MakeHuman OBJ is Y-up: look along -Z
    cam.location = (0, mid, 50); cam.rotation_euler = (0, 0, 0)
else:
    cam.location = (0, -50, mid); cam.rotation_euler = (1.5708, 0, 0)
sc = bpy.context.scene; sc.camera = cam
sc.render.engine = 'CYCLES'; sc.cycles.samples = 16
try:
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'CUDA'; prefs.get_devices()
    for d in prefs.devices: d.use = True
    sc.cycles.device = 'GPU'
except Exception as e:
    print('GPU setup failed, CPU render:', e)
world = bpy.data.worlds.new('w'); sc.world = world; world.color = (0.05, 0.05, 0.05)
light = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(light)
light.rotation_euler = (0.6, 0.2, 0.3)
sc.render.resolution_x = 768; sc.render.resolution_y = 1536
sc.view_layers[0].use_pass_z = True
sc.render.filepath = '/root/art/smoke/first_proxy.png'
bpy.ops.render.render(write_still=True)
print(f'FIRST_BLENDER verts {len(xs)} height {h:.2f} up {"Y" if up_is_y else "Z"} seconds {time.time() - t0:.1f} device {sc.cycles.device}')
