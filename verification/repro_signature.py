import bpy, json, hashlib
def r(v): return round(float(v),4)
objs=[]
for o in bpy.data.objects:
    mats=[m.name for m in o.data.materials] if o.type=='MESH' and o.data else None
    objs.append([o.name,o.type,o.parent.name if o.parent else None,[r(x) for row in o.matrix_world for x in row],o.data.name if o.data else None,mats])
objs.sort()
data={
 'objects':objs,
 'cameras':sorted([[o.name,round(o.data.lens,3),round(o.data.shift_y,4)] for o in bpy.data.objects if o.type=='CAMERA']),
 'scene':[bpy.context.scene.render.engine,bpy.context.scene.render.resolution_x,bpy.context.scene.render.resolution_y,bpy.context.scene.view_settings.exposure,bpy.context.scene.view_settings.look,bpy.context.scene.unit_settings.system,bpy.context.scene.unit_settings.scale_length],
 'counts':[len(bpy.data.objects),len([o for o in bpy.data.objects if o.type=='MESH']),len(bpy.data.materials),len(bpy.data.collections)],
}
s=json.dumps(data,sort_keys=True,ensure_ascii=False,separators=(',',':'))
print('SIG',hashlib.sha256(s.encode()).hexdigest())
print('COUNTS',data['counts'])
print('CAMS',data['cameras'])
print('SCENE',data['scene'])
