"""Q31: close the visible gap around the dry-vanity basin rim.

Evidence (measured in the Q30 blend + web-tour screenshot):
- Q8_Dry_Counter (top z0.880) has a real boolean cutout, but the
  cutter superellipse (semi-axes 0.185/0.265) and the basin loft top
  ring (0.190/0.270 at z0.854, centre 14.62/5.00) leave the basin wall
  sloping away below the counter (0.160/0.235 at z0.800). From an
  oblique above-counter view (web tour at x14.00/y5.34) the sightline
  through the rim gap hits the dark cabinet void / basin backface,
  reading as a black crescent 'hole' around the bowl.
- Fix v3 (user report: the v2 shrink-cutout made the bowl look
  sunken/split under the counter): restore the original counter
  cutout (0.185/0.265) and rebuild the basin loft with a flare ring
  at counter-top level (0.185/0.265 at z0.880, meeting the cut edge
  flush) sloping out to the original top ring (0.190/0.270 at
  z0.854). The seam sits exactly at the cut edge with no gap and no
  overhang shadow crescent. The short-lived flange and the v2
  shrink-cut are both removed by this script. Faucet and bottles
  are untouched.
- Fix v4 (user report: counter torn away from cabinet): the v3
  rebuild used the nominal Q8 centre (14.620, 5.000), but the whole
  vanity assembly was Q12-shifted to centre ~(14.539, 5.102)
  (cabinet doors x14.304, sides y4.588/5.598, faucet centre y5.102,
  waste centre (14.539, 5.102)). Counter/basin are therefore rebuilt
  at the shifted centre with the counter footprint matched to the
  shifted cabinet (west edge x14.286 overhanging the doors, south
  edge y4.568, north edge y5.618), so the counter sits on the
  cabinet again.
Run inside Blender; does not save until assertions pass.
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

backup = os.path.join(ROOT, 'models/backups/apt_84a_photoreal_tour_before_basin_rim_fix.blend')
if not os.path.exists(backup):
    shutil.copy2(bpy.data.filepath, backup)

for obj in list(bpy.data.objects):
    if obj.name.startswith('Q31_BasinRim') or obj.name in ('Q8_Dry_Counter', 'Q8_Dry_Basin', 'Q31_TempSinkCut'):
        bpy.data.objects.remove(obj, do_unlink=True)

col = A.get_col('Apt_CommonBathDetail')
ceramic = bpy.data.materials.get('Mat_Q8_Ceramic') or bpy.data.materials['Mat_DoorFrame_White']

CX, CY = 14.539, 5.102
COUNT = 64
POWER = 4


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


def superellipse(rx, ry, z):
    pts = []
    for i in range(COUNT):
        a = 2*math.pi*i/COUNT
        c, s = math.cos(a), math.sin(a)
        def rounded(v):
            return math.copysign(abs(v)**(2/POWER), v)
        pts.append((CX+rx*rounded(c), CY+ry*rounded(s), z))
    return pts


def loft(name, rings, mat, count=64, power=4, caps=True):
    def rounded(value):
        return math.copysign(abs(value)**(2/power), value)
    verts = [(cx+rx*rounded(math.cos(i*2*math.pi/count)),
              cy+ry*rounded(math.sin(i*2*math.pi/count)), z)
             for cx, cy, rx, ry, z in rings for i in range(count)]
    faces = [(j*count+i, j*count+(i+1) % count, (j+1)*count+(i+1) % count, (j+1)*count+i)
             for j in range(len(rings)-1) for i in range(count)]
    if caps:
        faces.append(tuple(reversed(range(count))))
        faces.append(tuple(range((len(rings)-1)*count, count*len(rings))))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    mesh.materials.append(mat)
    for face in mesh.polygons:
        face.use_smooth = len(face.vertices) == 4
    return obj


# Restore the original counter cutout (0.185/0.265) at the
# Q12-shifted vanity centre (CX, CY), with the counter footprint
# matched to the shifted cabinet (doors front x14.304, south face
# y4.588, north face y5.598, backsplash east face x14.877), and
# rebuild the basin with a flush flare ring at counter-top level.
quartz = bpy.data.materials.get('Mat_Q8_Quartz') or ceramic
top = box('Q8_Dry_Counter', 14.286, 14.880, 4.568, 5.618, 0.850, 0.880, quartz)
cutter = loft('Q31_TempSinkCut', [(CX, CY, .185, .265, .70), (CX, CY, .185, .265, .96)], ceramic)
bpy.context.view_layer.objects.active = top
bpy.ops.object.modifier_apply(modifier=top.modifiers[0].name)
bpy.context.view_layer.update()
boolean = top.modifiers.new('Q31 sink opening', 'BOOLEAN')
boolean.operation = 'DIFFERENCE'
boolean.object = cutter
bpy.context.view_layer.objects.active = top
bpy.ops.object.modifier_apply(modifier=boolean.name)
bpy.data.objects.remove(cutter, do_unlink=True)

# Basin rebuilt with flush flare: top ring matches the cut edge at
# counter-top level, then the original Q8 rings below.
loft('Q8_Dry_Basin', [
    (CX, CY, .185, .265, .880),
    (CX, CY, .190, .270, .854),
    (CX, CY, .160, .235, .800),
    (CX, CY, .105, .150, .725),
    (CX, CY, .025, .035, .715),
    (CX, CY, .001, .001, .715),
], ceramic, caps=False)

bpy.context.view_layer.update()

# --- Assertions: former gap points land on the counter top (outside
# the restored cutout), basin centre unchanged, basin top flush with
# the counter top at the cut edge.
scene = bpy.context.scene
deps = bpy.context.evaluated_depsgraph_get()


def bounds(name):
    obj = bpy.data.objects[name]
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    return (min(p.x for p in pts), max(p.x for p in pts),
            min(p.y for p in pts), max(p.y for p in pts),
            min(p.z for p in pts), max(p.z for p in pts))


def ray_down(x, y):
    hit, loc, _, _, hit_obj, _ = scene.ray_cast(deps, Vector((x, y, 1.40)), Vector((0, 0, -1)))
    return (hit_obj.name if hit else None), loc


name, loc = ray_down(CX, CY-0.285)
assert name == 'Q8_Dry_Counter' and abs(loc.z-0.880) < .002, \
    ('South rim gap point should now be counter top', name, tuple(loc))
name, loc = ray_down(CX+0.200, CY-0.180)
assert name == 'Q8_Dry_Counter' and abs(loc.z-0.880) < .002, \
    ('East rim gap point should now be counter top', name, tuple(loc))
assert bpy.data.objects.get('Q31_BasinRimFlange') is None
# Counter footprint must overhang the shifted cabinet on west/south
# and cover it on the north (no torn-away cantilever look).
_counter = bounds('Q8_Dry_Counter')
assert _counter[0] < 14.304 and _counter[2] < 4.588 and _counter[3] > 5.598, \
    ('Counter footprint misaligned with shifted cabinet', _counter)
_basin_obj = bpy.data.objects['Q8_Dry_Basin']
_basin_top_z = max((_basin_obj.matrix_world @ v.co).z for v in _basin_obj.data.vertices)
assert abs(_basin_top_z - 0.880) < .002, ('Basin top not flush with counter top', _basin_top_z)
name, loc = ray_down(CX+0.050, CY)
assert name == 'Q8_Dry_Basin' and loc.z < 0.75, \
    ('Basin bottom should still hit basin surface', name, tuple(loc))

bpy.context.scene['Q31_dry_vanity_basin_rim'] = 1
bpy.context.scene['Q31_dry_vanity_basin_rim_source'] = \
    'Counter+basin rebuilt at Q12-shifted vanity centre (14.539,5.102) flush flare rim; cabinet-aligned footprint'
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('Q31 BASIN RIM REPAIR SAVED', flush=True)
