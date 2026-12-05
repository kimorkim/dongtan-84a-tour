"""Q30: rebuild the master-bedroom door lever handles properly.

Evidence (measured in the Q29 blend):
- Q12_Master_DoorLeaf (x3.105..4.075, y5.675..5.715, z0.015..2.185)
  stands ~90deg open into the bedroom from the north jamb of the
  east-wall opening. Its only handle, Q12_Master_DoorHandle, is a
  plain chrome box (x3.190..3.300, y5.720..5.750, z0.960..0.990)
  floating 5mm off the leaf's north face with no rose or neck, and
  the south (bedroom) face has no handle at all. From inside the
  bedroom the north handle peeks from behind the leaf edge as a
  stray tick (user report, web tour at x1.02/y4.93).
- VR007_b shows the bedroom door lever as a black lever with a round
  rose, pointing toward the hinge.

Fix: remove the Q12 handle box and build lever assemblies on BOTH
leaf faces at the same station (rose disc flush on each face, neck
out 45mm, lever arm 115mm toward the hinge along the leaf), dark
matte material to match the VR door hardware. Leaf pose, jambs and
header are untouched. Run inside Blender; does not save until the
attachment assertions below pass.
"""
import os
import shutil
import sys

import bmesh
import bpy
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import generate_high_detail_assets as A

backup = os.path.join(ROOT, 'models/backups/apt_84a_photoreal_tour_before_master_door_handle_fix.blend')
if not os.path.exists(backup):
    shutil.copy2(bpy.data.filepath, backup)

for obj in list(bpy.data.objects):
    if obj.name.startswith('Q30_MasterDoorHandle') or obj.name == 'Q12_Master_DoorHandle':
        bpy.data.objects.remove(obj, do_unlink=True)

col = A.get_col('Apt_MasterBalcony')
dark = bpy.data.materials.get('Mat_Q8_Frame') or bpy.data.materials['Mat_DoorFrame_White']


def box(name, x1, x2, y1, y2, z1, z2, mat, bevel=.002):
    obj = A.create_beveled_box(name, (x1+x2)/2, (y1+y2)/2, z1,
                               x2-x1, y2-y1, z2-z1, bevel=bevel, seg=2, mat=mat, col=col)
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(obj.data)
    bm.free()
    for face in obj.data.polygons:
        face.use_smooth = False
    return obj


def cylinder(name, a, b, radius, mat, seg=28):
    direction = Vector(b)-Vector(a)
    obj = A.create_cylinder(name, *a, radius, direction.length, seg=seg, mat=mat, col=col)
    obj.rotation_euler = direction.to_track_quat('Z', 'Y').to_euler()
    return obj


# Leaf faces: south (bedroom side when open) y5.675, north y5.715.
# Rose centre station x3.220 (115mm from free edge x3.105), z0.980.
# Lever arms point east toward the hinge, offset 45mm from each face.
# South (bedroom) assembly:
cylinder('Q30_MasterDoorHandle_RoseS', (3.220, 5.661, 0.980), (3.220, 5.675, 0.980), .026, dark)
box('Q30_MasterDoorHandle_NeckS', 3.208, 3.232, 5.631, 5.675, 0.968, 0.992, dark)
box('Q30_MasterDoorHandle_LeverS', 3.220, 3.335, 5.622, 5.640, 0.968, 0.992, dark)
# North (corridor) assembly, mirrored:
cylinder('Q30_MasterDoorHandle_RoseN', (3.220, 5.715, 0.980), (3.220, 5.729, 0.980), .026, dark)
box('Q30_MasterDoorHandle_NeckN', 3.208, 3.232, 5.715, 5.759, 0.968, 0.992, dark)
box('Q30_MasterDoorHandle_LeverN', 3.220, 3.335, 5.750, 5.768, 0.968, 0.992, dark)

bpy.context.view_layer.update()


def bounds(name):
    obj = bpy.data.objects[name]
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    return (min(p.x for p in pts), max(p.x for p in pts),
            min(p.y for p in pts), max(p.y for p in pts),
            min(p.z for p in pts), max(p.z for p in pts))


leaf = bounds('Q12_Master_DoorLeaf')


def overlaps(a, b):
    return a[0] <= b[1] and b[0] <= a[1] and a[2] <= b[3] and b[2] <= a[3] \
        and a[4] <= b[5] and b[4] <= a[5]


for side in ('S', 'N'):
    rose = bounds(f'Q30_MasterDoorHandle_Rose{side}')
    neck = bounds(f'Q30_MasterDoorHandle_Neck{side}')
    lever = bounds(f'Q30_MasterDoorHandle_Lever{side}')
    # rose flush on the leaf face (within 2mm), neck overlaps rose,
    # lever overlaps neck and extends east toward the hinge.
    face_y = leaf[2] if side == 'S' else leaf[3]
    rose_face = rose[3] if side == 'S' else rose[2]
    assert abs(rose_face - face_y) < .002, (side, 'rose not flush on leaf face', rose_face, face_y)
    assert overlaps(neck, rose), (side, 'neck does not meet rose', neck, rose)
    assert overlaps(lever, neck), (side, 'lever does not meet neck', lever, neck)
    assert lever[1] > 3.30 and abs((rose[0]+rose[1])/2 - 3.220) < .03, (side, lever, rose)
assert bpy.data.objects.get('Q12_Master_DoorHandle') is None

bpy.context.scene['Q30_master_door_handle'] = 1
bpy.context.scene['Q30_master_door_handle_source'] = \
    'Both-face rose+lever assemblies on Q12 master leaf; VR007 black lever reference'
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('Q30 MASTER DOOR HANDLES SAVED', flush=True)
