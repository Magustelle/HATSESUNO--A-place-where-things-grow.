"""HATSUSENO III: TUX / computational being. Blender 4.3+ Python, Linux.
Original procedural Tux-inspired sculpture; no model files, image textures or AI.
Run: blender -b -t 9 -P hatsuseno_03.py
Use environment PREVIEW=1 for quick preview.
"""
import bpy, math, random, os
from mathutils import Vector
from math import sin,cos,pi,sqrt
from pathlib import Path
random.seed(404)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='CYCLES'
s.cycles.device='CPU'
s.cycles.samples=12 if os.getenv('PREVIEW') else 48
s.cycles.use_denoising=False
s.cycles.adaptive_threshold=.075
s.cycles.max_bounces=5
s.cycles.glossy_bounces=3
s.render.resolution_x=3000
s.render.resolution_y=2000
s.render.resolution_percentage=35 if os.getenv('PREVIEW') else 100
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.world=bpy.data.worlds.new('Night vacuum')
s.world.use_nodes=True
s.world.node_tree.nodes['Background'].inputs[0].default_value=(0.007,0.013,0.035,1)
s.world.node_tree.nodes['Background'].inputs[1].default_value=.26
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
def material(name,c,metal=.0,rough=.4,emission=None):
    m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
    if emission:p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=emission
    return m
def texture(m,scale,strength,dist):
    n=m.node_tree.nodes; l=m.node_tree.links
    noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=scale;noise.inputs['Detail'].default_value=4;noise.inputs['Roughness'].default_value=.7
    bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=strength;bump.inputs['Distance'].default_value=dist
    l.new(noise.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs['Normal'],n.get('Principled BSDF').inputs['Normal'])
def plate_pattern(m):
    n=m.node_tree.nodes;l=m.node_tree.links
    vor=n.new('ShaderNodeTexVoronoi');vor.feature='DISTANCE_TO_EDGE';vor.inputs['Scale'].default_value=34
    ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.008;ramp.color_ramp.elements[0].color=(.005,.026,.041,1);ramp.color_ramp.elements[1].position=.072;ramp.color_ramp.elements[1].color=(.025,.052,.085,1)
    l.new(vor.outputs['Distance'],ramp.inputs[0]);l.new(ramp.outputs[0],n.get('Principled BSDF').inputs['Base Color'])
    bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.24;bump.inputs['Distance'].default_value=.015;l.new(vor.outputs['Distance'],bump.inputs['Height']);l.new(bump.outputs[0],n.get('Principled BSDF').inputs['Normal'])
shell=material('Graphite microcell shell',(.018,.034,.061),.82,.29);plate_pattern(shell)
ivory=material('Pearlescent ceramic',(.81,.77,.63),.23,.28);texture(ivory,125,.13,.016)
eye=material('Warm porcelain eyes',(.86,.92,.91),.06,.22)
pupil=material('Obsidian optical glass',(.005,.013,.024),.22,.12)
gold=material('Bronze gold',(.83,.32,.064),.75,.24);texture(gold,110,.1,.01)
teal=material('Cyan optical waveguide',(.015,.73,1),.38,.24,2.2)
amber=material('Amber optical waveguide',(1,.40,.06),.4,.23,1.6)
soft=material('Indigo low-energy lines',(.10,.18,.36),.55,.34,.27)
rim=material('Brushed titanium',(.065,.10,.16),.85,.26)
ground=material('Basalt',(.011,.018,.038),.20,.52);texture(ground,38,.12,.035)
def assign(o,m):
    o.data.materials.append(m);return o
def ell(name,loc,sc,m,rot=(0,0,0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=(12 if max(sc)<.05 else 64),ring_count=(8 if max(sc)<.05 else 40),location=loc)
    o=bpy.context.object;o.name=name;o.scale=sc;o.rotation_euler=rot
    for p in o.data.polygons:p.use_smooth=True
    return assign(o,m)
def cylinder(name,loc,r,depth,m,bevel=.05):
    bpy.ops.mesh.primitive_cylinder_add(vertices=128,radius=r,depth=depth,location=loc)
    o=bpy.context.object;o.name=name;assign(o,m)
    if bevel:
        b=o.modifiers.new('Polished edges','BEVEL');b.width=bevel;b.segments=4
        o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
    return o
def curve(name,pts,m,r=.008,closed=False):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.resolution_u=1;c.bevel_depth=r;c.bevel_resolution=2
    sp=c.splines.new('POLY');sp.points.add(len(pts)-1)
    for p,v in zip(sp.points,pts):p.co=(*v,1)
    sp.use_cyclic_u=closed
    o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);assign(o,m);return o
def ring(name,center,rad,m,r=.009,axis='z',n=200):
    pts=[]
    for j in range(n):
        t=2*pi*j/n;x=rad*cos(t);v=rad*sin(t)
        pts.append((center[0]+x,center[1]+(v if axis=='z' else 0),center[2]+(v if axis=='y' else 0)))
    return curve(name,pts,m,r,True)
# Rounded penguin anatomy, original constructed character (front = negative Y)
ell('Body', (0,0,1.67),(1.16,.88,1.39),shell)
ell('Head', (0,-.035,3.00),(.82,.70,.73),shell)
ell('Ivory chest',(0,-.54,1.63),(.86,.46,1.03),ivory)
for side in [-1,1]:
    ell('Flipper', (side*1.03,.055,1.63),(.31,.35,.87),shell,(0,-side*.34,-side*.08))
    ell('Foot',(side*.51,-.44,.37),(.57,.67,.22),gold,(0,0,side*.15))
    for toe in [-1,0,1]:
        ell('Rounded toe',(side*.51+toe*.25,-.86,.34),(.21,.31,.14),gold)
    ell('Eye socket',(side*.275,-.60,3.10),(.27,.19,.34),rim)
    ell('Eye white',(side*.275,-.735,3.10),(.217,.115,.278),eye)
    ell('Lens',(side*.275+.035,-.835,3.10),(.104,.07,.153),pupil)
    ell('Optical catchlight',(side*.275+.008,-.901,3.16),(.027,.014,.037),eye)
# beak, layered sculpted form
ell('Lower beak',(0,-.77,2.795),(.245,.31,.105),gold)
ell('Upper beak',(0,-.79,2.855),(.335,.34,.14),gold)
# thin seam
curve('Beak seam',[(.32*cos(t),-.79-.33*sin(t),2.81) for t in [pi*i/80 for i in range(81)]],pupil,.012)
# 3D curves conform to the ellipsoid, avoiding face and chest
def bodypos(u,v,k=1.012):
    return (1.16*k*sin(u)*cos(v),.88*k*sin(u)*sin(v),1.67+1.39*k*cos(u))
def headpos(u,v,k=1.015):
    return (.82*k*sin(u)*cos(v),-.035+.70*k*sin(u)*sin(v),3+.73*k*cos(u))
for k in range(28):
    v0=2*pi*k/28
    pts=[]
    for i in range(111):
        u=.47+2.19*i/110;v=v0+.17*sin(3*u+k*.41)+.24*u
        p=bodypos(u,v)
        if p[1]<-.31 and abs(p[0])<.79:
            if len(pts)>5:curve('Interrupted body meridian',pts,teal if k%4==0 else soft,.007 if k%4 else .011)
            pts=[]
        else:pts.append(p)
    if len(pts)>5:curve('Body meridian',pts,amber if k%7==0 else soft,.008)
for k in range(12):
    u=.58+k*.168
    for v0,v1 in [(-.28,3.41),(3.64,4.0),(5.38,6.0)]:
        pts=[bodypos(u,v0+(v1-v0)*i/110) for i in range(111)]
        curve('Body latitude',pts,teal if k%4==0 else soft,.006)
for k in range(16):
    v0=k*2*pi/16
    pts=[headpos(.17+i*1.15/85,v0+.49*sin(i/85*pi)) for i in range(86)]
    curve('Cranial waveguide',pts,amber if k%4==0 else teal if k%4==1 else soft,.007)
# Chest inlaid golden-ratio spiral, mapped to front of ceramic ellipsoid.
def chest(x,z):
    w=1-(x/.86)**2-((z-1.63)/1.03)**2
    return (x,-.54-.46*sqrt(max(.0001,w))-.009,z)
for k in range(4):
    pts=[]
    for i in range(240):
        t=i/239*5.4*pi; rr=.018*math.exp(.19*t)
        x=rr*cos(t+k*pi/2);z=1.65+1.15*rr*sin(t+k*pi/2)
        if (x/.86)**2+((z-1.63)/1.03)**2<.76:pts.append(chest(x,z))
    curve('Ceramic logarithmic spiral',pts,amber if k%2==0 else rim,.009)
# chest concentric rings and golden-angle points
for r in [.10,.29,.51,.69]:
    curve('Chest engraved orbit',[chest(r*cos(t),1.63+1.12*r*sin(t)) for t in [2*pi*i/160 for i in range(160)]],rim,.005,True)
for i in range(120):
    r=.65*sqrt((i+.5)/120);t=i*pi*(3-sqrt(5)); x=r*cos(t);z=1.63+1.12*r*sin(t)
    ell('Phyllotactic inlay',chest(x,z),(.012,.009,.012),teal if i%9==0 else gold)
# engraved platform with scale marks and illuminated rings
cylinder('Main pedestal',(0,0,.09),1.93,.22,rim,.066)
cylinder('Top obsidian disc',(0,0,.205),1.83,.06,ground,.028)
for r in [1.40,1.62,1.77]:ring('Pedestal optical circle',(0,0,.245),r,teal if r==1.77 else soft,.008)
for i in range(120):
    t=2*pi*i/120;r=1.69 if i%5 else 1.64
    curve('Pedestal ticks',[(r*cos(t),r*sin(t),.244),(1.74*cos(t),1.74*sin(t),.244)],amber if i%5==0 else soft,.007)
# celestial orrery behind subject: rings in XZ plane, physically modeled and subtly emissive.
for r in [2.10,2.18,2.47,2.76,3.25]:
    ring('Celestial coordinate orbit',(0,1.55,2.14),r,amber if r==2.18 else soft,.011 if r==2.18 else .006,axis='y')
for i in range(144):
    t=2*pi*i/144;r=2.77;h=.07 if i%6==0 else .024
    curve('Angular subdivisions',[(r*cos(t),1.55,2.14+r*sin(t)),((r+h)*cos(t),1.55,2.14+(r+h)*sin(t))],amber if i%6==0 else soft,.006)
for k in range(3):
    pts=[]
    for i in range(420):
        t=2*pi*i/420;a=2.65+.22*cos(t*3+k*2*pi/3)
        pts.append((a*cos(t),1.1+.48*sin(t*2+k),2.15+a*sin(t)))
    curve('Three-dimensional orbital knot',pts,teal if k==0 else soft,.009,True)
# distant sparse stars as points, no textures.
for i in range(170):
    x=random.uniform(-6.6,6.6); z=random.uniform(.5,7.1)
    r=random.uniform(.009,.024)
    ell('Distant photon',(x,3.4+random.random(),z),(r,r,r),teal if i%12==0 else soft)
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.055));assign(bpy.context.object,ground)
# Lighting / orthographic editorial portrait
def area(name,loc,target,power,color,size):
    bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.name=name;o.data.energy=power;o.data.color=color;o.data.shape='DISK';o.data.size=size;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
area('Large warm key',(-4,-6,7),(0,0,2),1000,(1,.78,.54),4.5)
area('Ice blue rim',(3,2,6),(0,0,2),1500,(.15,.55,1),3.5)
area('Amber edge',(-4,3,4),(0,0,2),1000,(1,.35,.12),3)
area('Soft front fill',(3,-6,3.8),(0,0,2),540,(.45,.66,1),4)
area('Top halo',(0,0,7),(0,0,1.5),550,(.52,.65,1),3.5)
bpy.ops.object.camera_add(location=(3.1,-12,4.45));cam=bpy.context.object;cam.rotation_euler=(Vector((0,0,2.05))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=8.9;s.camera=cam
# compositor optical diffusion
s.use_nodes=True;n=s.node_tree.nodes;l=s.node_tree.links;n.clear()
rl=n.new('CompositorNodeRLayers');gl=n.new('CompositorNodeGlare');gl.glare_type='FOG_GLOW';gl.quality='HIGH';gl.threshold=1.1;gl.size=8;gl.mix=-.7
co=n.new('CompositorNodeComposite');l.new(rl.outputs['Image'],gl.inputs['Image']);l.new(gl.outputs['Image'],co.inputs['Image'])
s.render.filepath=str(Path(__file__).with_name('tux_preview.png' if os.getenv('PREVIEW') else 'hatsuseno_03_tux.png'))
if not os.getenv('PREVIEW'):
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(__file__).with_name('hatsuseno_03_tux.blend')),compress=True)
bpy.ops.render.render(write_still=True)
