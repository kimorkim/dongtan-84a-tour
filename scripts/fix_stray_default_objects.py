"""Q29: remove stray factory objects that leak into the web GLB.

Evidence (measured in the Q28 blend + exported GLB):
- 'Cube' (Blender factory default cube, hide_render+hide_viewport)
  sits at the origin spanning x-0.97..0.95, y-0.98..1.14, z-1..1.
  The glTF exporter includes hide_viewport objects, so the cube is
  GLB node 60 and renders in the web tour as a waist-high white box
  piercing the refuge west/south walls (user report). It is also
  missing from every Blender render because hide_render is set.
  No modifier references it.
- 'Void_Elevator_Hall_Cutter' (hide_render only) is the live boolean
  cutter for Exact_Floor's Cut_ElevatorHall modifier and likewise
  leaks into the GLB (node 3) as a flat slab north-east of the unit.
  The boolean result is already evaluated every render, so applying
  the modifier permanently and then deleting the cutter keeps the
  exact floor geometry while removing the stray mesh from the GLB.

Fix: apply Exact_Floor's Cut_ElevatorHall boolean (assert evaluated
floor bounds unchanged), delete the cutter object/mesh, delete the
factory Cube object/mesh. Cameras/lights hidden objects are left
alone (non-mesh, invisible in the tour). Run inside Blender; does
not save until assertions pass.
"""
import os
import shutil

import bpy
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

backup = os.path.join(ROOT, 'models/backups/apt_84a_photoreal_tour_before_stray_object_fix.blend')
if not os.path.exists(backup):
    shutil.copy2(bpy.data.filepath, backup)


def evaluated_bounds(obj):
    deps = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(deps)
    pts = [ev.matrix_world @ Vector(c) for c in ev.bound_box]
    return (min(p.x for p in pts), max(p.x for p in pts),
            min(p.y for p in pts), max(p.y for p in pts),
            min(p.z for p in pts), max(p.z for p in pts))


floor = bpy.data.objects['Exact_Floor']
before = evaluated_bounds(floor)
cutter = bpy.data.objects.get('Void_Elevator_Hall_Cutter')
assert cutter is not None, 'Void cutter missing (already applied?)'
mods = [m for m in floor.modifiers if m.type == 'BOOLEAN' and getattr(m, 'object', None) == cutter]
assert len(mods) == 1, f'expected one elevator-hall boolean on Exact_Floor, got {len(mods)}'

bpy.ops.object.select_all(action='DESELECT')
floor.select_set(True)
bpy.context.view_layer.objects.active = floor
bpy.ops.object.modifier_apply(modifier=mods[0].name)
bpy.context.view_layer.update()
after = evaluated_bounds(floor)
assert all(abs(a-b) < 1e-6 for a, b in zip(before, after)), \
    ('Floor bounds changed after applying boolean', before, after)

cutter_mesh = cutter.data
bpy.data.objects.remove(cutter, do_unlink=True)
if cutter_mesh and cutter_mesh.users == 0:
    bpy.data.meshes.remove(cutter_mesh)

cube = bpy.data.objects.get('Cube')
assert cube is not None, 'factory Cube not found (already removed?)'
users = [(o.name, m.type) for o in bpy.data.objects if o is not cube
         for m in o.modifiers if getattr(m, 'object', None) == cube]
assert not users, f'Cube referenced by modifiers: {users}'
cube_mesh = cube.data
bpy.data.objects.remove(cube, do_unlink=True)
if cube_mesh and cube_mesh.users == 0:
    bpy.data.meshes.remove(cube_mesh)

assert bpy.data.objects.get('Cube') is None
assert bpy.data.objects.get('Void_Elevator_Hall_Cutter') is None
for obj in bpy.data.objects:
    for mod in obj.modifiers:
        ref = getattr(mod, 'object', None)
        assert ref is None or ref.name in bpy.data.objects, \
            f'dangling modifier reference {obj.name}.{mod.name} -> {ref}'

bpy.context.scene['Q29_stray_objects'] = 1
bpy.context.scene['Q29_stray_objects_source'] = \
    'Factory Cube hidden object leaked into GLB (node 60) piercing refuge walls; elevator-hall cutter boolean applied then removed'
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('Q29 STRAY OBJECTS REMOVED AND SAVED', flush=True)
