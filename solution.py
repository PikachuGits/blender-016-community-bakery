"""Alderfold / bread shop. Run from this directory with Blender 5.0.0."""
import collections
import math
import os
from pathlib import Path
import random
import shlex
import sys
import time

import bpy
from mathutils import Vector

START = time.monotonic()
ROOT = Path(__file__).parent
os.chdir(ROOT)
preview = '--preview' in sys.argv
log = open('.preview.log' if preview else 'execution.log', 'w', buffering=1)
sys.stdout.flush()
sys.stderr.flush()
os.dup2(log.fileno(), 1)
os.dup2(log.fileno(), 2)
print('Blender', bpy.app.version_string, '| build_hash', bpy.app.build_hash.decode(),
      '| build_platform', bpy.app.build_platform.decode(), flush=True)
print('Command', shlex.join([bpy.app.binary_path, *sys.argv[1:]]), flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = 'Alderfold • morning bake'
random.seed(3468)
R = random.uniform
pi = math.pi
sin, cos, exp, sqrt = math.sin, math.cos, math.exp, math.sqrt
counts = collections.Counter()
geo = {}
current = scene.collection
parent = None

def group(name):
    global current, parent
    current = bpy.data.collections.new(name)
    scene.collection.children.link(current)
    parent = None

def obj(name, data, loc=(0,0,0), rot=(0,0,0)):
    counts[name] += 1
    ob = bpy.data.objects.new(f'{name} · {counts[name]:03d}', data)
    current.objects.link(ob)
    ob.parent = parent
    ob.location = loc
    ob.rotation_euler = rot
    return ob

def assembly(name, loc=(0,0,0), yaw=0):
    global parent
    parent = None
    parent = obj(name, None, loc, (0,0,yaw))
    parent.empty_display_type = 'PLAIN_AXES'
    parent.empty_display_size = .09
    return parent

def linear(c):
    v = int(c,16)/255
    return v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4

def color(h):
    return tuple(linear(h[i:i+2]) for i in (0,2,4))+(1,)

def material(name, base, rough=.5, metal=0, shades=None, scale=3, axis=(1,1,1), bump=.0006, fine=370):
    m = bpy.data.materials.new(name)
    m.diffuse_color = color(base)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n.get('Principled BSDF')
    b.inputs['Base Color'].default_value = color(base)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if shades:
        tc = n.new('ShaderNodeTexCoord')
        v = n.new('ShaderNodeVectorMath'); v.operation='MULTIPLY'
        l.new(tc.outputs['Object'],v.inputs[0]); v.inputs[1].default_value=axis
        noise=n.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value=scale
        noise.inputs['Detail'].default_value=3.5; noise.inputs['Distortion'].default_value=.35
        l.new(v.outputs[0],noise.inputs[0])
        ramp=n.new('ShaderNodeValToRGB')
        a,d=ramp.color_ramp.elements
        a.position=.17; d.position=.84; a.color=color(shades[0]); d.color=color(shades[1])
        l.new(noise.outputs['Fac'],ramp.inputs[0]); l.new(ramp.outputs[0],b.inputs['Base Color'])
        grain=n.new('ShaderNodeTexNoise'); grain.inputs['Scale'].default_value=fine
        l.new(tc.outputs['Object'],grain.inputs[0])
        bm=n.new('ShaderNodeBump'); bm.inputs['Strength'].default_value=.25; bm.inputs['Distance'].default_value=bump
        l.new(grain.outputs[0],bm.inputs['Height']); l.new(bm.outputs[0],b.inputs['Normal'])
        # Millimetre-scale relief and wider variations in polish respond to grazing light.
        polish=n.new('ShaderNodeMapRange')
        polish.inputs['To Min'].default_value=max(.015,rough-.19)
        polish.inputs['To Max'].default_value=min(.98,rough+.23)
        l.new(noise.outputs['Fac'],polish.inputs['Value'])
        l.new(polish.outputs['Result'],b.inputs['Roughness'])
        relief=n.new('ShaderNodeBump')
        relief.inputs['Strength'].default_value=.38
        relief.inputs['Distance'].default_value=bump*1.75
        l.new(noise.outputs['Fac'],relief.inputs['Height'])
        l.new(bm.outputs[0],relief.inputs['Normal'])
        l.new(relief.outputs[0],b.inputs['Normal'])
    return m

oak=material('Quarter sawn oak • honey oil','A8784C',.39,0,('795132','C49767'),4,(.8,26,32))
endwood=material('Oiled elm • vertical cut','986C43',.43,0,('775034','C49769'),4,(24,20,1))
walnut=material('Smoked walnut • grain','654534',.36,0,('483127','886348'),4,(1,30,30))
green=material('Juniper • satin enamel','344E43',.37)
sage=material('Celadon • cabinet paint','79917F',.37)
shadow=material('Spruce shadow','283A35',.52)
red=material('Oxide red • letterpress','923C2A',.42)
ink=material('Bottle green ink','223B32',.49)
brass=material('Brushed brass','AF8E56',.32,.72,('806F52','BA9D68'),15,(2,70,2),.00012)
steel=material('Brushed nickel','AEB9B9',.32,.89,('929A9A','C5CDCA'),28,(1.4,2.2,54),.000085)
iron=material('Blackened steel','303333',.37,.65)
rubber=material('Castor rubber','363939',.72)
cream=material('Warm porcelain','F6E9CF',.3)
paper=material('Uncoated ivory card','F6E8CC',.75,0,('EBDDBE','FBF1DF'),85,bump=.0001)
kraft=material('Folded kraft • honey','BF9262',.73,0,('A67B54','D8AD7F'),110,bump=.0002)
plaster=material('Limewash • warm chalk','ECE4D3',.87,0,('D5CBBB','F5ECDC'),1.5,bump=.0015)
grout=material('Warm grey tile joints','898377',.90,0,('726D60','A6A193'),165,bump=.0009)
stone=material('Honed limestone • counters','D6CCB6',.38,0,('AA9C83','EBE1CB'),27,(1,2,1),bump=.0007)
floorstone=[material('Limestone flag '+str(i),c,.54,0,(c,'D7CBB2'),8,(1,2.1,1),bump=.00085) for i,c in enumerate(['ADA491','B1A998','BAB09B','B7AA98'])]
tiles=[material('Hand glazed laurel '+str(i),c,.23,0,(c,'799380'),7,bump=.00115) for i,c in enumerate(['365547','4E6957','446051','536B58'])]
glass=material('Polished low iron glazing','E2F6E9',.025)
# Thin glass with Fresnel reflections and clear transmitted rays, including shadows.
nt=glass.node_tree; nt.nodes.remove(nt.nodes.get('Principled BSDF'))
tr=nt.nodes.new('ShaderNodeBsdfTransparent'); gl=nt.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.018
fr=nt.nodes.new('ShaderNodeLayerWeight')
reflection=nt.nodes.new('ShaderNodeMapRange');reflection.inputs['To Min'].default_value=.027;reflection.inputs['To Max'].default_value=.14
nt.links.new(fr.outputs['Facing'],reflection.inputs['Value'])
mix=nt.nodes.new('ShaderNodeMixShader')
for out,ip in [(reflection.outputs[0],mix.inputs[0]),(tr.outputs[0],mix.inputs[1]),(gl.outputs[0],mix.inputs[2]),(mix.outputs[0],nt.nodes.get('Material Output').inputs[0])]: nt.links.new(out,ip)
# Light wipe marks change reflected highlights without clouding the sightline.
tc=nt.nodes.new('ShaderNodeTexCoord')
streaks=nt.nodes.new('ShaderNodeVectorMath');streaks.operation='MULTIPLY'
streaks.inputs[1].default_value=(1.7,2.6,21)
nt.links.new(tc.outputs['Object'],streaks.inputs[0])
finish=nt.nodes.new('ShaderNodeTexNoise');finish.inputs['Scale'].default_value=14
nt.links.new(streaks.outputs[0],finish.inputs[0])
rough=nt.nodes.new('ShaderNodeMapRange')
rough.inputs['From Min'].default_value=.32;rough.inputs['From Max'].default_value=.72
rough.inputs['To Min'].default_value=.009;rough.inputs['To Max'].default_value=.079
nt.links.new(finish.outputs['Fac'],rough.inputs['Value'])
nt.links.new(rough.outputs[0],gl.inputs['Roughness'])
edge=material('Polished glass edge','99C1AD',.20,.18)
lightmat=material('Milk glass • lit','FFF4CC',.26)
bs=lightmat.node_tree.nodes.get('Principled BSDF'); bs.inputs['Emission Color'].default_value=color('FFF1CE'); bs.inputs['Emission Strength'].default_value=2
serif=bpy.data.fonts.load('assets/xits-math.otf'); serif.pack(); serif.filepath='//assets/xits-math.otf'

def mesh(name,v,f,m,smooth=False):
    data=bpy.data.meshes.new(name); data.from_pydata(v,[],f); data.materials.append(m); data.update()
    if smooth: data.polygons.foreach_set('use_smooth',[True]*len(f))
    return data

cube_faces=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def cubeverts(x,y,z):
    return [(a*x/2,b*y/2,c*z/2) for a,b,c in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]

def bevel(ob,w):
    if w:
        mod=ob.modifiers.new('Eased edges','BEVEL'); mod.width=w; mod.segments=3
        mod=ob.modifiers.new('Planar highlights','WEIGHTED_NORMAL')
    return ob

def box(name,p,d,m,b=.002,rot=(0,0,0)):
    key=('box',d,m.name)
    if key not in geo: geo[key]=mesh(name,cubeverts(*d),cube_faces,m)
    return bevel(obj(name,geo[key],p,rot),b)

def rings_data(name,rings,m,smooth=True,closed=False):
    size=len(rings[0]); v=[p for r in rings for p in r]; f=[]
    for i in range(len(rings) if closed else len(rings)-1):
        k=(i+1)%len(rings)
        for j in range(size):
            h=(j+1)%size; f.append((i*size+j,i*size+h,k*size+h,k*size+j))
    if not closed: f.extend([tuple(reversed(range(size))),tuple(range(len(v)-size,len(v)))])
    return mesh(name,v,f,m,smooth)

def turned(name,p,profile,m,seg=40,rot=(0,0,0)):
    key=('lathe',tuple(profile),m.name,seg)
    if key not in geo:
        geo[key]=rings_data(name,[[(r*cos(2*pi*j/seg),r*sin(2*pi*j/seg),z) for j in range(seg)] for z,r in profile],m)
    return obj(name,geo[key],p,rot)

def cyl(name,p,r,h,m,rot=(0,0,0),seg=32):
    return turned(name,p,[(-h/2,r),(-h/2+min(h*.08,.001),r),(h/2-min(h*.08,.001),r),(h/2,r)],m,seg,rot)

def line(name,points,r,m,cyclic=False):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=2; c.resolution_u=1
    s=c.splines.new('POLY'); s.points.add(len(points)-1)
    for a,p in zip(s.points,points): a.co=(*p,1)
    s.use_cyclic_u=cyclic; c.materials.append(m)
    return obj(name,c)

def text(name,words,p,size,m,classic=False,align='CENTER',rot=(pi/2,0,0),space=1):
    key=('lettering',words,size,m.name,classic,align,space)
    if key not in geo:
        c=bpy.data.curves.new(name,'FONT'); c.body=words; c.size=size; c.align_x=align; c.align_y='CENTER'
        c.space_character=space
        if classic:
            c.font=serif; c.size=size*2.72
        c.materials.append(m); geo[key]=c
    return obj(name,geo[key],p,rot)

def boxes_join(name,items,mats,b=.001):
    v=[];f=[];ids=[]
    for p,d,ind in items:
        off=len(v);v.extend([(x+p[0],y+p[1],z+p[2]) for x,y,z in cubeverts(*d)])
        f.extend([tuple(off+i for i in face) for face in cube_faces]);ids.extend([ind]*6)
    data=mesh(name,v,f,mats[0])
    for mat in mats[1:]: data.materials.append(mat)
    data.polygons.foreach_set('material_index',ids)
    return bevel(obj(name,data),b)

def wheat(x,y,z,s,m):
    # Engraved botanical device: one curved rachis, paired lanceolate grains, awns.
    pts=[(x+s*.11*(i/10)**2,y,z+s*i/10) for i in range(11)]
    line('Rachis',pts,s*.011,m)
    for i in range(1,7):
        t=.11*i; mid=x+s*.11*t*t
        for side in [-1,1]:
            wid=s*side*(.16-.008*i)
            line('Engraved kernel',[(mid,y,z+t*s),(mid+wid*.72,y,z+(t+.035)*s),(mid+wid,y,z+(t+.13)*s),(mid+wid*.3,y,z+(t+.095)*s)],s*.009,m,True)
            line('Awn',[(mid+wid,y,z+(t+.13)*s),(mid+wid*1.3,y,z+(t+.21)*s)],s*.006,m)

group('01   /   Envelope & joinery')
assembly('Shop shell')
box('Floor bedding',(0,-.3,-.0928),(9.36,7.48,.18),grout)
floor_items=[]
for i in range(15):
    for j in range(12):
        floor_items.append(((-4.375+i*.625,-3.74+j*.625,-.014),(.6195,.6195,.028),random.randrange(4)))
boxes_join('Honed square limestone flags',floor_items,floorstone,.0022)
box('Ceiling',(0,-.3,3.46),(9.4,7.5,.16),plaster)
box('Back wall',(0,3.32,1.69),(9.4,.20,3.38),plaster)
box('Right wall',(4.65,-.3,1.69),(.18,7.4,3.38),plaster)
for z,h in [(.09,.17),(3.27,.085),(3.33,.045)]:
    box('Back moulding',(0,3.193,z),(9.22,.064,h),sage if z<1 else cream)
    box('Side moulding',(4.535,-.31,z),(.06,7.13,h),sage if z<1 else cream)
# Glazed timber walls: local X spans each storefront, outward is local -Y.
def storefront(name,loc,yaw,width,doorbay=None):
    assembly(name,loc,yaw)
    n=5 if width>8 else 4
    w=width/n
    box('Lintel fascia',(0,0,3.14),(width,.22,.48),plaster,.009)
    for i in range(n):
        x=-width/2+(i+.5)*w
        if i!=doorbay:
            box('Spandrel',(x,0,.30),(w,.17,.60),green,.004)
            box('Raised field',(x,.092,.31),(w-.16,.032,.40),sage,.008)
            box('Sill cap',(x,0,.61),(w,.24,.062),oak,.009)
            box('Street glazing',(x,0,1.59),(w-.056,.008,1.92),glass,0)
        else:
            for dx in [-w/2+.04,w/2-.04]: box('Door stile',(x+dx,0,1.24),(.075,.085,2.48),green)
            for z,h in [(.17,.34),(2.45,.07)]: box('Door rail',(x,0,z),(w,.09,h),green)
            box('Door glass',(x,0,1.37),(w-.13,.008,2.09),glass,0)
            for sy in [-1,1]:
                line('Door pull',[(x+w*.33,.03*sy,.89),(x+w*.33,.095*sy,.89),(x+w*.33,.095*sy,1.28),(x+w*.33,.03*sy,1.28)],.014,brass)
        box('Clerestory pane',(x,0,2.71),(w-.05,.008,.36),glass,0)
    for i in range(n+1):
        box('Sash mullion',(-width/2+i*w,0,1.47),(.062,.13,2.94),green,.004)
    for i in range(n):
        box('Clerestory glazing bar',(-width/2+(i+.5)*w,0,2.72),(.033,.059,.36),green,.003)
    for z in [2.52,2.92]: box('Transom',(0,0,z),(width,.14,.066),green,.004)
storefront('Street-facing picture windows',(-4.59,-.32,0),-pi/2,7.12)
storefront('Entrance & return windows',(0,-3.92,0),0,9.18,3)
assembly('Service wall ceramic skirting')
box('Tile bedding',(0,3.182,.81),(9.19,.056,1.62),grout)
items=[((-4.49+i*.181,3.164+R(-.0008,.0008),.090+j*.18),(.175,.025,.174),random.randrange(4)) for i in range(51) for j in range(9)]
boxes_join('Glazed square tilework',items,tiles,.004)
box('Tile cap',(0,3.151,1.635),(9.18,.050,.036),green)
# Two slim roof timber beams and perimeter cornice.
for y in [-2.95,.68]:
    box('Painted ceiling beam',(0,y,3.315),(9.18,.16,.13),cream,.008)
# One continuous pastry surface per loaf. A per-vertex bake field follows the actual folds and cuts.
def bake_material(name,palette,gloss):
    m=material(name,palette[2],gloss)
    nt=m.node_tree;n,l=nt.nodes,nt.links
    coord=n.new('ShaderNodeTexCoord')
    field=n.new('ShaderNodeAttribute');field.attribute_name='toast'
    def grain(scale,detail):
        v=n.new('ShaderNodeTexNoise');v.inputs['Scale'].default_value=scale;v.inputs['Detail'].default_value=detail
        l.new(coord.outputs['Object'],v.inputs[0]);return v.outputs['Fac']
    def calc(op,a,b):
        v=n.new('ShaderNodeMath');v.operation=op
        for i,x in enumerate((a,b)):
            if isinstance(x,(float,int)):v.inputs[i].default_value=x
            else:l.new(x,v.inputs[i])
        return v.outputs[0]
    macro=grain(26,4);fine=grain(520,2)
    tone=calc('ADD',field.outputs['Fac'],calc('MULTIPLY',calc('SUBTRACT',macro,.5),.58))
    tone=calc('ADD',tone,calc('MULTIPLY',calc('SUBTRACT',fine,.5),.4))
    ramp=n.new('ShaderNodeValToRGB');cr=ramp.color_ramp
    for i,(pos,col) in enumerate(zip([.02,.26,.49,.72,.95],palette)):
        e=cr.elements[i] if i==0 else cr.elements.new(pos)
        e.position=pos;e.color=color(col)
    cr.elements.remove(cr.elements[-1])
    b=n.get('Principled BSDF')
    l.new(tone,ramp.inputs[0])
    pores=n.new('ShaderNodeTexVoronoi');pores.inputs['Scale'].default_value=410
    l.new(coord.outputs['Object'],pores.inputs[0])
    speck=n.new('ShaderNodeValToRGB');sp=speck.color_ramp
    sp.elements[0].position=.13;sp.elements[0].color=(.42,.26,.16,1)
    sp.elements[1].position=.34;sp.elements[1].color=(1,1,1,1)
    l.new(pores.outputs['Distance'],speck.inputs[0])
    coat=n.new('ShaderNodeMixRGB');coat.blend_type='MULTIPLY';coat.inputs[0].default_value=.82
    l.new(ramp.outputs[0],coat.inputs[1]);l.new(speck.outputs[0],coat.inputs[2]);l.new(coat.outputs[0],b.inputs['Base Color'])
    b.inputs['Specular IOR Level'].default_value=.30
    bm=n.new('ShaderNodeBump');bm.inputs['Distance'].default_value=.0017;bm.inputs['Strength'].default_value=.33
    l.new(fine,bm.inputs['Height']);l.new(bm.outputs[0],b.inputs['Normal'])
    return m
crust=bake_material('Sourdough • scored crust and flour', ['E2C59A','C3985F','A3632E','884921','542A14'],.68)
def dusted_crust(m):
    # Fine flour adheres unevenly on the upper crust. Patchy fissures interrupt its surface.
    nt=m.node_tree;n,l=nt.nodes,nt.links;b=n.get('Principled BSDF')
    source=b.inputs['Base Color'].links[0].from_socket
    normal=b.inputs['Normal'].links[0].from_socket
    coords=n.new('ShaderNodeTexCoord').outputs['Object']
    def noise(scale,detail):
        node=n.new('ShaderNodeTexNoise');node.inputs['Scale'].default_value=scale
        node.inputs['Detail'].default_value=detail;l.new(coords,node.inputs[0])
        return node.outputs['Fac']
    def remap(signal,a,b,lo,hi):
        node=n.new('ShaderNodeMapRange')
        for field,value in [('From Min',a),('From Max',b),('To Min',lo),('To Max',hi)]:node.inputs[field].default_value=value
        l.new(signal,node.inputs[0]);return node.outputs[0]
    def multiply(a,b):
        n1=n.new('ShaderNodeMath');n1.operation='MULTIPLY'
        l.new(a,n1.inputs[0]);l.new(b,n1.inputs[1]);return n1.outputs[0]
    geom=n.new('ShaderNodeNewGeometry');axes=n.new('ShaderNodeSeparateXYZ')
    l.new(geom.outputs['Normal'],axes.inputs[0])
    flour=multiply(remap(noise(19,4),.44,.70,.0,.59),remap(axes.outputs['Z'],-.04,.76,.1,1))
    flour=multiply(flour,remap(noise(620,2),.36,.57,.20,1))
    mix=n.new('ShaderNodeMixRGB');l.new(flour,mix.inputs[0])
    l.new(source,mix.inputs[1]);mix.inputs[2].default_value=color('DCC59F')
    cells=n.new('ShaderNodeTexVoronoi');cells.feature='DISTANCE_TO_EDGE'
    cells.inputs['Scale'].default_value=154;l.new(coords,cells.inputs[0])
    cracks=multiply(remap(cells.outputs['Distance'],.016,.047,.74,0),remap(noise(43,3),.43,.62,0,1))
    coat=n.new('ShaderNodeMixRGB');l.new(cracks,coat.inputs[0]);l.new(mix.outputs[0],coat.inputs[1])
    coat.inputs[2].default_value=color('6F431F');l.new(coat.outputs[0],b.inputs['Base Color'])
    bm=n.new('ShaderNodeBump');bm.invert=True;bm.inputs['Distance'].default_value=.00082
    bm.inputs['Strength'].default_value=.50
    l.new(cracks,bm.inputs['Height']);l.new(normal,bm.inputs['Normal']);l.new(bm.outputs[0],b.inputs['Normal'])
    l.new(remap(noise(58,3),.28,.71,.49,.88),b.inputs['Roughness'])
dusted_crust(crust)
laminated=bake_material('Egg washed lamination',['F6D99F','E5B46F','CC873E','9E531B','733910'],.35)
sugar=bake_material('Cardamom and cinnamon dough',['F1D5A2','E3B77B','BB7A40','915328','633B23'],.42)
jam=material('Roasted apricot glaze','E99626',.19,0,('BD5C12','F8B23A'),45,bump=.0005)
custard=material('Vanilla custard','F3D594',.31,0,('EBC57D','F8DEAA'),65)
def pastrymesh(name,rings,fields,m):
    d=rings_data(name,rings,m)
    att=d.attributes.new('toast','FLOAT','POINT');att.data.foreach_set('value',fields)
    return d

milk=bake_material('Milk bun | thin satin skin',['F9E9C4','F2D8A5','E9BC83','D29457','AA673E'],.70)
milk_bs=milk.node_tree.nodes.get('Principled BSDF')
milk_bs.inputs['Subsurface Weight'].default_value=.08
milk_bs.inputs['Subsurface Scale'].default_value=.002
crumb=material('Cut crumb | fibrous ivory','EAD9B4',.89,0,('CAB78B','F8EACB'),170,(1,1,1.6),.00055,750)
toastwall=material('Sandwich crust','9C6236',.67,0,('754423','C68C52'),61,(1,4,2),.0004)
ryeskin=bake_material('Rye | dark bran',['D0BE9B','AA8962','8D694A','68432D','482E20'],.84)
baguetteskin=bake_material('Baguette | blistered amber',['F0D3A0','D9A662','C18B49','A5682F','794A23'],.54)

def milk_roll(seed):
    rng=random.Random(seed)
    w=rng.uniform(.061,.074);d=rng.uniform(.056,.067);height=rng.uniform(.066,.082)
    phase=rng.uniform(0,2*pi);blush=rng.uniform(-.06,.08)
    rings=[];fields=[]
    profile=[(0,.61),(.035,.72),(.12,.85),(.30,.98),(.48,1),(.68,.94),(.82,.81),(.92,.62),(.973,.38),(1,.015)]
    from bisect import bisect_right
    for sample in range(101):
        t=sample/100
        k=min(len(profile)-2,bisect_right([pt[0] for pt in profile],t)-1)
        lo,hi=profile[k:k+2];fraction=(t-lo[0])/(hi[0]-lo[0])
        r=lo[1]+(hi[1]-lo[1])*fraction
        ring=[]
        for j in range(128):
            a=j*2*pi/128
            form=(abs(cos(a))**2.7+abs(sin(a))**2.7)**(-1/2.7)
            r1=r*(1+.018*sin(5*a+phase)+.012*sin(3*a-t*4+phase)+.007*sin(23*a+phase)*exp(-((t-.18)/.18)**2))
            side=exp(-((t-.29)/.20)**2)
            folds=(.012*sin(39*t+3*sin(2*a+phase))+.008*sin(65*t+5*a+phase))*side
            dent=.094*exp(-((math.atan2(sin(a-phase),cos(a-phase))/.54)**2)-((t-.40)/.22)**2)
            folds*=.34+.66*(.5+.5*sin(3*a+phase+2*t))**2
            r1*=1+folds-dent
            ring.append((w*r1*cos(a)*form,d*r1*sin(a)*form,height*t*(1+.023*r*sin(3*a+phase))))
            fields.append(.16+blush+.72*t**2+.038*cos(a+phase)*r)
        rings.append(ring)
    return pastrymesh('Pillowy milk roll',rings,fields,milk)

def carved_crumb(inner, seed, rustic):
    from mathutils.geometry import delaunay_2d_cdt
    def intersect_point_poly_2d(p,poly):
        x,y=p;inside=False
        for i,(a,b) in enumerate(poly):
            c,d=poly[i-1]
            if (b>y)!=(d>y) and x<(c-a)*(y-b)/(d-b)+a:inside=not inside
        return inside
    from mathutils.noise import noise
    rng=random.Random(seed)
    poly=[Vector(q) for q in inner]
    lo=[min(p[k] for p in inner) for k in (0,1)]
    hi=[max(p[k] for p in inner) for k in (0,1)]
    # Large voids form first. Smaller cells fill the intervening crumb.
    pts=list(inner); loops=[list(range(len(inner)))]; cells=[]
    for k in range(1450):
        x=rng.uniform(lo[0],hi[0]);y=rng.uniform(lo[1],hi[1])
        if k<40:r=rng.uniform(.004,.009) if rustic else rng.uniform(.0028,.0052)
        elif k<360:r=rng.uniform(.0014,.0045) if rustic else rng.uniform(.001,.0034)
        else:r=rng.uniform(.00055,.00195)
        if not intersect_point_poly_2d(Vector((x,y)),poly):continue
        if any((x-u)**2+(y-v)**2<(r+rr+.00036)**2 for u,v,rr in cells):continue
        if not all(intersect_point_poly_2d(Vector((x+r*dx,y+r*dy)),poly) for dx,dy in [(-1,-1),(1,-1),(1,1),(-1,1)]):continue
        cells.append((x,y,r));ids=[];angle=rng.random()*pi;ratio=rng.uniform(.48,.94)
        lobes=rng.choice([2,3,4]);phase=rng.random()*6
        for j in range(14):
            a=j*2*pi/14;radius=r*(.87+.107*sin(lobes*a+phase)+.035*sin(5*a-phase))
            u=radius*cos(a);v=ratio*radius*sin(a)
            ids.append(len(pts));pts.append((x+u*cos(angle)-v*sin(angle),y+u*sin(angle)+v*cos(angle)))
        loops.append(ids)
    for _ in range(1200):
        x=rng.uniform(lo[0],hi[0]);y=rng.uniform(lo[1],hi[1])
        if intersect_point_poly_2d(Vector((x,y)),poly) and all((x-u)**2+(y-v)**2>(r+.00018)**2 for u,v,r in cells):pts.append((x,y))
    xy,_,tris,orig,_,owners=delaunay_2d_cdt([Vector(q) for q in pts],[],loops,1,1e-8)
    lookup={v:i for i,ids in enumerate(orig) for v in ids}
    def relief(x,y):
        return .00060*noise(Vector((x*113,y*155,seed*.019)))+.00035*noise(Vector((x*390,y*260,seed*.024)))
    vertices=[(u,v,relief(u,v)) for u,v in xy];faces=[tuple(f) for f,o in zip(tris,owners) if 0 in o and len(o)==1]
    slots=[0]*len(faces)
    for ids,(x,y,r) in zip(loops[1:],cells):
        last=[lookup[i] for i in ids];depth=r*rng.uniform(.76,1.55)
        driftx=rng.uniform(-.32,.32)*r;drifty=rng.uniform(-.34,.34)*r
        for size,t in [(.91,.11),(.94,.39),(.74,.72),(.43,.93),(.16,1.)]:
            ring=[]
            for index in ids:
                u,v=pts[index];ring.append(len(vertices))
                xx=x+(u-x)*size+t*driftx;yy=y+(v-y)*size+t*drifty
                vertices.append((xx,yy,relief(xx,yy)+depth*t))
            for j in range(len(ids)):
                faces.append((last[j],last[(j+1)%len(ids)],ring[(j+1)%len(ids)],ring[j]));slots.append(0)
            last=ring
        faces.append(tuple(last));slots.append(0)
    return vertices,faces,slots,lookup

def sandwich_slice(seed,heel):
    from mathutils.geometry import delaunay_2d_cdt
    rng=random.Random(seed)
    shape=[(-.83,0),(.83,0),(.96,.025),(1,.075),(1,.69),(.99,.75),(1.06,.80),(1.07,.86),(1.02,.918),(.90,.961),(.71,.986),(.35,1),(-.05,1.012),(-.53,1.003),(-.81,.978),(-.99,.94),(-1.07,.887),(-1.08,.825),(-1.01,.764),(-1,.69),(-1,.075),(-.96,.025)]
    outer=[(.068*x,.124*z) for x,z in shape]
    inner=[(x*.945,.004+z*.934) for x,z in outer]
    surface,f,slots,idx=carved_crumb(inner,seed,False)
    v=[(x,.25*z+depth,z) for x,z,depth in surface]
    def face(indices,slot):
        f.append(tuple(indices));slots.append(slot)
    start=len(v);v.extend((x,.25*z,z) for x,z in outer)
    depth=.075 if heel else .016
    back=len(v);v.extend((x,.25*z+depth,z) for x,z in outer)
    for j in range(len(outer)):
        k=(j+1)%len(outer)
        face((start+j,start+k,idx[k],idx[j]),1)
        face((start+k,start+j,back+j,back+k),1)
    face(reversed(range(back,back+len(outer))),1)
    data=mesh('Milk loaf | sliced face',v,f,crumb);data.materials.append(toastwall)
    data.polygons.foreach_set('material_index',slots)
    return data

dusted_crust(baguetteskin)
def micro_bubbles(m):
    nt=m.node_tree;n,l=nt.nodes,nt.links;b=n.get('Principled BSDF')
    coords=n.new('ShaderNodeTexCoord').outputs['Object']
    v=n.new('ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=260;l.new(coords,v.inputs[0])
    dome=n.new('ShaderNodeMapRange');dome.interpolation_type='SMOOTHERSTEP'
    dome.inputs['From Min'].default_value=.08;dome.inputs['From Max'].default_value=.38
    dome.inputs['To Min'].default_value=1;dome.inputs['To Max'].default_value=0
    l.new(v.outputs['Distance'],dome.inputs[0])
    bump=n.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.0007;bump.inputs['Strength'].default_value=.56
    previous=b.inputs['Normal'].links[0].from_socket;l.new(previous,bump.inputs['Normal'])
    l.new(dome.outputs[0],bump.inputs['Height']);l.new(bump.outputs[0],b.inputs['Normal'])
for rind in (crust,baguetteskin,ryeskin):micro_bubbles(rind)

def egg_wash(m):
    nt=m.node_tree;n,l=nt.nodes,nt.links;b=n.get('Principled BSDF')
    coords=n.new('ShaderNodeTexCoord')
    brush=n.new('ShaderNodeVectorMath');brush.operation='MULTIPLY';brush.inputs[1].default_value=(1.5,6,2)
    l.new(coords.outputs['Object'],brush.inputs[0])
    noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=11;l.new(brush.outputs[0],noise.inputs[0])
    normal=n.new('ShaderNodeNewGeometry');axis=n.new('ShaderNodeSeparateXYZ');l.new(normal.outputs['Normal'],axis.inputs[0])
    mask=n.new('ShaderNodeMath');mask.operation='MULTIPLY'
    l.new(noise.outputs['Fac'],mask.inputs[0]);l.new(axis.outputs['Z'],mask.inputs[1])
    polish=n.new('ShaderNodeMapRange');polish.inputs['From Min'].default_value=.28;polish.inputs['From Max'].default_value=.57
    polish.inputs['To Min'].default_value=.66;polish.inputs['To Max'].default_value=.215
    l.new(mask.outputs[0],polish.inputs[0]);l.new(polish.outputs[0],b.inputs['Roughness'])
    b.inputs['Specular IOR Level'].default_value=.47
egg_wash(laminated)
def opened_crumb(contour,seed):
    from mathutils.geometry import delaunay_2d_cdt
    rng=random.Random(seed)
    outer=[(y,z) for _,y,z in contour]
    cy=(max(y for y,z in outer)+min(y for y,z in outer))*.5
    cz=max(z for y,z in outer)*.47
    inner=[(cy+(y-cy)*.951,cz+(z-cz)*.94) for y,z in outer]
    surface,triangles,slots,lookup=carved_crumb(inner,seed,True)
    vs=[(depth,y,z) for y,z,depth in surface];fs=[tuple(reversed(q)) for q in triangles]
    def face(ids,slot):
        fs.append(tuple(reversed(ids)));slots.append(slot)
    start=len(vs);vs.extend(contour)
    for j in range(len(outer)):
        k=(j+1)%len(outer);face([start+j,start+k,lookup[k],lookup[j]],1)
    data=mesh('Country loaf cut face',vs,fs,crumb);data.materials.append(toastwall)
    data.polygons.foreach_set('material_index',slots)
    return data

def loaf(kind,variant,cut=False):
    rng=random.Random(variant+4307)
    A,B,H={'Country batard':(.139,.085,.113),'Demi baguette':(.18,.047,.070),'Malted rye':(.132,.094,.106)}[kind]
    if kind=='Country batard':A*=1.18;B*=.89;H*=.90
    A*=rng.uniform(.88,1.04)
    B*=rng.uniform(.85,1.09)
    H*=rng.uniform(.84,1.17)
    phase=rng.uniform(0,2*pi)
    bias=rng.uniform(-.13,.13)
    banana=rng.uniform(-.018,.018)
    browning=rng.uniform(-.10,.12)
    knead=rng.uniform(1.85,2.75)
    rings=[];fields=[];fracture=[]
    for i in range(245):
        x=(i/244*2-1)*.999999
        rad=(1-abs(x)**knead)**.55*(1+bias*x)
        # A baker's shallow-angled blade frees a flap. The oven spring pushes
        # this lip back over the open crumb, giving its tip an actual undercut.
        mid=1.72+.18*x+.064*sin(4*x+phase)+.018*sin(29*x+phase)
        spread=(.30 if kind=='Demi baguette' else .36)*max(0,1-(abs(x)/.92)**4)
        spread*=.82+.16*sin(x*8+phase)+.06*sin(32*x+phase)
        e=mid+spread
        sections=[(0,0,0),(mid-spread,0,0),(mid-.65*spread,-.025,1),
                  (mid+.22*spread,-.042,1),(e,-.035,1),
                  (e-.29*spread,.007,1),(e-.59*spread,.078,0),
                  (e+.24*spread,.052,0),(e+spread,.008,0),(2*pi,0,0)]
        counts_axis=[44,7,14,13,7,7,10,12,84]
        gate=min(1,spread/.23)
        ring=[]
        for k,count in enumerate(counts_axis):
            sa,za,ma=sections[k];sb,zb,mb=sections[k+1]
            for j in range(count):
                t=j/count
                a=sa+(sb-sa)*t;sy=cos(a);up=sin(a)
                perturb=.0006*sin(67*x+18*a+phase)+.0019*sin(11*x-4*a+phase)
                fr=(1-t)*ma+t*mb
                rag=sin(51*x+7*a+phase)*.0016+sin(108*x-2*a)*.0008
                ear=(za+(zb-za)*t)*H*gate*(1.38+.6*sin(x*13+phase))
                islip=k in (4,5,6,7)
                zz=H*(.38+.665*rad*up)*(1+.035*sin(3*a+phase))+ear+perturb*rad
                zz+=gate*(fr*.0017*sin(x*93+a*71)+(rag if islip else 0))
                y=B*rad*sy+banana*(1-x*x)+.0015*sin(a*3+x*7+phase)*rad
                if islip:y+=rag*gate*.58
                ring.append((A*x,y,max(0,zz)))
                fracture.append(fr*gate)
                sole=.27*max(0,-up)**1.5
                mottling=.116*sin(7*x+2*a+phase)+.069*sin(x*19-4*a)+.05*cos(x*12+8*a+phase)
                fields.append(.49+.18*max(0,up)+browning+sole+mottling+( .16*gate if islip else 0))
        rings.append(ring)
    rind={'Country batard':crust,'Malted rye':ryeskin,'Demi baguette':baguetteskin}[kind]
    section=None
    if cut:
        rings=rings[len(rings)//2:]
        offset=122*len(rings[0]);fields=fields[offset:];fracture=fracture[offset:]
        section=opened_crumb(rings[0],variant)
    data=pastrymesh(kind,rings,fields,rind);data.materials.append(crumb)
    for poly in data.polygons:
        if len(poly.vertices)==4 and sum(fracture[i] for i in poly.vertices)/4>rng.uniform(.46,.63):
            poly.material_index=1;poly.use_smooth=False
    if cut:
        import bmesh
        bm=bmesh.new();bm.from_mesh(data);bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm,geom=[bm.faces[-2]],context='FACES_ONLY')
        bm.to_mesh(data);bm.free()
        return data,section
    return data

def croissant(variant):
    rng=random.Random(variant+921)
    length=rng.uniform(.088,.109);girth=rng.uniform(.043,.054)
    bend=rng.uniform(.068,.109);rolls=rng.uniform(5.3,7.6)
    asym=rng.uniform(-.16,.16);toast=rng.uniform(-.12,.12)
    key=('crescent',variant)
    if key in geo:return geo[key]
    rings=[];fields=[]
    for i in range(249):
        t=i/248;u=2*t-1
        env=max(.014,1-abs(u)**1.55)**.76
        radius=girth*env*(1+u*asym)
        ring=[]
        for j in range(96):
            a=j*2*pi/96
            # Skew the rolling seam around the dough. Each turn has a lip and fine flaky laminae.
            phase=(t*rolls+.19*cos(a)+.045*sin(3*a+variant)+.08*sin(t*9))%1
            lift=.79+.29*(1-phase)**.64-.17*exp(-((phase-.94)/.064)**2)
            micro=.020*sin(phase*2*pi*6+1.1*sin(a*7+t*15))+.009*sin(phase*2*pi*12+sin(a*11))
            r=radius*(lift+micro)
            xx=length*u
            yy=-bend*abs(u)**1.65*(1+asym*u)+.014+cos(a)*r
            zz=max(0,.004+env*.026+sin(a)*r*.81+.0008*sin(a*17+t*90)*env)
            ring.append((xx,yy,zz))
            fields.append(.48+toast+.30*max(0,sin(a))+.12*(1-phase)-.51*exp(-((phase-.90)/.10)**2)+.035*sin(phase*2*pi*9))
        rings.append(ring)
    geo[key]=pastrymesh('Rolled butter crescent',rings,fields,laminated);return geo[key]

def coil(variant):
    rng=random.Random(variant+149)
    turns=rng.uniform(2.15,2.95);radius=rng.uniform(.050,.063)
    rise=rng.uniform(.81,1.14);offset=rng.uniform(-.009,.009);toast=rng.uniform(-.11,.12)
    key=('coil',variant)
    if key in geo:return geo[key]
    rings=[];fields=[]
    for i in range(143):
        t=i/142;a=t*2*pi*turns+variant*.7;r=.004+radius*t
        z=.025+.011*(1-t);w=.012+.005*sin(t*pi)+.0011*sin(a*12+variant)
        ring=[]
        for j in range(26):
            b=2*pi*j/26
            rr=r+w*cos(b)
            ring.append((rr*cos(a)+offset*t*t,rr*sin(a)*(1+offset*9),max(0,(z+sin(b)*(.028+.005*(1-t)))*rise)))
            fields.append(.46+toast+.28*max(0,cos(b))+.18*exp(-((b-1.10)/.24)**2)+.04*sin(30*a))
        rings.append(ring)
    geo[key]=pastrymesh('Cinnamon spiral',rings,fields,sugar)
    geo[key].flip_normals();return geo[key]

def danish(variant):
    rng=random.Random(variant+137)
    width=rng.uniform(.063,.077);depth=rng.uniform(.05,.062)
    corner=rng.uniform(3.1,6.2);toast=rng.uniform(-.10,.14);phase=rng.random()*pi
    key=('Danish',variant)
    if key in geo:return geo[key]
    rings=[];fields=[]
    for i in range(15):
        t=i/14;ring=[]
        for j in range(72):
            a=2*pi*j/72
            form=(abs(cos(a))**corner+abs(sin(a))**corner)**(-1/corner)
            lip=.88+.092*t+.016*(i%2)+.012*sin(7*a+phase+i*.35)
            ring.append((width*lip*cos(a)*form,depth*lip*sin(a)*form,t*(.010+.0013*sin(4*a+phase))))
            fields.append(.36+toast+.27*(i%2)+.10*sin(a*3+phase))
        rings.append(ring)
    for i in range(21):
        t=max(0,i)/20*.9998;ring=[]
        for j in range(72):
            a=j*2*pi/72; r=(1-t)*.999+.0005
            form=(abs(cos(a))**corner+abs(sin(a))**corner)**(-1/corner)
            z=.004+.019*sin(t*pi*.5)+.028*exp(-((t-.18)/.145)**2)+.001*sin(a*13+variant)
            corner_lift=.0035*sin(3*a+phase)+.0022*sin(7*a-variant)
            z+=corner_lift*(1-t)+.0013*sin(t*115+1.4*sin(a*6+phase))*(1-t)
            z+=.008*(1-t)
            ring.append((width*r*cos(a)*form,depth*r*sin(a)*form*(1+.05*sin(3*a+phase)),z))
            fields.append(.46+toast+.34*exp(-((t-.17)/.12)**2)+.105*sin(t*71+sin(a*5)))
        rings.append(ring)
    geo[key]=pastrymesh('Apricot pastry shell',rings,fields,laminated);return geo[key]

oat=material('Rolled oats • pale gold','D1AE76',.71)
linseed=material('Toasted flax','71442C',.43)
sesame=material('Sesame ivory','DAC49B',.56)
def grains(surface,kind,variant):
    """Surface-oriented individual grains, merged and shared across the batch."""
    key=('garnish',kind,variant)
    if key in geo:return geo[key]
    rng=random.Random(172+variant+sum(map(ord,kind)))
    v=[];f=[];ids=[]
    eligible=[q for q in surface.polygons if q.normal.z>.28 and q.center.z>.019 and len(q.vertices)==4]
    for q in rng.sample(eligible,min(len(eligible),195 if kind=='Malted rye' else 92)):
        base=q.center.copy();normal=q.normal.normalized()
        u=normal.cross(Vector((0,1,0))).normalized(); w=normal.cross(u).normalized()
        a=rng.random()*pi; major=u*cos(a)+w*sin(a);minor=normal.cross(major)
        matidx=rng.choices([0,1,2],weights=[4,2,5] if kind=='Malted rye' else [6,1,1])[0]
        length=rng.uniform(.0022,.0049) if matidx==0 else rng.uniform(.0017,.0032)
        breadth=length*rng.uniform(.34,.62);h=length*.25
        base-=normal*.00025;k=len(v)
        for ringH,shrink in [(0,.71),(h*.61,1),(h,.61)]:
            for j in range(7):
                b=j*2*pi/7
                v.append(base+major*(length*cos(b)*shrink)+minor*(breadth*sin(b)*shrink)+normal*ringH)
        for r in range(2):
            for j in range(7):f.append(tuple(k+i for i in (r*7+j,r*7+(j+1)%7,(r+1)*7+(j+1)%7,(r+1)*7+j)))
        f.append(tuple(k+14+j for j in range(7)));ids.extend([matidx]*15)
    d=mesh('Seeded rind',v,f,oat,True);d.materials.append(linseed);d.materials.append(sesame)
    d.polygons.foreach_set('material_index',ids);geo[key]=d
    return d

piece_numbers=collections.Counter()
def bread(kind,p,yaw=0):
    piece_numbers[kind]+=1
    v=piece_numbers[kind]*37+sum(map(ord,kind))
    if kind=='Butter croissant':data=croissant(v)
    elif kind=='Cinnamon coil':data=coil(v)
    elif kind=='Apricot Danish':data=danish(v)
    elif kind=='Milk rolls':data=milk_roll(v)
    elif kind in ('Milk toast','Tin loaf heel'):data=sandwich_slice(v,kind=='Tin loaf heel')
    elif kind=='Cut country loaf':
        data,section=loaf('Country batard',v,cut=True)
        obj('Exposed sourdough crumb',section,p,(0,0,yaw))
    else:data=loaf(kind,v)
    ob=obj(kind,data,p,(0,0,yaw))
    if kind in ('Butter croissant','Apricot Danish'):
        rng=random.Random(v+473)
        candidates=[q for q in data.polygons if len(q.vertices)==4 and .03<q.normal.z<.85 and q.center.z>.023]
        vs=[];faces=[]
        for q in rng.sample(candidates,min(len(candidates),62)):
            normal=q.normal.copy();center=q.center.copy()
            along=normal.cross(Vector((1,0,0))).normalized()*rng.uniform(.0017,.0042)
            across=normal.cross(along).normalized()*rng.uniform(.0007,.0024)
            j=len(vs);vs.extend([center-along,center+across,center+along+normal*.00075,center-across+normal*.00012])
            faces.append((j,j+1,j+2,j+3))
        if faces:obj('Lifting pastry scales',mesh('Detached edges of laminae',vs,faces,crumbmat),p,(0,0,yaw))
    if kind=='Malted rye':
        obj('Oat and seed crust',grains(data,kind,v),p,(0,0,yaw))
    if kind=='Apricot Danish':
        x,y,z=p
        x+=R(-.005,.005);y+=R(-.004,.004)
        fruit=R(.80,1.13)
        turned('Pastry cream',(x,y,z+.022),[(-.001,.042),(.004,.046),(.010,.031)],custard)
        turned('Apricot half',(x,y,z+.031),[(0,.027*fruit),(.005,.029*fruit),(.011,.026*fruit),(.017,.019*fruit),(.021*fruit,.006*fruit)],jam)
    return ob

group('02   /   Glass counters • morning selection')
sections=[('Breakfast pastries',-1.845,'VIENNOISERIE'),('Slow loaves',.245,'HEARTH  BREAD')]
W=2.09
def ticket(x,y,z,kind,price,number):
    box('Ticket brass foot',(x,y+.012,z+.004),(.059,.04,.008),brass,.002)
    box('Ticket stem',(x,y+.012,z+.023),(.012,.008,.042),brass,.001)
    box('Stock ticket',(x,y,z+.047),(.155,.003,.060),paper,.002)
    box('Printed hairline',(x,y-.0018,z+.047),(.138,.0003,.00065),red,0)
    text('Ticket item',kind,(x,y-.0021,z+.060),.0164,ink,True)
    text('Ticket edition','AF  /  '+number,(x-.064,y-.0021,z+.032),.0085,red,False,'LEFT',space=1.1)
    text('Ticket price',price,(x+.063,y-.0021,z+.033),.013,ink,False,'RIGHT')
pansteel=material('Seasoned sheet steel • satin patina','555550',.39,.64,('41413D','75736A'),17,(1,3,1),.00022,700)
crumbmat=material('Broken crust & loose flakes','B9864E',.79,0,('9A6336','D2A36C'),230,bump=.00055)
def pan_outline(w,d,r,z):
    points=[]
    for cx,cy,a in [(w/2-r,d/2-r,0),(-w/2+r,d/2-r,pi/2),(-w/2+r,-d/2+r,pi),(w/2-r,-d/2+r,3*pi/2)]:
        for j in range(8):
            t=a+j*pi/14
            points.append((cx+r*cos(t),cy+r*sin(t),z))
    return points

willow=material('Split willow | amber cane','B78452',.55,0,('96683C','C89961'),50,(2,1,8),.00032)
linen=material('Natural flax napkin','E4D9BC',.86,0,('CEBFA0','EDE2CB'),130,(1,1,3),.00035)
celadon=material('Ivory slip | glazed stoneware','EEE6D2',.24,0,('D4CEB8','F2ECDD'),70,bump=.00012)
# Grease penetrates the sheet in softly broken, irregular islands.
greaseproof=material('Greaseproof paper | absorbed butter','DFCCAB',.80,0,('DFCEAC','F0DFC1'),220,bump=.00020)
nt=greaseproof.node_tree;n=nt.nodes;l=nt.links
paper_bs=n.get('Principled BSDF')
attr=n.new('ShaderNodeAttribute');attr.attribute_name='butter'
stain=n.new('ShaderNodeMixRGB');l.new(attr.outputs['Fac'],stain.inputs[0])
l.new(paper_bs.inputs['Base Color'].links[0].from_socket,stain.inputs[1])
stain.inputs[2].default_value=color('B3996B');l.new(stain.outputs[0],paper_bs.inputs['Base Color'])
def lined_platter(x,y,z,w,d,kind):
    vertices=[];faces=[];values=[];rng=random.Random(173+int((x+3)*191)+int(z*100))
    spots=[(u+rng.uniform(-.018,.018),v+rng.uniform(-.02,.02),rng.uniform(.046,.076)) for u in [-.17,0,.17] for v in [-.15,0,.16]]
    for j in range(47):
        b=j/23-1
        for i in range(47):
            a=i/23-1;xx=a*(w-.113)/2;yy=b*(d-.106)/2
            curl=max(0,(max(abs(a),abs(b))-.90)/.10)
            vertices.append((xx,yy,z+.00025+curl**2*(.003+.0024*sin(11*a+16*b))))
            dist=min(math.hypot(xx-u,yy-v)/r for u,v,r in spots)
            values.append(.54*max(0,min(1,(1.19-dist+.13*sin(78*xx)*sin(103*yy))/.47)))
            k=j*47+i
            if i and j:faces.append((k-48,k-47,k,k-1))
    data=mesh('Greaseproof sheet',vertices,faces,greaseproof,True)
    data.attributes.new('butter','FLOAT','POINT').data.foreach_set('value',values)
    obj('Pastry paper',data,(x,y,0))
    return z+.00025

def loose_crumbs(x,y,h,kind,seed):
    rng=random.Random(seed)
    verts=[];faces=[]
    for i in range(72 if kind in ('Butter croissant','Apricot Danish','Milk toast') else 25):
        # Small clusters at the cut edge interspersed with single flakes.
        u=rng.choice([-.18,-.07,.15])+rng.gauss(0,.032)
        v=rng.choice([-.19,-.04,.13])+rng.gauss(0,.024)
        if abs(u)>.24 or abs(v)>.23:continue
        radius=rng.uniform(.0006,.0028)*(1.5 if kind=='Butter croissant' else 1)
        a=rng.uniform(0,2*pi);k=len(verts)
        for j in range(5):
            t=a+j*2*pi/5
            verts.append((u+radius*cos(t),v+radius*.64*sin(t),0))
        verts.append((u+.31*radius,v+.28*radius,radius*rng.uniform(.20,.66)))
        faces.extend((k+j,k+(j+1)%5,k+5) for j in range(5))
    obj('Loose crust flakes' if kind!='Milk toast' else 'Cutting crumbs',mesh('Loose crumbs',verts,faces,crumbmat),(x,y,h))

def retail_service(x,y,z,w,d,kind):
    if kind in ('Milk toast','Country batard','Demi baguette'):
        rings=[pan_outline(w-amount,d-amount,.045,h) for amount,h in [(.026,0),(.012,.005),(0,.016),(.003,.021),(.017,.025)]]
        obj('Carved elm bread board',rings_data('Oiled serving board',rings,oak,False),(x,y,z))
        return z+.025
    if kind not in ('Milk rolls','Malted rye'):
        rings=[pan_outline(w-amount,d-amount,r,h) for amount,r,h in [(.085,.075,0),(.058,.081,.004),(.009,.090,.021),(0,.090,.026),(.009,.088,.028),(.065,.074,.014),(.092,.067,.010)]]
        obj('Stoneware patisserie platter',rings_data('Pottery rim and well',rings,celadon),(x,y,z))
        return lined_platter(x,y,z+.010,w,d,kind)
    # Each reed weaves alternately above and below the stakes. Linen supports the stock.
    count=144
    def side(t):
        a=t*2*pi
        return Vector((math.copysign(abs(cos(a))**.40,cos(a)),math.copysign(abs(sin(a))**.40,sin(a))))
    # Equal arc-length samples keep the reed spacing even through rounded corners.
    profile=[side(j/1024) for j in range(1025)];length=[0.]
    for i in range(1024):length.append(length[-1]+(profile[i+1]-profile[i]).length)
    from bisect import bisect_left
    edge=[]
    for i in range(count):
        dist=length[-1]*i/count;j=max(1,bisect_left(length,dist))
        edge.append(profile[j-1].lerp(profile[j],(dist-length[j-1])/(length[j]-length[j-1])))
    def pos(v,f,h):
        return (x+v.x*(w/2-.008)*f,y+v.y*(d/2-.008)*f,z+h)
    for k in range(8):
        t=k/7
        pts=[pos(v,.928+t*.068+.0048*cos(pi*i/2+k*pi),.004+t*.046) for i,v in enumerate(edge)]
        line('Basket weaver',pts,.0032,willow,True)
    for i in range(0,count,2):
        line('Basket upright',[pos(edge[i],.927+k*.0097,.004+k*.00665) for k in range(8)],.0028,willow)
    line('Bound basket lip',[pos(v,1,.052) for v in edge],.005,willow,True)
    liner=[[(v.x*(w/2-.008)*f,v.y*(d/2-.008)*f,h+wav*(.6*sin(i*.49)+.4*sin(i*.24))) for i,v in enumerate(edge)] for f,h,wav in [(.90,0,0),(.905,.010,0),(.932,.027,.003),(.975,.047,.004),(.984,.048,.004)]]
    # The first cap is the flat linen-covered bottom; the top remains open.
    size=len(edge);verts=[q for ring in liner for q in ring]
    faces=[tuple(range(size))]
    for k in range(4):
        faces += [(k*size+i,(k+1)*size+i,(k+1)*size+(i+1)%size,k*size+(i+1)%size) for i in range(size)]
    obj('Flax basket liner',mesh('Soft linen folds',verts,faces,linen,True),(x,y,z+.002))
    return z+.002

for sec,(title,xc,inscr) in enumerate(sections):
    assembly(title,(xc,.38,0))
    box('Recessed plinth',(0,0,.051),(W-.09,.80,.102),shadow,.008)
    box('Cabinet carcass',(0,0,.32),(W-.008,.89,.44),sage,.006)
    ribs=[((-W/2+.031+i*.029,-.454,.33),(.020,.019,.404),0) for i in range(71)]
    boxes_join('Tambour face • individual reeds',ribs,[sage],.005)
    for zz in [.119,.53]:box('Cockbead',(0,-.466,zz),(W-.013,.027,.019),green,.003)
    for px in [-.511,.511]:
        box('Back access door',(px,.449,.311),(.99,.026,.397),sage,.004)
        box('Inset finger pull',(px,.464,.457),(.118,.009,.022),shadow,.005)
    box('Lower display deck',(0,0,.565),(W-.008,.97,.064),stone,.011)
    # The staff-side wrapping ledge is at standard 0.90 m working height.
    box('Staff wrapping ledge',(0,.415,.885),(W-.008,.195,.03),oak,.006)
    for x in [-W/2+.018,W/2-.018]:
        for y in [-.465,.465]:
            box('Mitred corner post',(x,y,.988),(.023,.023,.782),brass,.003)
        box('Side glazing',(x,0,.99),(.006,.902,.778),glass,0)
        box('Shelf bearer',(x,0,.916),(.026,.89,.020),brass,.002)
    for side in [-1,1]:
        xx=side*(W/2-.033)
        box('EPDM glazing gasket',(xx,-.466,.988),(.006,.009,.767),rubber,.0008)
        box('Edge of pane',(xx-side*.0034,-.465,.988),(.0014,.006,.764),edge,.0006)
        for zz in [.626,1.35]:
            box('Corner keeper',(xx,-.481,zz),(.055,.009,.036),brass,.003)
            cyl('Keeper machine screw',(xx,-.487,zz),.0065,.0035,steel,(pi/2,0,0),24)
            box('Screwdriver slot',(xx,-.4889,zz),(.007,.00045,.00125),iron,.0002)
    box('Glazing bed',(0,-.466,.599),(W-.058,.012,.006),rubber,.001)
    box('Glass display front',(0,-.465,.989),(W-.059,.006,.778),glass,0)
    box('Glass gallery roof',(0,0,1.385),(W-.006,.962,.009),glass,.002)
    for y in [-.47,.47]:
        box('Gallery roof rail',(0,y,1.383),(W-.003,.023,.022),brass,.003)
    box('Polished display shelf',(0,-.05,.929),(W-.032,.764,.012),glass,.002)
    box('Shelf arris',(0,-.431,.929),(W-.032,.003,.010),edge,.001)
    for x in [-.78,.78]:
        box('Rear upright',(x,.335,.770),(.013,.013,.34),brass)
        box('Bracket arm',(x,-.005,.916),(.012,.69,.018),brass)
    box('Enamel cabinet badge',(0,-.475,.332),(.72,.013,.111),green,.011)
    for xx in [-.34,.34]:cyl('Badge screw',(xx,-.483,.332),.006,.003,brass,(pi/2,0,0),16)
    text('Cabinet badge',inscr,(0,-.4824,.334),.040,cream,False,space=1.35)
    kinds=([['Cinnamon coil','Apricot Danish','Milk rolls'],['Butter croissant','Apricot Danish','Butter croissant']],
           [['Malted rye','Butter croissant','Demi baguette'],['Country batard','Milk toast','Milk rolls']])[sec]
    prices={'Butter croissant':'3.80','Cinnamon coil':'4.20','Apricot Danish':'4.60','Country batard':'7.50','Demi baguette':'3.50','Malted rye':'6.80','Milk toast':'4.80','Milk rolls':'2.60'}
    for tier,z in enumerate([.597,.935]):
        for k,x in enumerate([-.67,0,.67]):
            kind=kinds[tier][k]
            h=retail_service(x,-.018,z,.627,.60,kind)
            loose_crumbs(x,-.018,h,kind,718+sec*10+tier*3+k)
            if kind=='Milk toast':
                for stack in range(2):
                    yaw=.18+stack*.12
                    if stack==0:
                        # In a flat fan the upper crumb plane is exactly one slice thickness above the lower.
                        for row in range(4):
                            ob=bread(kind,(x-.135+.016*row,-.12+.022*row,h+.016*row+.016),-.46+.16*row)
                            ob.rotation_euler.x=-pi/2+math.atan(.25)
                            ob.location.z=h+(row+1)*.016*cos(math.atan(.25))
                    else:
                        for row in range(7):
                            offset=.016*row
                            bread('Tin loaf heel' if row==6 else kind,(x+.122-sin(yaw)*offset,-.043+cos(yaw)*offset,h),yaw)
            elif kind=='Country batard':
                for dx,dy,angle in [(-.103,-.15,-.14),(-.151,.096,.41),(.154,.06,1.24)]:
                    bread('Cut country loaf' if dy<0 else kind,(x+dx,dy,h),1.93 if dy<0 else angle+R(-.045,.045))
            elif kind=='Malted rye':
                for row in range(2):
                    for col in range(2):
                        bread(kind,(x+(col-.5)*.284+R(-.007,.007),-.155+row*.28+R(-.006,.006),h),.20+R(-.22,.22))
            elif kind=='Demi baguette':
                for col in range(3):
                    bread(kind,(x+(col-1)*.158+R(-.011,.011),-.006+R(-.048,.043),h),1.34+R(-.14,.15))
            else:
                cols=2 if kind=='Butter croissant' else 3
                for row in range(3):
                    for col in range(cols):
                        if row==0 and col==0 and k==2:continue
                        bread(kind,(x+(col-(cols-1)/2)*(.24 if cols==2 else .169)+R(-.016,.016),-.168+row*.158+R(-.012,.012),h),R(-.31,.31))
            ticket(x,-.365,z,kind,prices[kind],str(1+sec*6+tier*3+k).zfill(2))
group('03   /   Counter service')
assembly('Till & wrapping station',(1.885,.38,0))
box('Till toe kick',(0,0,.06),(1.10,.82,.12),shadow,.006)
box('Joiners cabinet',(0,0,.494),(1.17,.90,.75),walnut,.008)
for i in range(3):
    xx=-.39+i*.39
    for dx in [-.164,.164]:
        box('Mortised stile',(xx+dx,-.460,.495),(.046,.030,.68),endwood,.0023)
    for zz in [.181,.809]:
        box('Stub tenon rail',(xx,-.460,zz),(.281,.030,.051),oak,.0022)
        for dx in [-.164,.164]:
            cyl('Pegged corner joint',(xx+dx,-.476,zz),.006,.003,walnut,(pi/2,0,0),18)
    box('Floating walnut field',(xx,-.456,.495),(.283,.016,.582),endwood,.004)
for z in [.33,.66]:
    box('Staff drawer',(0,.461,z),(1.10,.028,.305),oak,.003)
    line('Drawer pull',[(-.08,.478,z),(-.08,.50,z),(.08,.50,z),(.08,.478,z)],.008,brass)
box('Cash wrap stone',(0,0,.891),(1.19,.988,.045),stone,.014)
desk=.9135
screen=material('Bonded touch display','1E302F',.24,.09)
housing=material('Terminal | satin graphite','414947',.37,.16)
def till_console():
    global parent
    cabinet=parent
    register=obj('Register assembly',None,(.036,.103,desk),(0,0,-.08));parent=register
    keymat=material('Keycaps | basalt','343E3E',.49)
    box('Steel cash drawer case',(0,0,.052),(.398,.326,.104),housing,.008)
    box('Till drawer reveal',(0,.164,.053),(.381,.002,.087),rubber,.002)
    box('Pull out cash tray',(0,.167,.053),(.369,.004,.076),iron,.003)
    box('Note insertion slot',(0,.170,.059),(.185,.002,.007),rubber,.001)
    cyl('Drawer lock',(-.148,.172,.056),.009,.005,steel,(pi/2,0,0),32)
    box('Lock keyway',(-.148,.175,.056),(.0022,.001,.010),iron,.0005)
    box('Keyboard deck',(0,.047,.116),(.354,.168,.024),shadow,.008)
    for row,keys in enumerate([('F1','F2','F3','F4','7','8','9','-'),('PLU','QTY','TAX','VOID','4','5','6','+'),('UP','DN','ESC','SUB','1','2','3','X'),('CASH','CARD','DISC','TOT','0','00','.','OK')]):
        for col,legend in enumerate(keys):
            xx=(3.5-col)*.041;yy=(row-1.5)*.037+.047
            box('Sculpted key cap',(xx,yy,.134),(.036,.030,.012),green if legend in ('CASH','OK','CARD') else keymat,.0037)
            text('Key legend',legend,(xx,yy,.1401),.0094,paper,rot=(0,0,pi))
    box('Display neck foot',(0,-.101,.112),(.12,.078,.016),iron,.006)
    box('Monitor upright',(0,-.101,.178),(.051,.042,.116),housing,.005)
    cyl('Display tilt hinge',(0,-.101,.238),.019,.092,iron,(0,pi/2,0))
    monitor=obj('Display with recessed bezel',None,(0,-.101,.236),(-.15,0,0))
    parent=monitor
    box('Monitor rear shell',(0,0,.091),(.326,.031,.193),housing,.009)
    box('Display gasket',(0,.016,.091),(.308,.0018,.175),rubber,.001)
    box('LCD front glass',(0,.0175,.091),(.297,.0012,.163),screen,.0005)
    text('POS heading','Alderfold',(0,.0183,.141),.037,cream,True,rot=(pi/2,0,pi))
    text('POS ready','REGISTER  01    /    READY',(0,.0183,.096),.009,paper,rot=(pi/2,0,pi))
    text('POS total','0.00',(-.084,.0183,.044),.022,paper,rot=(pi/2,0,pi))
    for i in range(10):box('Back vent',(-.047+i*.010,-.016,.120),(.004,.001,.016),ink,.0004)
    text('Rear plate','ALDERFOLD',(0,-.016,.067),.012,cream)
    parent=cabinet
till_console()
box('Payment reader',(.11,-.243,desk+.023),(.137,.116,.046),housing,.012)
box('Tap reader face',(.11,-.243,desk+.0468),(.117,.094,.0016),screen,.001)
text('Reader welcome','TAP',(.11,-.243,desk+.048),.016,paper,rot=(0,0,0),space=1.16)
px=.397;py=.10
box('Thermal printer',(px,py,desk+.068),(.148,.183,.136),housing,.014)
box('Tear bar',(px,py-.039,desk+.137),(.099,.008,.002),iron,.001)
# A strip swept from the slot around the torn lip. The printed rows use the same surface.
def slip(u,t):
    return (px+.038*u+.006*t*t,py-.039-.151*t+.008*sin(pi*t),
            desk+.138+.111*sin(pi*.96*t)-.077*t*t+.0018*u*t+.0011*u*u*sin(t*pi))
v=[slip(u,t/48) for t in range(49) for u in [-1,-.5,0,.5,1]]
f=[(5*j+i,5*j+i+1,5*j+i+6,5*j+i+5) for j in range(48) for i in range(4)]
ticket_stock=obj('Curled thermal receipt',mesh('Thermal paper',v,f,paper,True))
wall=ticket_stock.modifiers.new('Paper thickness','SOLIDIFY');wall.thickness=.000085
for j in range(13):
    t=.26+j*.048
    for u1,u2 in [(-.75,-.18+.16*sin(2*j)),(.43,.73)]:
        v=[Vector(slip(u,q))+Vector((0,-.00024,.00005)) for u,q in [(u1,t),(u2,t),(u2,t+.006),(u1,t+.006)]]
        obj('Thermal print',mesh('Printed row',v,[(0,1,2,3)],ink))
for i in range(4):box('Folded wrapping paper',(-.37,.14,.916+i*.002),(.31,.27,.002),kraft,.001,(0,0,i*.009))
kraft.node_tree.nodes.get('Principled BSDF').inputs['Specular IOR Level'].default_value=.16

def bag(x,y,z,w,d,h,style):
    global parent
    shelf=parent
    package=obj('Hand folded grocery bag',None,(x,y,z),(0,0,R(-.065,.065)))
    parent=package
    phase=R(0,2*pi);h*=R(.93,1.04);w*=R(.96,1.035)
    def skin(u,t,back=False):
        neck=max(0,min(1,(t-.64)/.31))
        depth=d*(.48-.398*neck**1.27)
        wave=.0045*sin(5*u+phase+5*t)+.002*sin(12*u+phase-7*t)
        crease=.006*exp(-((t-.19-.21*abs(u-.22))/.041)**2)
        swell=.010*(1-u*u)*sin(pi*t)
        relief=swell+wave-crease
        if not back:
            flat=max(0,min(1,(.92-abs(u))/.11,(t-.22)/.072,(.68-t)/.063))
            relief=relief*(1-flat)+(.008+.002*u)*flat
        return (w*.5*u*(.93+.07*sin(t*pi)),(1 if back else -1)*(depth+relief),
                h*t+.004*t*t*sin(3*u+phase))
    rings=[]
    for j in range(24):
        t=j/23;front=[skin(i/10-1,t) for i in range(21)]
        back=[skin(i/10-1,t,True) for i in reversed(range(21))]
        sides=[]
        for sign in [1,-1]:
            a=Vector(skin(sign,t,sign<0));b=Vector(skin(sign,t,sign>0))
            part=[]
            for k in range(1,8):
                v=a.lerp(b,k/8);v.x-=sign*.018*sin(pi*k/8)**3*(.32+.68*t)
                part.append(v)
            sides.append(part)
        rings.append(front+sides[0]+back+sides[1])
    obj('Crimped paper package',rings_data('Soft kraft with side gussets',rings,kraft))
    # A doubled fold bridges the pinched shoulders.
    line('Rolled paper fold',[skin(i/10-1,1) for i in range(21)],.0024,kraft)
    field=(paper,green,red)[style];typeink=(ink,cream,cream)[style]
    v=[];f=[]
    for j in range(9):
        for i in range(21):
            a,b,c=skin((i/10-1)*.79,.303+j*.037)
            v.append((a,b-.00035,c))
            if i and j:
                q=len(v)-1;f.append((q-22,q-21,q,q-1))
    obj('Front label stock',mesh('Formed label',v,f,field,True))
    # Warp the editable font-derived lettering onto the same front as the stock.
    for name,word,t,size,ser in [('Packet wordmark','Alderfold',.485,w*.205,True),
                                  ('Product description',['STONEGROUND','HOUSE RYE','OAT CRISPS'][style],.375,w*.083,False)]:
        glyph=text(name,word,(0,0,0),size,typeink,ser,rot=(0,0,0))
        bpy.context.view_layer.update()
        baked=bpy.data.meshes.new_from_object(glyph.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        for vtx in baked.vertices:
            xx,zz,_=vtx.co;u=xx/(w*.5*(.93+.07*sin(pi*t)))
            a,b,c=skin(u,t+zz/h)
            vtx.co=(a,b-.00072,c)
        # Rotating the font plane about +X preserves left-to-right order as seen from -Y.
        obj(name+' on paper',baked);bpy.data.objects.remove(glyph,do_unlink=True)
    parent=shelf

cartonboard=material('Unbleached kraft carton | pressed pulp','B58D61',.88,0,('A17C52','C4A075'),21,(1,1.6,1),.00020,800)
nt=cartonboard.node_tree;n=nt.nodes;l=nt.links;bs=n.get('Principled BSDF')
bs.inputs['Specular IOR Level'].default_value=.13
coords=n.new('ShaderNodeTexCoord')
stretch=n.new('ShaderNodeVectorMath');stretch.operation='MULTIPLY';stretch.inputs[1].default_value=(1.3,4.8,13)
l.new(coords.outputs['Object'],stretch.inputs[0])
fibres=n.new('ShaderNodeTexNoise');fibres.inputs['Scale'].default_value=155;fibres.inputs['Detail'].default_value=2.3
l.new(stretch.outputs[0],fibres.inputs[0])
pulp=n.new('ShaderNodeValToRGB');e1,e2=pulp.color_ramp.elements
e1.position=.29;e1.color=color('9A764F');e2.position=.64;e2.color=color('F5E7D3')
l.new(fibres.outputs['Fac'],pulp.inputs[0])
tint=n.new('ShaderNodeMixRGB');tint.blend_type='MULTIPLY';tint.inputs[0].default_value=.46
l.new(bs.inputs['Base Color'].links[0].from_socket,tint.inputs[1]);l.new(pulp.outputs[0],tint.inputs[2]);l.new(tint.outputs[0],bs.inputs['Base Color'])
relief=n.new('ShaderNodeBump');relief.inputs['Strength'].default_value=.25;relief.inputs['Distance'].default_value=.00022
l.new(fibres.outputs['Fac'],relief.inputs['Height']);l.new(bs.inputs['Normal'].links[0].from_socket,relief.inputs['Normal']);l.new(relief.outputs[0],bs.inputs['Normal'])
boardedge=material('Cut paperboard edge','C5A77B',.94)
def carton(x,y,z,style):
    global parent
    shelf=parent;parent=obj('Folded cracker carton',None,(x,y,z),(0,0,R(-.048,.048)))
    box('Kraft carton body',(0,0,.111),(.213,.126,.222),cartonboard,.0011)
    box('Glued side lap',(.1069,.044,.111),(.0008,.032,.220),cartonboard,.0003)
    for dx in [-.053,.053]:
        box('Dust flap',(dx,0,.2224),(.105,.124,.0008),boardedge,.00025)
    box('Tucked kraft lid',(0,.0005,.2233),(.212,.124,.0010),cartonboard,.00035)
    box('Thumb tuck',(0,-.0622,.218),(.082,.001,.010),boardedge,.0004)
    # Single ink print leaves the kraft fibres visible around the typography.
    col=red if style else ink
    text('Carton print','Alderfold',(0,-.06315,.160),.034,col,True)
    box('Printer rule',(0,-.06315,.136),(.114,.0002,.0008),col,0)
    text('Wafer variety','RYE WAFERS',(0,-.06316,.105),.015,col,space=1.14)
    text('Batch line','NET WT   180 g',(0,-.06316,.036),.009,col)
    parent=shelf

group('04   /   Bread library & bake room')
for bay,xc in enumerate([-2.53,-1.03,.47]):
    assembly('Grocery shelf bay '+str(bay+1),(xc,2.924,0))
    box('Foot frame',(0,.01,.112),(1.46,.477,.18),walnut,.006)
    for x in [-.717,.717]:
        for y in [-.21,.19]:box('Shelf upright',(x,y,1.012),(.043,.043,1.91),endwood,.006)
    for tier,z in enumerate([.235,.747,1.251,1.767]):
        for plank in range(3):
            box('Edge joined shelf stave',(0,-.168+plank*.168,z),(1.47,.167,.046),oak,.0018)
        box('Ticket rail',(0,-.256,z+.010),(1.46,.023,.058),walnut,.004)
        box('Brass label holder',(0,-.272,z+.012),(.252,.009,.046),brass,.003)
        box('Shelf ticket',(0,-.278,z+.012),(.232,.001,.034),paper,.001)
        text('Section slip',['PANTRY  GOODS','MILL  SERIES','THE  DAILY  LOAF','MORNING  BAKE'][tier],(0,-.280,z+.012),.015,ink,space=1.18)
        if tier==3:
            for j in range(4):
                bread('Country batard',(-.51+j*.33,-.02,z+.023),R(.42,.83))
        elif (tier+bay)%3!=0:
            for j in range(5):
                if tier==1 and j==4 and bay==1:continue
                bag(-.548+j*.269,R(-.07,-.038),z+.023,.194,.119,.262 if tier==2 else .227,(tier+bay)%3)
        else:
            for j in range(4):
                bg=(bay+tier)%2
                x=-.48+j*.316
                carton(x,-.015,z+.023,bg)
    box('Gantry header',(0,.17,1.943),(1.46,.052,.071),oak,.006)
assembly('Wall lettering',(-.99,3.197,0))
text('Patinated wall wordmark','Alderfold',(0,-.018,2.588),.588,green,True)
text('House descriptor','N E I G H B O R H O O D    B A K E H O U S E',(0,-.020,2.232),.069,red)
for x in [-1.58,1.52]:
    wheat(x,-.024,2.36,.39,brass)
    box('Wall wordmark rule',(x,-.018,2.224),(.430,.006,.008),brass,.001)
# Bake shop bench plus working countertop details.
assembly('Beverage bench',(2.80,2.89,0))
box('Bench base',(0,0,.435),(2.82,.561,.84),green,.008)
box('Work surface',(0,-.016,.883),(2.87,.65,.055),stone,.008)
for j in range(4):
    x=-1.041+j*.694
    box('Drawer bank',(x,-.289,.490),(.661,.035,.673),sage,.006)
    box('Framed inset',(x,-.311,.454),(.585,.009,.504),green,.004)
    cyl('Cabinet knob',(x,-.330,.736),.015,.031,brass,(pi/2,0,0),24)
assembly('Espresso brewer',(2.41,2.87,.911))
for x in [-.274,.274]:
    for y in [-.123,.123]:cyl('Adjustable foot',(x,y,.022),.027,.044,rubber)
box('Drip well',(0,0,.076),(.667,.365,.069),steel,.015)
for j in range(14):box('Drain grate',(-.276+j*.042,-.085,.113),(.009,.16,.006),iron,.001)
box('Boiler housing',(0,.081,.266),(.65,.186,.334),green,.035)
box('Group head canopy',(0,-.024,.392),(.681,.354,.106),green,.027)
box('Machine fascia',(0,-.205,.380),(.618,.012,.067),steel,.006)
for x in [-.15,.15]:
    cyl('Group head',(x,-.112,.299),.048,.076,steel)
    line('Portafilter handle',[(x,-.112,.277),(x+.027,-.237,.267)],.015,iron)
    for i in [-1,0,1]:cyl('Dose key',(x+i*.033,-.215,.389),.010,.009,iron,(pi/2,0,0),16)
for i in range(5):
    cx=-.258+i*.126
    turned('Warming cup',(cx,.016,.446),[(0,.027),(.005,.03),(.058,.043),(.064,.043),(.064,.038),(.012,.024)],cream)
assembly('Daily bake menu',(2.75,3.181,0))
box('Oak menu frame',(0,-.02,2.23),(1.77,.075,1.23),oak,.014)
box('Menu enamel field',(0,-.064,2.23),(1.701,.025,1.158),green,.009)
text('Menu kicker','A L D E R F O L D     /     B A K E R Y',(0,-.08,2.69),.035,paper)
text('Menu title','From the oven',(0,-.08,2.51),.159,cream,True)
for i,(word,price) in enumerate([('Country batard','7.50'),('Malted rye','6.80'),('Butter croissant','3.80'),('Cinnamon coil','4.20')]):
    z=2.288-i*.139
    box('Fine menu rule',(0,-.08,z+.079),(1.395,.001,.0024),brass,0)
    text('Menu loaf',word,(-.67,-.082,z),.066,paper,True,'LEFT')
    text('Menu price',price,(.67,-.082,z),.050,paper,False,'RIGHT')
text('Menu footer','S M A L L   B A T C H E S     •     D A I L Y',(0,-.08,1.749),.028,paper)

group('05   /   Mobile bakery rack')
assembly('Sheet pan trolley',(-3.74,1.83,0),-.14)
for x in [-.32,.32]:
    for y in [-.231,.231]:
        cyl('Caster tread',(x,y,.062),.060,.041,rubber,(0,pi/2,0))
        cyl('Wheel hub',(x+.002,y,.062),.029,.046,steel,(0,pi/2,0))
        for d in [-.027,.027]:box('Caster fork',(x+d,y,.091),(.009,.038,.071),steel)
        cyl('Swivel bearing',(x,y,.142),.035,.029,steel)
        box('Rack stanchion',(x,y,1.004),(.030,.030,1.70),steel,.004)
for z in [.169,1.836]:
    for y in [-.231,.231]:box('Cross member',(0,y,z),(.67,.027,.033),steel)
for i in range(13):
    z=.274+i*.118
    for x in [-.30,.30]:
        box('Angle runner',(x,0,z),(.053,.483,.014),steel,.002)
    if i in [0,1,2,4,7,10,12]:
        box('Sheet pan base',(0,-.006,z+.014),(.593,.445,.014),steel,.006)
        for y in [-.222,.21]:box('Rolled pan lip',(0,y,z+.032),(.590,.012,.031),steel,.004)
        for x in [-.291,.291]:box('Pan side lip',(x,-.006,z+.032),(.012,.438,.031),steel,.003)
        if i in [7,10,12]:
            for col in range(2):
                for row in range(2):bread('Butter croissant',(-.143+col*.275,-.103+row*.20,z+.021),R(-.14,.14))
line('Trolley push handle',[(.32,-.23,1.38),(.403,-.23,1.38),(.403,.23,1.38),(.32,.23,1.38)],.015,steel)
group('06   /   Window seating & house details')
def cafe_stool(x,y,yaw):
    assembly('Window stool',(x,y,0),yaw)
    turned('Carved stool seat',(0,0,.657),[(-.022,.147),(-.011,.169),(.009,.172),(.021,.164),(.022,.144),(.016,.123),(.011,.06)],oak,56)
    for j in range(4):
        a=pi*.25+j*pi/2
        line('Splayed leg',[(.158*cos(a),.158*sin(a),.012),(.105*cos(a),.105*sin(a),.641)],.015,green)
        cyl('Stool glide',(.158*cos(a),.158*sin(a),.008),.016,.016,rubber)
    pts=[(.14*cos(t*2*pi/60),.14*sin(t*2*pi/60),.224) for t in range(60)]
    line('Foot ring',pts,.008,brass,True)
assembly('Window breakfast rail',(-4.295,-1.28,0),-pi/2)
box('Elm window bar',(0,0,.935),(2.52,.511,.053),oak,.015)
for x in [-1.03,1.03]:
    box('Counter upright',(x,.155,.458),(.045,.045,.916),green)
    line('Bar knee brace',[(x,.155,.674),(x,-.177,.911)],.015,green)
for i,y in enumerate([-2.11,-1.24,-.44]):cafe_stool(-3.69,y,.14*i)
terracotta=material('Burnished terracotta','B66A46',.42,0,('AA5D40','C68762'),33,bump=.00055)
leafm=[material('Olive foliage '+str(i),c,.55) for i,c in enumerate(['697A47','8A9761','536942','9CA172'])]
def sprig_vase(loc,height):
    assembly('Glazed bud vase and olive branches',loc)
    s=height
    glaze=material('Sage ash glaze '+str(height),'99A89C',.25,0,('758D84','BEC2A9'),19,(1,1,3),.00022)
    profile=[(0,.052),(.008,.057),(.015,.060),(.027,.073),(.050,.086),(.077,.095),(.110,.096),(.139,.087),(.164,.070),(.184,.046),(.203,.034),(.225,.033),(.237,.039),(.241,.041),(.244,.038),(.243,.032),(.238,.029),(.205,.028),(.182,.039),(.143,.074),(.082,.082),(.034,.051)]
    turned('Wheel thrown ash glazed bottle',(0,0,0),[(z*s,r*s) for z,r in profile],glaze,72)
    v=[];f=[];ids=[]
    under=material('Olive silvery underside '+str(height),'A4AA88',.69)
    for j in range(6):
        a=2.40*j+R(-.30,.30);reach=R(.073,.184)*s;rise=R(.25,.46)*s
        def stem(t):
            return Vector((s*.009*cos(a)+reach*cos(a)*t**1.32,reach*sin(a)*t**1.24,s*.205+rise*t-.032*s*t**3))
        line('Curved woody stem',[stem(k/18) for k in range(19)],.0017*s,walnut)
        for k in range(3,13):
            base=stem(k/13)
            for sign in [-1,1]:
                az=a+sign*(1.03+R(-.28,.36))+.37*sin(k*1.3)
                length=R(.042,.080)*s; breadth=R(.006,.011)*s; angle=R(-.22,.85)
                tip=Vector((cos(az),sin(az),angle)).normalized()
                cross=Vector((-sin(az),cos(az),R(-.9,.9))).normalized()
                norm=tip.cross(cross).normalized();start=len(v);tone=random.randrange(4)
                for i in range(13):
                    t=i/12;width=breadth*max(.012,sin(pi*t)**.82)
                    mid=base+tip*(length*t)+norm*(length*(.095*sin(pi*t)-.16*t**3))
                    for div in [-1,-.45,0,.45,1]:
                        v.append(mid+cross*width*div+norm*width*(.31*(1-abs(div))+.25*t*div))
                topcount=65
                v.extend([v[q]-norm*(.00042*s) for q in range(start,start+topcount)])
                for i in range(12):
                    for m in range(4):
                        q=start+i*5+m;face=(q,q+5,q+6,q+1)
                        f.extend([face,tuple(n+topcount for n in reversed(face))]);ids.extend([tone,4])
                    for m in [0,4]:
                        q=start+i*5+m;f.append((q,q+5,q+5+topcount,q+topcount));ids.append(4)
                for i in [0,12]:
                    for m in range(4):
                        q=start+i*5+m;f.append((q,q+1,q+1+topcount,q+topcount));ids.append(4)
    data=mesh('Cupped olive leaves',v,f,leafm[0],True)
    for mat in leafm[1:]+[under]:data.materials.append(mat)
    data.polygons.foreach_set('material_index',ids);obj('Olive sprays',data)
sprig_vase((1.475,.605,.921),.94)
sprig_vase((-4.29,-1.44,.9615),.74)
assembly('Window vinyl on room-side glass',(-4.5858,-1.22,0),pi/2)
text('Window transfer','Alderfold',(0,0,1.875),.152,cream,True)
text('Window transfer hours','B R E A D    /    D A I L Y',(0,0,1.774),.024,cream)
assembly('Entrance mat',(1.83,-3.40,0))
matting=material('Coir brush fibres','90734D',.92,0,('70563D','BA9971'),120,(2,5,2),.005)
box('Bound coir mat',(0,0,.010),(1.37,.71,.020),rubber,.014)
box('Coir field',(0,0,.022),(1.33,.67,.006),matting,.002)
# An original two-ink print of a sunrise over curved strips of grain.
assembly('Framed milling print',(4.51,-.55,0),-pi/2)
box('Gallery frame',(0,0,1.79),(.936,.054,1.305),walnut,.006)
box('Print mount',(0,-.03,1.79),(.891,.006,1.258),paper,.002)
text('Broadside title','The grain issue',(0,-.035,2.226),.091,ink,True)
text('Broadside edition','A L D E R F O L D     •     N o .   0 3',(0,-.035,2.337),.028,red)
cyl('Printed sun',(.075,-.034,1.904),.165,.001,terracotta,(pi/2,0,0),64)
for i in range(12):
    pts=[]
    for j in range(43):
        x=-.341+j*.682/42
        pts.append((x,-.036,1.428+i*.029+(x*.7)**2+.056*sin(x*7+i*.047)))
    line('Field engraving',pts,.0048,ink)
text('Broadside caption','LANDSCAPES OF THE MILL',(0,-.035,1.264),.030,ink,space=1.2)
group('07   /   Street, paving & plane trees')
street_collection=current
asphalt=material('Fine aggregate asphalt','656964',.89,0,('5D625D','8D8D83'),48,bump=.003)
granite=material('Bush hammered kerbstone','BAB8A9',.78,0,('949789','DBD8C9'),97,bump=.0022)
paving=[material('Sandstone paver '+str(i),c,.71,0,(c,'E1DAC7'),30,bump=.0014) for i,c in enumerate(['BEB7A3','C9C4B1','B3AF9F','C4BCAE'])]
soil=material('Exposed soil','574A3A',.94,0,('3E392D','78654C'),34,bump=.005)
facades=[material('Lime render '+str(i),c,.85,0,(c,hi),2,bump=.0017) for i,(c,hi) in enumerate([('DFC7AA','F6E7CC'),('CCAD95','E9CDBA'),('C8CABC','E1E2D5'),('DCC7B6','F9EDDD')])]
trim=material('Painted limestone trim','DDD6C0',.69,0,('C5BFAA','EFE8D8'),28,bump=.0011)
sashes=[material('Street sash '+str(i),c,.39) for i,c in enumerate(['486259','67787B','88594A','4F5D60'])]
zinc=material('Aged gray zinc','949992',.52,.62,('737E79','B7B7A9'),44,bump=.00022)
flax=material('Natural curtain linen','E7DCC5',.88,0,('C9C1AB','F3ECDC'),95,(2,4,1),.0006)
awning_m=[material('Canopy canvas '+str(i),c,.82,0,(c,hi),90,bump=.00045) for i,(c,hi) in enumerate([('E7DFC6','F5EBD2'),('AC7159','D18A6F'),('718A7A','93A998')])]
street_rng=random.Random(9964)
assembly('Street foundation')
box('Road surface',(0,0,-.23),(88,100,.20),asphalt)
for i in range(12):
    box('Faded lane marking',(-10.85,-17.6+i*3.9,-.129),(.078,1.13,.002),trim,.001)
# All walking surfaces finish at -0.010 m, the carriageway at -0.130 m.
def walkway(label,origin,yaw,width,length,pits,drain=False):
    assembly(label,origin,yaw)
    holes=[(px-.62,px+.62,py-.62,py+.62) for px,py in pits]
    rows=[]
    for j in range(math.ceil(width/.69)):
        y0=j*.69;y1=min(width,y0+.69)
        left=-length/2
        while left<length/2-.001:
            right=min(length/2,left+(.615 if left==-length/2 and j%2 else 1.23))
            parts=[(left,right,y0,y1)]
            for ax,bx,ay,by in holes:
                cuts=[]
                for x0,x1,a,b in parts:
                    xl=max(x0,ax);xr=min(x1,bx);yb=max(a,ay);yt=min(b,by)
                    if xl>=xr or yb>=yt:cuts.append((x0,x1,a,b));continue
                    cuts.extend([(x0,xl,a,b),(xr,x1,a,b),(xl,xr,a,yb),(xl,xr,yt,b)])
                parts=cuts
            for a,b,c,d in parts:
                if b-a>.012 and d-c>.012:rows.append((((a+b)/2,(c+d)/2,-.064),(b-a-.006,d-c-.006,.108),street_rng.randrange(4)))
            left=right
    boxes_join('Bedded paving flags',rows,paving,.0024)
    n=math.ceil(length/1.08);step=length/n
    items=[((-length/2+(i+.5)*step,width+.095,-.07),(step-.007,.19,.12),0) for i in range(n)]
    boxes_join('Dressed granite kerbs 120 mm',items,[granite],.007)
    for px,py in pits:
        box('Root pit soil',(px,py,-.092),(1.24,1.24,.07),soil,.002)
        for sign in [-1,1]:
            box('Stone pit surround',(px+sign*.582,py,-.004),(.076,1.24,.096),granite,.006)
            box('Stone pit surround',(px,py+sign*.582,-.004),(1.09,.076,.096),granite,.006)
        # Cast slats stop at the circular opening around the trunk.
        bars=[]
        for i in range(-10,11):
            u=i*.05
            cut=math.sqrt(max(0,.201**2-u*u)) if abs(u)<.201 else 0
            for sign in [-1,1]:
                bars.append(((px+u,py+sign*(.545+cut)/2,-.019),(.021,.545-cut,.029),0))
        boxes_join('Open tree grille',bars,[iron],.0025)
        line('Cast tree collar',[(px+.203*cos(t*pi/48),py+.203*sin(t*pi/48),-.013) for t in range(96)],.009,iron,True)
    # Segmented gutter channel, with a grated inlet cut into the bed.
    gutter=[]
    for i in range(n):
        x=-length/2+(i+.5)*step
        if drain and i==n//2:
            edge=(step-.48)/2
            for sign in [-1,1]:gutter.append(((x+sign*(step-edge)/2,width+.335,-.145),(edge-.006,.286,.039),0))
            box('Storm inlet sump',(x,width+.335,-.127),(.48,.285,.006),iron,.003)
            for k in range(13):box('Inlet grate bar',(x-.216+k*.036,width+.335,-.117),(.015,.268,.014),zinc,.002)
        else:gutter.append(((x,width+.335,-.145),(step-.006,.286,.039),0))
    boxes_join('Gutter setts',gutter,[granite],.004)

walkway('Shop side walk west',(-4.61,3,0),pi/2,3.16,14,[(-2.35,2.37),(4.55,2.37)],True)
walkway('Shop entrance walk',(1.0,-3.99,0),pi,2.96,11.22,[(-1.65,2.18)])
walkway('Opposite western walk',(-16.25,4,0),-pi/2,2.85,44,[(-3.8,2.02),(5.8,2.02),(-12.6,2.02)],True)
walkway('Opposite southern walk',(-1.5,-16.25,0),0,2.85,23,[(-5.2,2.02),(4.8,2.02)])

def window_dressing(x,y,z,w,h,mode):
    if mode==0:
        for i in range(int(h*.72/.060)):
            box('Venetian louvre',(x,y,z+h/2-.044-i*.060),(w-.09,.067,.009),oak,.001,(.32,0,0))
        for dx in [-.32*w,.32*w]:line('Blind ladder cord',[(x+dx,y-.033,z+h/2),(x+dx,y-.033,z-h*.21)],.0029,flax)
    else:
        for hand in [-1,1]:
            v=[];f=[]
            for j in range(11):
                t=j/10
                for i in range(55):
                    u=i/54
                    span=(.26+.19*t+.036*cos(t*2*pi))*w
                    v.append((x+hand*(w*.49-u*span),y+.037*cos(u*pi*14+.43*(1-t))+.019*sin(t*pi),z-h*.48+h*.98*t+.014*cos(u*9*pi)*(1-t)))
                    if i and j:
                        q=len(v)-1;f.append((q-56,q-55,q,q-1))
            obj('Gathered curtain',mesh('Curtain pleats',v,f,flax,True))
def canopy(cx,w,z,idx):
    depth=1.09; n=13
    for stripe in range(n):
        v=[];f=[]
        for j in range(12):
            t=j/11
            for i in range(5):
                u=(stripe+i/4)/n
                v.append((cx+(u-.5)*w,-.087-t*depth,z-.36*t-.052*sin(pi*t)+.006*cos(2*pi*u*n)))
                if i and j:
                    q=len(v)-1;f.append((q-6,q-5,q,q-1))
        face=mesh('Striped duck cloth',v,f,awning_m[(1+idx%2) if stripe%2 else 0],True)
        ob=obj('Sloping canvas panel',face);ob.modifiers.new('Canvas hem thickness','SOLIDIFY').thickness=.004
        v=[];f=[]
        for i in range(15):
            u=i/14;xx=cx+w*((stripe+u)/n-.5)
            v.extend([(xx,-1.177,z-.357),(xx,-1.177,z-.486-.028*sin(pi*u))])
            if i:f.append((2*i-2,2*i,2*i+1,2*i-1))
        obj('Scalloped valance',mesh('Bound canvas hem',v,f,awning_m[(1+idx%2) if stripe%2 else 0]))
    line('Canopy front rail',[(cx-w/2,-1.14,z-.393),(cx+w/2,-1.14,z-.393)],.024,zinc)
    for hand in [-1,1]:
        x=cx+hand*(w/2-.095)
        box('Anchor plate',(x,-.052,z-.68),(.100,.104,.31),iron,.006)
        for zz in [z-.79,z-.57]:cyl('Awning bolt',(x,-.103,zz),.019,.019,zinc,(pi/2,0,0),6)
        line('Triangular steel awning arm',[(x,-.095,z-.75),(x,-1.14,z-.393),(x,-.095,z-.085)],.020,iron)
        line('Canopy knee brace',[(x,-.41,z-.64),(x,-.47,z-.22)],.013,zinc)
def building(loc,yaw,w,idx):
    assembly('Masonry terrace '+str(idx),loc,yaw)
    wall=facades[idx%4];sash=sashes[idx%4];bay=w/3
    # Wall courses and piers surround the openings; their reveals have solid returns.
    def course(z0,z1):
        box('Masonry spandrel',(0,.17,(z0+z1)/2),(w,.34,z1-z0),wall,.004)
    course(2.65,3.62);course(5.38,6.02)
    box('Interior back wall',(0,2.76,3),(w,.20,6.04),facades[(idx+1)%4])
    for z in [.004,3.32,6.03]:box('Floor and ceiling',(0,1.47,z),(w,2.92,.10),trim,.004)
    for hand in [-1,1]:box('End wall',(hand*(w/2-.081),1.53,3.01),(.162,2.72,6.02),wall)
    for j in range(3):
        x=(j-1)*bay
        door=j==idx%3
        for upper in [False,True]:
            w1=bay-(.52 if upper else (.95 if door else .42))
            z0,z1=(3.62,5.38) if upper else ((.045,2.65) if door else (.44,2.65))
            for hand in [-1,1]:
                q=(bay-w1)/2
                box('Solid window jamb',(x+hand*(w1+q)/2,.17,(z0+z1)/2),(q,.34,z1-z0),wall,.003)
            if not upper:box('Raised threshold' if door else 'Masonry apron',(x,.17,z0/2),(bay,.34,z0),trim,.004)
            h=z1-z0;zc=(z1+z0)/2
            for xx in [-w1/2+.033,w1/2-.033]:box('Inset timber jamb',(x+xx,.19,zc),(.066,.08,h),sash,.004)
            for zz in [z0+.032,z1-.033,z1-.34]:box('Inset cross rail',(x,.19,zz),(w1-.132,.08,.064),sash,.003)
            box('Clear street pane',(x,.212,zc),(w1-.131,.007,h-.068),glass,.001)
            if door and not upper:
                box('Door kick panel',(x,.186,.35),(w1-.133,.071,.56),sash,.004)
                line('Entry handle',[(x+w1*.30,.147,.86),(x+w1*.30,.092,.86),(x+w1*.30,.092,1.19),(x+w1*.30,.147,1.19)],.014,brass)
                box('Doorstep',(x,-.113,.024),(w1+.14,.228,.069),granite,.006)
                box('Hall return',(x-.40,.95,1.37),(.097,1.50,2.74),wall)
            else:
                box('Bedded projecting sill',(x,-.017,z0-.018),(w1+.14,.39,.081),trim,.009,(.045,0,0))
                box('Drip throat',(x,-.187,z0-.053),(w1+.108,.033,.025),trim,.003)
                box('Centre sash bar',(x,.173,zc),(.042,.056,h-.1),sash,.002)
                window_dressing(x,.47,zc,w1,h,(j+idx+int(upper))%2)
            box('Lintel',(x,-.028,z1+.081),(w1+.23,.119,.151),trim,.006)
        if not door and (j+idx)%3!=1:canopy(x,bay-.05,2.88,idx)
    for z,h,dep in [(3.20,.14,.20),(3.33,.060,.27),(5.89,.19,.22),(6.04,.080,.30)]:
        box('Stone cornice',(0,-.035,z),(w+.014,dep,h),trim,.009)
    for x in [-w/2+.10,w/2-.10]:
        box('Rendered pilaster',(x,-.051,1.61),(.194,.103,3.22),wall,.004)
        box('Pilaster capital',(x,-.071,3.05),(.279,.158,.136),trim,.006)
        box('Pilaster foot',(x,-.067,.21),(.254,.144,.42),trim,.007)
    x=w/2-.285
    line('Zinc rain leader',[(x,-.14,.085),(x,-.128,.23),(x,-.13,5.62),(x,-.23,5.78),(x,-.23,6.01)],.042,zinc)
    for z in [.52,2.24,4.73]:cyl('Pipe collar',(x,-.13,z),.047,.033,iron)
for j in range(7):building((-16.24,-17.8+j*6.40,0),pi/2,6.39,j)
for j in range(4):building((-9.6+j*6.54,-16.24,0),pi,6.53,j+2)
bark=material('Mottled plane bark','95866D',.89,0,('605746','C0B398'),6,(3,3,.63),.005)
canopy_m=[material('Sunlit plane foliage '+str(i),c,.52,0,(c,hi),49,bump=.00053) for i,(c,hi) in enumerate([('58783D','9EB76A'),('788F48','B3C66C'),('75904C','B0BF71'),('4D703D','8EA55C')])]
def timber(name,nodes):
    rings=[];n=16
    for i,(point,radius) in enumerate(nodes):
        pt=Vector(point);tangent=(Vector(nodes[min(len(nodes)-1,i+1)][0])-Vector(nodes[max(0,i-1)][0])).normalized()
        u=tangent.cross(Vector((0,1,0))).normalized();v=tangent.cross(u)
        rings.append([pt+(u*cos(j*2*pi/n)+v*sin(j*2*pi/n))*radius*(1+.065*sin(j*5+i*.32)) for j in range(n)])
    obj(name,rings_data(name,rings,bark))
def tree(x,y,seed):
    assembly('Street plane tree',(x,y,-.101))
    rng=random.Random(4561+seed)
    timber('Root flare and leader',[((0,0,0),.184),((.022,0,.26),.139),((-.017,.016,1.04),.111),((.062,.024,1.77),.106),((.025,.055,2.25),.085),((-.072,.104,2.83),.044)])
    # Foliage follows the tips of forked shoots, with open air between the limbs.
    verts=[];faces=[];slots=[]
    for limb in range(4):
        az=limb*pi/2+rng.uniform(-.31,.31)+seed*.53
        base=Vector((.048,.027,1.48+.19*limb));d=Vector((cos(az),sin(az),0))
        end=base+d*rng.uniform(.66,1.01)+Vector((0,0,rng.uniform(.91,1.39)))
        elbow=base+d*.33+Vector((.015,-.053,.44))
        timber('Spreading scaffold branch',[(base,.083),(elbow,.073),(end,.045)])
        for side in [-1,1]:
            angle=az+side*rng.uniform(.36,.96);ray=Vector((cos(angle),sin(angle),0))
            tip=end+ray*rng.uniform(.42,.78)+Vector((0,0,rng.uniform(.31,.80)))
            mid=end+ray*.20+Vector((0,0,.27))
            timber('Secondary bough',[(end,.046),(mid,.036),(tip,.022)])
            for j in range(5):
                angle+=2.40
                dest=tip+Vector((.49*cos(angle),.49*sin(angle),rng.uniform(-.31,.49)))
                timber('Leaf bearing shoot',[(tip,.017),((tip+dest)/2+Vector((0,0,.075)),.010),(dest,.004)])
                for _ in range(76):
                    off=Vector((rng.uniform(-.52,.52),rng.uniform(-.48,.48),rng.uniform(-.50,.5)))
                    if off.length>.51:continue
                    c=dest+off;a=rng.random()*2*pi
                    length=rng.uniform(.063,.114);axis=Vector((cos(a),sin(a),rng.uniform(-.73,.82))).normalized()
                    cross=Vector((-sin(a),cos(a),rng.uniform(-.94,.94))).normalized()
                    normal=axis.cross(cross).normalized();k=len(verts)
                    silhouette=[(-.64,0),(-.41,-.39),(-.21,-.34),(.16,-.61),(.26,-.33),(.48,-.31),(.38,-.14),(1,0),(.37,.18),(.48,.33),(.25,.34),(.13,.65),(-.22,.33),(-.43,.39)]
                    col=rng.randrange(4);verts.append(c+normal*length*.14)
                    for a1,b1 in silhouette:
                        verts.append(c+(axis*a1+cross*b1+normal*(-.16*a1*a1+.11*b1))*length)
                    verts.append(c-normal*.003)
                    for i in range(14):
                        ix=k+1+i;iy=k+1+(i+1)%14
                        faces.extend([(k,ix,iy),(k+15,iy,ix)]);slots.extend([col,(col+1)%4])
    data=mesh('Folded lobed canopy',verts,faces,canopy_m[0],True)
    for m in canopy_m[1:]:data.materials.append(m)
    data.polygons.foreach_set('material_index',slots);obj('Merged crown leaves',data)
for i,(x,y) in enumerate([(-6.98,.65),(-6.98,7.55),(2.65,-6.17),(-14.23,7.8),(-14.23,-1.8),(-14.23,16.6),(-6.7,-14.23),(3.3,-14.23)]):tree(x,y,i)
# Low-contrast distant masonry occupies the views along the two streets.
far_m=material('Distant limestone in morning air','C5CEC8',.93)
far_w=material('Distant blue-grey sash','9CAFAF',.79)
for j in range(9):
    assembly('Distant roof line',(-36+j*7.1,32+.4*(j%3),0))
    h=6.4+1.13*(j%4)
    box('Background block',(0,0,h/2),(7.02,3.4,h),far_m)
    for i in range(3):
        for z in [2.0,4.7]:
            box('Distant fenestration',(-2.19+2.19*i,-1.711,z),(1.31,.035,1.52),far_w,.012)
    box('Parapet cap',(0,0,h+.055),(7.09,3.54,.13),trim,.02)

assembly('Street corner paving return')
boxes_join('Corner paving flags',[((-4.61-(i+.5)*.836,-4.0-(j+.5)*.789,-.064),(.829,.782,.108),(i+2*j)%4) for i in range(4) for j in range(4)],paving,.0024)
# Limit atmospheric scattering to the backdrop beyond the modelled block.
haze=bpy.data.materials.new('Distant daylight haze');haze.use_nodes=True
nt=haze.node_tree;nt.nodes.remove(nt.nodes.get('Principled BSDF'))
mist=nt.nodes.new('ShaderNodeVolumeScatter');mist.inputs['Color'].default_value=(.77,.87,.99,1)
mist.inputs['Density'].default_value=.012;mist.inputs['Anisotropy'].default_value=.12
nt.links.new(mist.outputs[0],nt.nodes.get('Material Output').inputs['Volume'])
box('Far street atmosphere',(-6,27,4.7),(61,5.3,9.7),haze,0)
group('08   /   Lighting & photography')
def lamp(name,typ,p,target,power,rgb,size=1):
    d=bpy.data.lights.new(name,typ);d.energy=power;d.color=rgb
    if typ=='AREA':d.shape='DISK';d.size=size;d.specular_factor=0
    if typ=='SUN':d.angle=size
    ob=obj(name,d,p)
    if typ=='AREA':ob.visible_glossy=False;ob.visible_transmission=False
    ob.rotation_euler=(Vector(target)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    return ob
for j,x in enumerate([-2.64,-.56,1.52]):
    assembly('Opaline pendant',(x,.43,0))
    cyl('Ceiling rose',(0,0,3.365),.076,.03,brass)
    cyl('Pendant flex',(0,0,3.104),.005,.516,walnut,seg=12)
    turned('Spun gallery',(0,0,2.819),[(-.042,.053),(-.037,.061),(.016,.036),(.029,.018)],brass)
    turned('Opal schoolhouse shade',(0,0,2.779),[(-.206,.043),(-.194,.087),(-.166,.129),(-.131,.182),(-.111,.194),(-.094,.197),(-.069,.163),(-.039,.100),(-.012,.071),(0,.052)],lightmat,72)
    cyl('Shade finial',(0,0,2.567),.034,.013,brass)
    lamp('Pendant pool','AREA',(0,0,2.558),(0,0,0),23,(1,.83,.63),.3)
parent=None
lamp('Morning sun','SUN',(-8.8,-10,4.64),(0,0,.45),6.0,(1,.87,.71),.012)
lamp('Sky spill • picture glazing','AREA',(-4.28,-.5,2.20),(0,.7,1.12),110,(.79,.94,1),4.2)
lamp('Sky spill • front glazing','AREA',(.33,-3.63,2.46),(.1,1.02,1.14),150,(.88,.94,1),5.3)
lamp('Ceiling bounce','AREA',(1.38,.0,3.18),(.1,1.44,1.0),36,(1,.93,.82),3.6)
# Reflected daylight from the opposite side of the street. Linking limits its direct contribution to outdoors.
bounce=lamp('Reflected morning sky on western terrace','AREA',(-6,-3,9),(-16,4,1.6),2000,(1,.94,.84),5.4)
bounce.light_linking.receiver_collection=street_collection
bounce=lamp('Reflected morning sky on southern terrace','AREA',(-3,-7,8),(1,-16,1.7),1450,(.94,.97,1),6)
bounce.light_linking.receiver_collection=street_collection
world=bpy.data.worlds.new('Open morning sky');world.use_nodes=True
world.node_tree.nodes.get('Background').inputs[0].default_value=(.76,.84,1,1)
world.node_tree.nodes.get('Background').inputs[1].default_value=.58
scene.world=world
def camera(name,p,target,mm,shift=0):
    d=bpy.data.cameras.new(name);ob=obj(name,d,p)
    ob.rotation_euler=(Vector(target)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    d.lens=mm;d.shift_y=shift;d.clip_start=.04
    return ob
cams=[camera('01  |  Morning at Alderfold',(3.28,-3.72,1.65),(-.43,1.16,1.40),24),
      camera('02  |  Service aisle & street',(3.83,2.27,1.94),(-1.44,-.03,1.19),24),
      camera('03  |  The morning bake',(1.03,-1.84,1.48),(.215,.38,.988),53)]
cams[-1].data.dof.use_dof=True
cams[-1].data.dof.focus_distance=2.31
cams[-1].data.dof.aperture_fstop=9.5
scene.camera=cams[0]
scene.render.engine='CYCLES'
scene.cycles.samples=12 if preview else 48
scene.cycles.use_denoising=True
scene.cycles.adaptive_threshold=.027
scene.cycles.max_bounces=7;scene.cycles.transparent_max_bounces=12
scene.cycles.device='CPU'
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.view_settings.exposure=0
scene.render.resolution_x=3840;scene.render.resolution_y=2160
scene.render.resolution_percentage=30 if preview else 100
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'
scene.render.image_settings.color_depth='8'
scene.render.film_transparent=False
scene.unit_settings.system='METRIC'
scene.render.use_stamp=False
bpy.context.preferences.filepaths.save_version=0
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':area.spaces.active.region_3d.view_perspective='CAMERA'
scene.render.filepath='//renders/main.png'
Path('renders').mkdir(exist_ok=True)
print(f'Built {len(scene.objects)} objects, {len(bpy.data.materials)} materials. Device: {scene.cycles.device}',flush=True)
print('Mesh faces (base geometry, per scene object):',sum(len(o.data.polygons) for o in scene.objects if o.type=='MESH'),flush=True)
if not preview:
    bpy.ops.wm.save_as_mainfile(filepath='result.blend',compress=True)
else:
    Path('.preview').mkdir(exist_ok=True)
for cam,name in zip(cams,['main','structure','detail']):
    scene.camera=cam
    scene.render.filepath=str(Path('.preview',name+'.png').resolve()) if preview else '//renders/'+name+'.png'
    print(f'Rendering {name} ...',flush=True)
    bpy.ops.render.render(write_still=True)
print(f'Completed in {time.monotonic()-START:.2f} seconds. Script exit code 0.',flush=True)
