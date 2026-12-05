"""Q32: close the wet-bath SE corner slot and rebuild the toilet-roll
holder in the master-bath (Q24) style.

Evidence (measured in the Q31 blend + user web screenshots):
- WetTile_S eastmost edge stops at x14.846 while WetTile_E front
  face is x14.873, and WetTile_E south edge is y5.861 while the
  south tile front face is y5.829: a 27x32mm open slot at the
  toilet-nook SE corner, showing the grey bath-tile wall material
  behind. Other tile corners (NW/NE) overlap and are closed.
- The common-bath paper holder (Q26 rebuild) is a 260x250mm vertical
  chrome plate standing 19mm proud of the south tile face with a
  shelf and a roll centred 49mm off the wall. The master-bath holder
  (Q24_PaperCover/Roll) is instead a horizontal cover plate at roll
  top height with the roll tucked under it against the wall.

Fix: corner filler tiles Q32_CornerTileS/E/C (Mat_Q8_WallTile with
the Q8 TilePhotoUV mapping) closing the slot at the exact corner
planes.
Q33 (user report: holder still looks different from the master
bath's): the Q32 cover-only holder omitted the master's vertical
back plate and left a stray Q8_Toilet_PaperFlap plate floating above
the cover. The holder is rebuilt identical to Q24_PaperBack/Cover/
Roll relative geometry: flush vertical back plate (180x250x12mm),
horizontal cover plate (69mm deep) at roll-top height, roll
(r36mm) tucked under the cover 8mm off the back plate. The flap
object is removed. Run inside Blender; does not save until
assertions pass.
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

backup = os.path.join(ROOT, 'models/backups/apt_84a_photoreal_tour_before_common_bath_corner_paper_fix.blend')
if not os.path.exists(backup):
    shutil.copy2(bpy.data.filepath, backup)

for obj in list(bpy.data.objects):
    if obj.name.startswith('Q32_') or obj.name in (
            'Q8_Toilet_PaperPlate', 'Q26_PaperShelf', 'Q8_Toilet_PaperRoll',
            'Q8_Toilet_PaperFlap'):
        bpy.data.objects.remove(obj, do_unlink=True)

col = A.get_col('Apt_CommonBathDetail')
wall_tile = bpy.data.materials['Mat_Q8_WallTile']
chrome = bpy.data.materials.get('Mat_Q8_Chrome') or bpy.data.materials['Mat_Chrome_Metal']
ceramic = bpy.data.materials.get('Mat_Q8_Ceramic') or bpy.data.materials['Mat_DoorFrame_White']


def box(name, x1, x2, y1, y2, z1, z2, mat, bevel=.001):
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


def photo_uv(obj):
    # Same TilePhotoUV sub-rect mapping as detail_common_bath.py.
    mesh = obj.data
    layer = mesh.uv_layers.new(name='TilePhotoUV')
    for face in mesh.polygons:
        axes = [i for i in range(3) if i != max(range(3), key=lambda i: abs(face.normal[i]))]
        coords = [mesh.vertices[mesh.loops[i].vertex_index].co for i in face.loop_indices]
        lo = [min(p[a] for p in coords) for a in axes]
        hi = [max(p[a] for p in coords) for a in axes]
        for loop, p in zip(face.loop_indices, coords):
            u, v = [(p[a]-low)/max(high-low, 1e-8) for a, low, high in zip(axes, lo, hi)]
            layer.data[loop].uv = (.30625+u*.271875, .41875+v*.55625)


def cylinder(name, a, b, radius, mat, seg=32):
    direction = Vector(b)-Vector(a)
    obj = A.create_cylinder(name, *a, radius, direction.length, seg=seg, mat=mat, col=col)
    obj.rotation_euler = direction.to_track_quat('Z', 'Y').to_euler()
    return obj


# --- Corner fillers closing the 27x32mm SE slot at exact planes:
# S filler east edge at E-tile front plane x14.873, front face y5.829;
# E filler south edge at S front plane y5.829, front face x14.873.
filler_s = box('Q32_CornerTileS', 14.846, 14.873, 5.821, 5.829, 0.015, 2.289, wall_tile)
photo_uv(filler_s)
filler_e = box('Q32_CornerTileE', 14.873, 14.881, 5.829, 5.861, 0.015, 2.289, wall_tile)
photo_uv(filler_e)
# Corner post covering the wall's own 45deg chamfer face at the
# corner (ExactWall_5 face through ~(14.862,5.829)-(14.873,5.844),
# Mat_BathTile_Wall): a tile-clad right-angle post whose west face
# (x14.862) and north face (y5.844) sit just proud of the chamfer
# ends, restoring a sharp 90deg tile corner.
filler_c = box('Q32_CornerTileC', 14.862, 14.881, 5.821, 5.844, 0.015, 2.289, wall_tile)
photo_uv(filler_c)

# --- Paper holder identical to master bath (Q24_PaperBack/Cover/Roll
# relative geometry): flush vertical back plate on the tile face,
# horizontal cover plate 69mm deep at roll-top height, roll r36mm
# tucked under the cover 8mm off the back plate front face.
box('Q32_PaperBack', 14.540, 14.720, 5.829, 5.841, 0.690, 0.940, chrome)
box('Q32_PaperCover', 14.540, 14.720, 5.841, 5.910, 0.770, 0.805, chrome)
cylinder('Q8_Toilet_PaperRoll', (14.560, 5.885, 0.744), (14.700, 5.885, 0.744), .036, ceramic)

bpy.context.view_layer.update()

# --- Assertions: corner ray hits filler (not wall/grout), roll back
# tangent to tile face (y5.829) and top touching cover underside.
scene = bpy.context.scene
deps = bpy.context.evaluated_depsgraph_get()


def ray(origin, direction):
    hit, loc, _, _, obj, _ = scene.ray_cast(deps, Vector(origin), Vector(direction).normalized())
    return (obj.name if hit else None), loc


name, loc = ray((14.45, 6.30, 1.00), (Vector((14.860, 5.829, 1.00))-Vector((14.45, 6.30, 1.00))))
assert name == 'Q32_CornerTileS', ('SE corner S filler not hit', name, tuple(loc))
name, loc = ray((14.45, 6.30, 1.00), (Vector((14.873, 5.855, 1.00))-Vector((14.45, 6.30, 1.00))))
assert name == 'Q32_CornerTileE', ('SE corner E filler not hit', name, tuple(loc))
name, loc = ray((14.45, 6.30, 1.00), (Vector((14.877, 5.825, 1.00))-Vector((14.45, 6.30, 1.00))))
assert name == 'Q32_CornerTileC', ('SE corner cube still open', name, tuple(loc))


def bounds(name):
    obj = bpy.data.objects[name]
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    return (min(p.x for p in pts), max(p.x for p in pts),
            min(p.y for p in pts), max(p.y for p in pts),
            min(p.z for p in pts), max(p.z for p in pts))


roll = bounds('Q8_Toilet_PaperRoll')
cover = bounds('Q32_PaperCover')
back = bounds('Q32_PaperBack')
# Master-holder relative geometry: back plate flush on tile face,
# roll back 8mm off the back plate front, roll top tucked 10mm into
# the cover plate underside, cover depth 69mm from the plate front.
assert abs(back[2]-5.829) < .004, ('Back plate not flush on tile face', back)
assert abs((roll[2]-back[3])-0.008) < .004, ('Roll not tucked 8mm off back plate', roll, back)
assert cover[4] < roll[5] < cover[5], ('Roll top not tucked under cover', roll, cover)
assert abs((cover[3]-back[3])-0.069) < .004, ('Cover depth differs from master holder', cover, back)
assert bpy.data.objects.get('Q8_Toilet_PaperPlate') is None
assert bpy.data.objects.get('Q26_PaperShelf') is None
assert bpy.data.objects.get('Q8_Toilet_PaperFlap') is None

bpy.context.scene['Q32_common_bath_corner_paper'] = 1
bpy.context.scene['Q32_common_bath_corner_paper_source'] = \
    'SE corner filler tiles closing 27x32mm slot; paper holder rebuilt master-bath style (cover+roll under)'
bpy.context.scene['Q33_common_bath_paper_holder'] = 1
bpy.context.scene['Q33_common_bath_paper_holder_source'] = \
    'Paper holder identical relative geometry to Q24 master holder (back plate + cover + tucked roll); stray flap removed'
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('Q32 CORNER+PAPER HOLDER SAVED', flush=True)
