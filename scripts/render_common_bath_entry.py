"""Q25+Q26+Q27 review images: common-bath doorway head (57), toilet/
bidet/paper closeup (58), shower+bath door handles (59), bath door
leaf diagonal-open closeup (60) from the web-tour screenshot
positions. Renders only; model not saved."""
import os
import bpy
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
scene = bpy.context.scene
scene.render.resolution_x = 1100
scene.render.resolution_y = 825
scene.render.resolution_percentage = 100
scene.render.engine = 'CYCLES'
scene.cycles.samples = 48
scene.cycles.use_denoising = True
scene.cycles.denoiser = 'OPENIMAGEDENOISE'
scene.cycles.use_adaptive_sampling = True
scene.view_settings.exposure = .15


def shot(location, target, filename, lens):
    data = bpy.data.cameras.new('Q25_ReviewCamera')
    camera = bpy.data.objects.new(data.name, data)
    scene.collection.objects.link(camera)
    camera.location = location
    camera.rotation_euler = (Vector(target) - camera.location).to_track_quat('-Z', 'Y').to_euler()
    data.lens = lens
    scene.camera = camera
    scene.render.filepath = os.path.join(ROOT, 'renders/review', filename)
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(camera, do_unlink=True)
    bpy.data.cameras.remove(data)


shot((13.60, 4.84, 1.55), (13.95, 6.90, 1.85), 'render_57_common_bath_entry.png', 22)
shot((13.89, 6.01, 1.55), (14.55, 6.35, 0.75), 'render_58_common_bath_toilet.png', 24)
shot((13.88, 5.72, 1.55), (13.45, 6.95, 1.20), 'render_59_common_bath_handles.png', 24)
shot((13.92, 5.40, 1.55), (13.55, 6.15, 1.05), 'render_60_common_bath_door.png', 24)
# Q30 master bedroom door handles: bedroom side (south face) and corridor side (north face)
shot((2.20, 4.60, 1.55), (3.60, 5.70, 1.00), 'render_61_master_door_handle_bedroom.png', 24)
shot((4.70, 5.20, 1.55), (3.40, 5.70, 1.00), 'render_62_master_door_handle_corridor.png', 24)
shot((14.00, 5.34, 1.55), (14.54, 5.10, 0.85), 'render_63_dry_vanity_basin_rim.png', 24)
shot((14.15, 6.35, 1.35), (14.68, 5.90, 0.80), 'render_64_common_bath_corner_paper.png', 24)
print('Q25+Q26+Q27+Q30+Q31+Q32 ENTRY RENDERS DONE; model not saved', flush=True)
