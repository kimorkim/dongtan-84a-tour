import bpy
from mathutils import Vector
print("WALLPROBE_START", flush=True)
scene=bpy.context.scene
# hide shower leaf+handle so rays reach west wall behind glass
hidden=[]
for n in ('ProDoorLeaf_CommonShower','Q8_Shower_DoorHandle'):
    o=bpy.data.objects.get(n)
    if o: o.hide_viewport=True; hidden.append(o)
bpy.context.view_layer.update()
deps=bpy.context.evaluated_depsgraph_get()
def ray(origin,direction,label=""):
    hit,loc,no,idx,obj,mat=scene.ray_cast(deps,Vector(origin),Vector(direction).normalized())
    if not hit:
        print(f"{label} MISS", flush=True); return
    fm=""
    try: fm=obj.data.materials[obj.data.polygons[idx].material_index].name
    except Exception: pass
    print(f"{label} -> {obj.name} mat={fm} at ({loc.x:.3f},{loc.y:.3f},{loc.z:.3f}) n=({no.x:.2f},{no.y:.2f},{no.z:.2f})", flush=True)
cam2=(13.97,7.02,1.55)
print("-- west scan from inside shower (leaf hidden) --", flush=True)
for y in (6.6,6.8,7.0,7.2,7.4,7.55):
    for z in (1.2,1.8,2.2):
        hit,loc,no,idx,obj,mat=scene.ray_cast(deps,Vector(cam2),(Vector((13.40,y,z))-Vector(cam2)).normalized())
        fm=""
        try: fm=obj.data.materials[obj.data.polygons[idx].material_index].name
        except Exception: pass
        print(f"W y{y} z{z}: {obj.name if hit else 'MISS'} mat={fm} at ({loc.x:.3f},{loc.y:.3f},{loc.z:.3f})" if hit else f"W y{y} z{z}: MISS", flush=True)
print("-- straight west rays --", flush=True)
for y in (6.8,7.0,7.2,7.4):
    for z in (1.0,1.5,2.0):
        ray((13.97,y,z),(-1,0,0),f"WEST y{y} z{z}")
print("-- Img1 south/dry rays --", flush=True)
cam1=(13.92,6.55,1.55)
for pt in [(14.30,5.65,1.50),(14.96,5.00,1.50),(14.35,5.90,1.50),(13.83,5.65,1.50)]:
    ray(cam1,(Vector(pt)-Vector(cam1)),f"IMG1->{pt}")
for o in hidden: o.hide_viewport=False
print("WALLPROBE_END", flush=True)
