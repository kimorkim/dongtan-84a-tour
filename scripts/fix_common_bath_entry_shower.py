"""Q25+Q26+Q27: common-bath doorway head/trim/door leaf, shower/bath
door handles, bidet sprayer, paper holder and other Q12-detached
fixtures.

Q27 (bath entrance door itself): the leaf was parked flat against the
west wall tiles (even embedded ~11mm into them, x13.368..13.403 vs tile
front x13.405), so in the tour it read as part of the wall and its
lever looked like a handle sticking out of the wall. The plan crop
(blueprint_bath1_detail) draws the leaf open inward diagonally from
the west jamb. The leaf is therefore rebuilt in its parked box and
rotated -20deg around its hinge corner (13.368, 5.840) (i.e. 70deg
open from closed; the crop measures roughly 10-20deg off the west
wall given its non-square pixel scale, and 20deg also clears the
west-face handle from the tiles), with lever handles rebuilt on both
faces in the parked frame and rotated with the leaf, plus hinge
barrels on the hinge axis.

Q25 evidence/causes (measured in the saved Q24 blend):
- ExactWall_5 opening at the common-bath door (x~13.425..14.225) is cut to
  the ceiling: no wall faces exist there above z1.95, and the ProDoorHeaders
  filler from hang_doors.py is gone. A ray north at (13.83, z2.20) passes
  through the opening to the far tile. The old baked ProDoorTrim_CommonBath
  (y5.612..5.806, top z2.175) therefore floats as a dropped band with an
  open slot above it and a dark exposed end at its east top corner.
- Wall faces at this segment: south y5.648 (east segment), north tile
  face y5.829 (wall face ~y5.82). The old trim is 194mm deep and shifted
  west, so its south casing stands ~36mm proud of the wall and its north
  casing is buried behind the tile face.
- Shower door leaf itself stays parked against the west wall inside the
  shower (user decision; drawing/VR swing not adopted). Its handle
  Q8_Shower_DoorHandle, however, floats 75mm east of the glass face
  (handle westmost x13.490 vs leaf east face x13.415; bar centreline
  ~115mm off the glass) after the Q12 coordinate calibration moved the
  leaf and handle by different amounts. Originally the standoffs met
  the glass and the bar stood ~45mm off it.

Q26 evidence/causes (web-tour screenshots + measured gaps in Q25 blend):
- The actual tunnel reveals are not at the manual-spec edges (13.425/
  14.225) used in Q25: tunnel east wall is ExactWall_5 at x14.135
  (Mat_Wall_Interior plaster, exposed full height because the Q25 jamb
  liner sits at x14.225), and the west pier east face is at x13.385 with
  Mat_BathTile_Wall (grey floor-tile texture) exposed south of the
  south wall and above the parked bath-door leaf. From inside the bath
  these read as stacked marble/checker strips at the doorway.
- Q8_BathDoor_Handle floats 62mm east of the parked bath-door leaf
  east face (x13.403) after the same Q12 per-object transform.
- Toilet bidet sprayer: hose top endpoint is ~90mm from the spray grip,
  there is no wall holder, and the hose is a single vertical run at the
  east wall. VR016_b shows the sprayer in a holder on the north (shaft)
  wall west of the tank, hose looping down in a U and back up.
- Paper holder: plate floats 22mm north of the south tile face
  (y5.851..5.870 vs face y5.829) and the roll intersects the plate /
  floats off the wall after Q12 shifted plate and roll differently.
- Same-pattern detachments: dry towel floats 33mm north of its bar
  (bar standoffs float 20mm off the south wall face), shower handset
  hose top endpoint is ~90mm east of the handset grip bottom, and the
  shower shelf rails are rotated (bar across the shelf middle instead
  of a guard rail at its west front edge).

Fix (structural ExactWall_5/6 untouched; run inside Blender):
- Q25_BathDoor_Header fills the opening head in the wall plane
  (z2.10..2.30), following the Q5 alpha-entry header pattern.
- ProDoorTrim_CommonBath is rebuilt Q5-style: west corner post
  (x13.360..13.425, y5.400..5.835, full height) covering the pier east
  face, east jamb liner extended west to the actual reveal face
  (x14.135..14.270), head liner through the wall thickness ~15mm proud
  of each face, ends embedded in adjoining wall segments. Jambs stop
  at the head underside (z2.07) instead of overlapping the head box:
  overlapping coplanar south faces rendered as black tabs at both top
  corners in the screenshot-angle Cycles probe (hiding either box
  removed them; an extra south light did not).
- Q8_Shower_DoorHandle rebuilt with standoffs embedded in the leaf
  east face (x13.405) and the bar 40mm off the glass, same span/height.
  Q8_BathDoor_Handle rebuilt the same way against the bath-door leaf.
- Bidet sprayer rebuilt per VR016_b: chrome holder plate+arm on the
  shaft (north) wall tile face, grip+nozzle in the holder, hose from
  the grip bottom looping down and back up into the holder plate.
- Paper holder rebuilt flush on the south tile face: vertical plate,
  shelf under the roll, roll resting on the shelf against the plate.
- Dry towel/bar, shower handset hose endpoint and shelf guard rails
  rebuilt attached as described above.
Does not save until the raycast/bounds assertions in this script and
verify_common_bath.py pass. Do not rerun older Q8/Q12 generators on
top of this state; this script is idempotent and reproduces the
final entry/fixtures state from the saved master blend.
"""
import math
import os
import runpy
import shutil
import sys

import bmesh
import bpy
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import generate_high_detail_assets as A

backup = os.path.join(ROOT, 'models/backups/apt_84a_photoreal_tour_before_common_bath_entry_handle_fix.blend')
if not os.path.exists(backup):
    shutil.copy2(bpy.data.filepath, backup)

REMOVE_EXACT = {
    'ProDoorLeaf_CommonBath',
    'Q8_Shower_DoorHandle', 'Q8_BathDoor_Handle',
    'Q8_Toilet_BidetHose', 'Q8_Toilet_BidetSpray',
    'Q8_Toilet_PaperPlate', 'Q8_Toilet_PaperRoll',
    'Q8_Dry_Towel', 'Q8_Dry_TowelBar', 'Q8_Shower_Hose',
    'Q8_Shower_ShelfRail0', 'Q8_Shower_ShelfRail1',
}
for obj in list(bpy.data.objects):
    if obj.name.startswith(('Q25_BathDoor', 'Q26_', 'ProDoorTrim_CommonBath')) or obj.name in REMOVE_EXACT:
        bpy.data.objects.remove(obj, do_unlink=True)

col = A.get_col('Apt_CommonBathDetail')
wall_mat = bpy.data.materials['Mat_Wall_Interior']
frame = bpy.data.materials['Mat_DoorFrame_White']
dark = bpy.data.materials.get('Mat_Q8_Frame') or bpy.data.materials['Mat_DoorFrame_White']
chrome = bpy.data.materials.get('Mat_Q8_Chrome') or bpy.data.materials['Mat_Chrome_Metal']
ceramic = bpy.data.materials.get('Mat_Q8_Ceramic')
towel_mat = bpy.data.materials.get('Mat_Q8_Towel') or ceramic


def box(name, x1, x2, y1, y2, z1, z2, mat, bevel=.002):
    obj = A.create_beveled_box(name, (x1+x2)/2, (y1+y2)/2, z1,
                               x2-x1, y2-y1, z2-z1, bevel=bevel, seg=3, mat=mat, col=col)
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(obj.data)
    bm.free()
    for face in obj.data.polygons:
        face.use_smooth = False
    return obj


def tube(name, points, radius, mat):
    curve = bpy.data.curves.new(name, 'CURVE')
    curve.dimensions = '3D'
    curve.resolution_u = 12
    curve.bevel_depth = radius
    curve.bevel_resolution = 3
    spline = curve.splines.new('BEZIER')
    spline.bezier_points.add(len(points)-1)
    for point, co in zip(spline.bezier_points, points):
        point.co = co
        point.handle_left_type = point.handle_right_type = 'AUTO'
    obj = bpy.data.objects.new(name, curve)
    col.objects.link(obj)
    curve.materials.append(mat)
    return obj


def cylinder(name, a, b, radius, mat, seg=32):
    direction = Vector(b)-Vector(a)
    obj = A.create_cylinder(name, *a, radius, direction.length, seg=seg, mat=mat, col=col)
    obj.rotation_euler = direction.to_track_quat('Z', 'Y').to_euler()
    return obj


# --- Doorway head: filler in the wall plane (south face y5.648, north y5.820).
# Ends embed into the west pier/post and the east wall segment.
box('Q25_BathDoor_Header', 13.360, 14.290, 5.648, 5.820, 2.100, 2.300, wall_mat, bevel=0)

# --- Trim rebuilt Q5-style against the ACTUAL reveal faces:
# west corner post covers pier east face (x13.385) and tunnel west wall;
# east jamb liner west face sits on the reveal face (x14.135);
# head liner through the wall thickness, ~15mm proud of each face.
box('ProDoorTrim_CommonBath_W', 13.360, 13.425, 5.400, 5.835, 0.0, 2.300, frame)
box('ProDoorTrim_CommonBath_E', 14.130, 14.270, 5.635, 5.835, 0.0, 2.070, frame)
box('ProDoorTrim_CommonBath_Head', 13.360, 14.270, 5.635, 5.835, 2.070, 2.130, frame)

# --- Shower-door handle: reattach to the parked leaf east face (x13.415).
# Standoff ends embed at x13.405; bar stands 40mm off the glass face.
tube('Q8_Shower_DoorHandle',
     [(13.405, 7.030, 1.020), (13.455, 7.030, 1.020),
      (13.455, 7.250, 1.020), (13.405, 7.250, 1.020)], .009, dark)

# --- Bath entrance door leaf: rebuild parked, then rotate -20deg around
# its hinge corner (13.368, 5.840) so it stands diagonally open inward
# like the plan crop, clear of the west wall tiles. Both lever handles
# are built in the parked frame and rotated with the leaf: inside
# (east face, standoff end embedded at x13.395) and corridor (west
# face, standoff end embedded at x13.376), lever bars along -Y toward
# the hinge. Hinge barrels sit on the hinge axis itself.
cabinet = bpy.data.materials.get('Mat_Q8_Cabinet') or frame
leaf = box('ProDoorLeaf_CommonBath', 13.368, 13.403, 5.840, 6.642, 0.020, 2.080, cabinet)
HINGE = Vector((13.368, 5.840))
DOOR_ANG = math.radians(20.0)


def door_rot(pt):
    rel = Vector(pt) - Vector((HINGE.x, HINGE.y, 0.0))
    ca, sa = math.cos(DOOR_ANG), math.sin(DOOR_ANG)
    return (HINGE.x + rel.x*ca + rel.y*sa,
            HINGE.y - rel.x*sa + rel.y*ca,
            pt[2])


bpy.context.view_layer.update()
inv_mw = leaf.matrix_world.inverted()
for v in leaf.data.vertices:
    w = leaf.matrix_world @ v.co
    r = door_rot((w.x, w.y, w.z))
    v.co = inv_mw @ Vector(r)
bm = bmesh.new()
bm.from_mesh(leaf.data)
bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
bm.to_mesh(leaf.data)
bm.free()
for face in leaf.data.polygons:
    face.use_smooth = False

tube('Q8_BathDoor_Handle',
     [door_rot(p) for p in [(13.395, 6.480, 1.000), (13.445, 6.480, 1.000),
                            (13.445, 6.390, 1.000)]], .009, chrome)
tube('Q26_BathDoor_HandleOut',
     [door_rot(p) for p in [(13.376, 6.480, 1.000), (13.326, 6.480, 1.000),
                            (13.326, 6.390, 1.000)]], .009, chrome)
for i, z in enumerate((0.250, 1.650)):
    cylinder(f'Q26_BathDoor_Hinge{i}', (HINGE.x, HINGE.y, z), (HINGE.x, HINGE.y, z+.100), .008, dark)

# --- Bidet sprayer per VR016_b: holder on the shaft (north) wall tile
# face (south face y~6.757 at x14.62), grip in holder, hose U-loop.
box('Q26_BidetHolderPlate', 14.560, 14.680, 6.740, 6.762, 0.560, 0.800, chrome)
box('Q26_BidetHolderArm', 14.605, 14.635, 6.690, 6.745, 0.600, 0.660, chrome)
cylinder('Q8_Toilet_BidetSpray', (14.620, 6.695, 0.580), (14.620, 6.695, 0.790), .014, chrome)
box('Q26_BidetNozzle', 14.600, 14.640, 6.675, 6.715, 0.790, 0.830, chrome)
tube('Q8_Toilet_BidetHose',
     [(14.620, 6.695, 0.585), (14.590, 6.685, 0.340), (14.620, 6.685, 0.250),
      (14.650, 6.685, 0.340), (14.660, 6.715, 0.500), (14.660, 6.740, 0.580)], .008, chrome)

# --- Paper holder flush on the south tile face (y5.829 facing north).
box('Q8_Toilet_PaperPlate', 14.500, 14.760, 5.829, 5.848, 0.740, 0.990, chrome)
box('Q26_PaperShelf', 14.500, 14.760, 5.829, 5.888, 0.748, 0.768, chrome)
cylinder('Q8_Toilet_PaperRoll', (14.570, 5.878, 0.815), (14.690, 5.878, 0.815), .047, ceramic)

# --- Dry vanity towel bar (standoffs embedded in south wall face y4.550)
# and towel hanging on the bar (centred on bar centreline y4.600/z1.370).
tube('Q8_Dry_TowelBar',
     [(14.520, 4.545, 1.370), (14.520, 4.600, 1.370),
      (14.840, 4.600, 1.370), (14.840, 4.545, 1.370)], .009, chrome)
box('Q8_Dry_Towel', 14.520, 14.740, 4.591, 4.609, 0.950, 1.385, towel_mat)

# --- Shower handset hose: top endpoint lands on the handset grip bottom
# centre (grip bounds x14.231..14.278, y7.248..7.276, bottom z1.509).
tube('Q8_Shower_Hose',
     [(14.320, 7.270, 0.960), (14.230, 7.280, 0.560),
      (14.170, 7.280, 0.710), (14.255, 7.262, 1.505)], .007, chrome)
box('Q26_HandsetClip', 14.270, 14.305, 7.245, 7.275, 1.590, 1.630, dark)

# --- Shower shelf guard rails at the west front edge of each shelf,
# standoff ends embedded in the shaft wall tile face (x14.361).
for i, top in enumerate((0.848, 1.318)):
    z = top + .060
    tube(f'Q8_Shower_ShelfRail{i}',
         [(14.375, 7.580, z), (14.160, 7.580, z),
          (14.160, 7.380, z), (14.375, 7.380, z)], .006, chrome)

bpy.context.view_layer.update()

# --- Assertions: header filled, reveals lined, handles attached,
# bidet holder/hose connected, paper plate flush, shower entry open.
scene = bpy.context.scene
deps = bpy.context.evaluated_depsgraph_get()


def ray(origin, direction, distance=3.0):
    return scene.ray_cast(deps, Vector(origin), Vector(direction), distance=distance)


def hit_name(origin, direction, distance=3.0):
    hit, point, _, _, obj, _ = ray(origin, direction, distance)
    return (obj.name if hit else None), point


name, point = hit_name((13.83, 5.20, 2.20), (0, 1, 0))
assert name == 'Q25_BathDoor_Header' and abs(point.y-5.648) < .01, \
    ('Doorway head still open from south', name, tuple(point))

name, point = hit_name((13.83, 6.30, 2.20), (0, -1, 0))
assert name == 'Q25_BathDoor_Header' and abs(point.y-5.820) < .01, \
    ('Doorway head still open from north', name, tuple(point))

name, point = hit_name((13.83, 5.20, 2.10), (0, 1, 0))
assert name.startswith('ProDoorTrim_CommonBath') and abs(point.y-5.635) < .01, \
    ('Head trim south face misplaced', name, tuple(point))

# Tunnel reveals are lined (trim, not exposed ExactWall_5).
name, point = hit_name((13.83, 5.735, 1.20), (1, 0, 0))
assert name == 'ProDoorTrim_CommonBath_E' and abs(point.x-14.130) < .01, \
    ('Tunnel east reveal still exposed', name, tuple(point))
name, point = hit_name((13.83, 5.735, 2.15), (-1, 0, 0))
assert name == 'ProDoorTrim_CommonBath_W' and abs(point.x-13.425) < .01, \
    ('Tunnel west reveal above head still exposed', name, tuple(point))
name, point = hit_name((13.60, 5.50, 1.80), (-1, 0, 0))
assert name == 'ProDoorTrim_CommonBath_W' and abs(point.x-13.425) < .01, \
    ('Pier east face still exposed', name, tuple(point))


def curve_points(name):
    obj = bpy.data.objects[name]
    pts = []
    for spline in obj.data.splines:
        pts.extend(tuple(obj.matrix_world @ p.co) for p in spline.bezier_points)
    return pts


def bounds(name):
    obj = bpy.data.objects[name]
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    return (min(p.x for p in pts), max(p.x for p in pts),
            min(p.y for p in pts), max(p.y for p in pts),
            min(p.z for p in pts), max(p.z for p in pts))


leaf = bpy.data.objects['ProDoorLeaf_CommonShower']
handle_pts = curve_points('Q8_Shower_DoorHandle')
leaf_east = bounds('ProDoorLeaf_CommonShower')[1]
assert min(p[0] for p in handle_pts) <= leaf_east + .005, \
    ('Shower handle still floating off leaf', min(p[0] for p in handle_pts), leaf_east)

# Bath door: leaf stands diagonally open (free edge well east of the
# west wall tiles) and both lever handle standoffs start inside the
# leaf slab (perp offset from the hinge line within leaf thickness).
_u = Vector((math.sin(DOOR_ANG), math.cos(DOOR_ANG)))
_n = Vector((math.cos(DOOR_ANG), -math.sin(DOOR_ANG)))


def _leaf_coords(pt):
    rel = Vector(pt[:2]) - Vector((HINGE.x, HINGE.y))
    return rel.dot(_u), rel.dot(_n)


_along, _perp = _leaf_coords(curve_points('Q8_BathDoor_Handle')[0])
assert 0.55 < _along < 0.70 and 0.015 < _perp < 0.035, \
    ('Bath door inside handle not embedded in rotated leaf', _along, _perp)
_along, _perp = _leaf_coords(curve_points('Q26_BathDoor_HandleOut')[0])
assert 0.55 < _along < 0.70 and -0.005 < _perp < 0.020, \
    ('Bath door corridor handle not embedded in rotated leaf', _along, _perp)
_leaf_obj = bpy.data.objects['ProDoorLeaf_CommonBath']
_free = max((_leaf_obj.matrix_world @ v.co for v in _leaf_obj.data.vertices),
            key=lambda w: (w.xy-Vector((HINGE.x, HINGE.y))).dot(_u))
assert _free.x > 13.63, ('Bath door free edge still against west wall', tuple(_free))

# Bidet: hose starts inside the grip and ends at the holder plate front.
hose_pts = curve_points('Q8_Toilet_BidetHose')
grip = bounds('Q8_Toilet_BidetSpray')
assert grip[0]-.01 <= hose_pts[0][0] <= grip[1]+.01 and grip[2]-.01 <= hose_pts[0][1] <= grip[3]+.01 \
    and grip[4]-.01 <= hose_pts[0][2] <= grip[5]+.01, ('Bidet hose not in grip', hose_pts[0], grip)
assert hose_pts[-1][1] >= 6.735, ('Bidet hose does not reach holder plate', hose_pts[-1])

# Paper plate back flush with the south tile face (y5.829).
plate = bounds('Q8_Toilet_PaperPlate')
assert abs(plate[2]-5.829) < .01, ('Paper plate not flush on tile face', plate)

# Dry towel centred on the bar centreline (y4.600, z1.370 within towel).
towel = bounds('Q8_Dry_Towel')
assert towel[2] < 4.600 < towel[3] and towel[4] < 1.370 < towel[5], ('Towel not on bar', towel)

# Handset hose top endpoint lands on the grip bottom centre.
hose2_pts = curve_points('Q8_Shower_Hose')
grip2 = bounds('Q8_Shower_HandsetGrip')
assert abs(hose2_pts[-1][0]-(grip2[0]+grip2[1])/2) < .03 \
    and abs(hose2_pts[-1][1]-(grip2[2]+grip2[3])/2) < .03 \
    and abs(hose2_pts[-1][2]-grip2[4]) < .03, ('Handset hose endpoint off grip', hose2_pts[-1], grip2)

name, point = hit_name((13.95, 6.0, 1.4), (0, 1, 0), distance=.65)
assert name is None, ('Shower entry corridor blocked', name, tuple(point))

runpy.run_path(os.path.join(ROOT, 'scripts/verify_common_bath.py'))

scene = bpy.context.scene
scene['Q25_common_bath_entry'] = 1
scene['Q26_common_bath_fixtures'] = 1
scene['Q25_common_bath_entry_source'] = \
    'Measured opening/wall faces in Q24 blend; VR015/016 doorway; shower leaf parked kept, handle reattached'
scene['Q26_common_bath_fixtures_source'] = \
    'Q12-detached fixtures reattached; tunnel reveals lined to actual faces x13.385/x14.135; VR016_b bidet holder'
scene['Q27_common_bath_door'] = 1
scene['Q27_common_bath_door_source'] = \
    'Bath door leaf opened 70deg diagonally inward per plan crop; both-side lever handles rotated with leaf'
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('Q25+Q26+Q27 COMMON BATH ENTRY+FIXTURES+DOOR SAVED', flush=True)
