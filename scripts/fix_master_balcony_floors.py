"""Q28: master balcony/refuge floors — replace checkerboard tile material
with plain physical tiles at the actual room faces.

Evidence (measured in the Q27 blend):
- Q4_Floor_Balcony / Q4_Floor_Refuge use Mat_Tile_Grey, whose diffuse
  photo (floor_tiles_06) is itself a black/white checkerboard marble.
  Both rooms render as a chessboard in Cycles and on the web.
- After the Q12 transform the floor boxes no longer match the rooms:
  refuge floor y0.633..2.003 (north edge pokes through the north wall
  into the bedroom, south edge leaves an 83mm oak strip along the
  refuge window wall), balcony floor y0.665..2.035 (checker strip
  inside the bedroom north of the sliding door, oak gap along the
  balcony window wall). Refuge floor covers likewise poke ~90mm into
  the north wall, and the west skirting stops 79mm short of the
  south wall.
- Q6_UtilityFloor (under the Q21 utility tiles) shares the checker
  material; any exposed strip would show checker, so it is reassigned
  to the grout material.

Fix: physical 300x300 plain tiles (Mat_Q21_UtilityTile on Mat_Q8_Grout
base, same pattern as the Q21 utility room) clipped to the measured
room faces (embed 10mm into walls), refuge covers shifted south clear
of the north wall with plain-tile panels, west skirting extended to
the south wall. If assets/textures_export/q2_landscape_v2.jpg exists
(generated distant-view backdrop), it replaces the flat procedural
landscape image packed in Mat_Q2_Landscape; otherwise the existing
backdrop is kept. Structural walls and all doors/windows untouched.
The flat green landscape band seen through the balcony/refuge
windows is also addressed: improve_quality_v2.landscape_image() now
draws hazy distant apartment blocks and an irregular tree line over
the horizon (Q28 enhancement there), and this script regenerates and
packs that image into Mat_Q2_Landscape.
Run inside Blender on the saved master blend; does not save until
the raycast assertions below pass.
"""
import math
import os
import shutil
import sys

import bmesh
import bpy
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import generate_high_detail_assets as A

backup = os.path.join(ROOT, 'models/backups/apt_84a_photoreal_tour_before_balcony_floor_fix.blend')
if not os.path.exists(backup):
    shutil.copy2(bpy.data.filepath, backup)

REMOVE_PREFIXES = ('Q28_BalconyTile_', 'Q28_RefugeTile_', 'Q4_RefugeFloorCover')
REMOVE_EXACT = {'Q4_Floor_Balcony', 'Q4_Floor_Refuge', 'Q28_BalconyGrout', 'Q28_RefugeGrout',
                'Q4_RefugeSkirting_W'}
for obj in list(bpy.data.objects):
    if obj.name.startswith(REMOVE_PREFIXES) or obj.name in REMOVE_EXACT:
        bpy.data.objects.remove(obj, do_unlink=True)

col = A.get_col('Apt_MasterBalcony')
tile_mat = bpy.data.materials['Mat_Q21_UtilityTile']
grout_mat = bpy.data.materials['Mat_Q8_Grout']
chrome = bpy.data.materials['Mat_Chrome_Metal']
frame = bpy.data.materials['Mat_WindowFrame_White']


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


def tile_floor(tag, rect):
    x1, x2, y1, y2 = rect
    box(f'Q28_{tag}Grout', x1, x2, y1, y2, 0.0, 0.010, grout_mat, bevel=0)
    nx = math.ceil((x2-x1)/.300)
    ny = math.ceil((y2-y1)/.300)
    for i in range(nx):
        for j in range(ny):
            tx1 = x1+i*.300+.001
            tx2 = min(x1+(i+1)*.300, x2)-.001
            ty1 = y1+j*.300+.001
            ty2 = min(y1+(j+1)*.300, y2)-.001
            if tx2-tx1 > .01 and ty2-ty1 > .01:
                box(f'Q28_{tag}Tile_{i}_{j}', tx1, tx2, ty1, ty2, 0.010, 0.014, tile_mat, bevel=.0005)


# Measured inner faces (embed ~10mm into walls):
# refuge: west wall inner x0.424 (skirting west face), partition west
# face x2.110, south sill wall north face y0.550, north wall south
# face y1.908. balcony: partition east face x2.266, east wall inner
# face x4.085, south sill wall north face y0.550, sliding-door wall
# south face y1.920.
tile_floor('Refuge', (0.424, 2.130, 0.540, 1.918))
tile_floor('Balcony', (2.256, 4.095, 0.540, 1.930))

# Refuge floor covers: same size as Q4, shifted 100mm south clear of
# the north wall, plain-tile panels instead of checker material.
for i, (cx1, cx2) in enumerate(((0.565, 1.200), (1.269, 1.887)), 1):
    box(f'Q4_RefugeFloorCover{i}_Frame', cx1, cx2, 1.117, 1.899, 0.014, 0.025, chrome)
    box(f'Q4_RefugeFloorCover{i}_Panel', cx1+.019, cx2-.019, 1.136, 1.880, 0.025, 0.028, tile_mat)

# West skirting extended south to the south wall face.
box('Q4_RefugeSkirting_W', 0.424, 0.444, 0.550, 1.908, 0.014, 0.075, frame)

# Utility-room underfloor (hidden under Q21 tiles): grout material so
# any exposed strip reads as grout, not checkerboard.
q6_floor = bpy.data.objects.get('Q6_UtilityFloor')
if q6_floor and q6_floor.data and q6_floor.data.materials:
    q6_floor.data.materials[0] = grout_mat

# Landscape backdrop: regenerate with the enhanced procedural image
# (distant blocks + irregular tree line) and reassign packed image,
# following detail_living_finish.py's Q15 pattern.
import improve_quality_v2 as _Q

_stale = bpy.data.images.get('Q28_OldLandscape')
if _stale:
    bpy.data.images.remove(_stale)
_old_land = bpy.data.images.get('Q2_Landscape')
if _old_land:
    _old_land.name = 'Q28_OldLandscape'
_land_img = _Q.landscape_image()
for _m in bpy.data.materials:
    if _m.use_nodes:
        for _node in _m.node_tree.nodes:
            if _node.type == 'TEX_IMAGE' and _node.image == _old_land:
                _node.image = _land_img
_land_img.filepath_raw = os.path.join(ROOT, 'assets/textures_export/q2_landscape.jpg')
_land_img.file_format = 'JPEG'
_land_img.save()
_land_img.pack()
if _old_land:
    bpy.data.images.remove(_old_land)
print('Q28 landscape backdrop regenerated', flush=True)

bpy.context.view_layer.update()

# --- Assertions: plain tiles at room faces, no checker material left
# on balcony/refuge floors, no tile strip inside the bedroom.
scene = bpy.context.scene
deps = bpy.context.evaluated_depsgraph_get()


def ray_down(x, y):
    hit, loc, _, _, obj, _ = scene.ray_cast(deps, Vector((x, y, 0.50)), Vector((0, 0, -1)))
    return (obj.name if hit else None), loc


name, loc = ray_down(0.80, 0.90)
assert name.startswith('Q28_RefugeTile') and abs(loc.z-0.014) < .002, \
    ('Refuge floor not plain tile', name, tuple(loc))
name, loc = ray_down(3.20, 1.20)
assert name.startswith('Q28_BalconyTile') and abs(loc.z-0.014) < .002, \
    ('Balcony floor not plain tile', name, tuple(loc))
name, loc = ray_down(3.20, 0.58)
assert name.startswith('Q28_BalconyTile'), \
    ('Balcony window-wall strip not tiled', name, tuple(loc))
for _prefix, _ymax in (('Q28_BalconyTile_', 1.931), ('Q28_RefugeTile_', 1.919)):
    _objs = [o for o in bpy.data.objects if o.name.startswith(_prefix)]
    assert _objs, f'no {_prefix} tiles created'
    _maxy = max((o.matrix_world @ Vector(c)).y for o in _objs for c in o.bound_box)
    assert _maxy <= _ymax, (f'{_prefix} tiles poke into bedroom wall', _maxy)

for obj in bpy.data.objects:
    if obj.type == 'MESH' and obj.data and any(s and s.name == 'Mat_Tile_Grey' for s in obj.data.materials):
        raise AssertionError(f'Mat_Tile_Grey still in use: {obj.name}')

scene = bpy.context.scene
scene['Q28_master_balcony_floor'] = 1
scene['Q28_master_balcony_floor_source'] = \
    'Plain 300mm physical tiles to measured room faces; checker Mat_Tile_Grey removed from balcony/refuge'
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('Q28 BALCONY/REFUGE FLOORS SAVED', flush=True)
