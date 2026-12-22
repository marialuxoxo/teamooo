import bpy, math, sys
from mathutils import Vector
argv=sys.argv[sys.argv.index('--')+1:]
OUT=argv[0]; MODE=argv[1]; SAMPLES=int(argv[2]); RES=int(argv[3]); FRAME=int(argv[4]) if len(argv)>4 else 1
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def lin(h):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in (0,2,4)];return tuple([x/12.92 if x<=0.04045 else ((x+0.055)/1.055)**2.4 for x in c])+(1,)
# ---------- body: ellipsoids fused into ONE mesh (remesh + smooth) ----------
PARTS={'belly':((0,0,0.6),(0.62,0.55,0.55),0),'head':((0,0,1.32),(0.8,0.65,0.62),0),'muzzle':((0,-0.42,1.08),(0.42,0.3,0.25),0),
 'tuft':((0,-0.05,1.95),(0.1,0.08,0.09),0),'tail':((0.3,0.52,0.5),(0.07,0.07,0.07),0)}
for s_ in(-1,1):
    PARTS[f'ear{s_}']=((s_*0.82,0,1.5),(0.28,0.08,0.13),s_*22)
    PARTS[f'horn{s_}']=((s_*0.33,0.02,1.9),(0.07,0.07,0.13),s_*-25)
    PARTS[f'arm{s_}']=((s_*0.63,-0.2,0.55),(0.15,0.15,0.3),s_*-25)
    PARTS[f'foot{s_}']=((s_*0.3,-0.2,0.14),(0.2,0.27,0.14),0)
E={k:[Vector(v[0]),v[1],v[2]] for k,v in PARTS.items()}
def build():
    objs=[]
    for k,(c,r,ry) in E.items():
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,location=c,rotation=(0,math.radians(ry),0));o=bpy.context.object;o.scale=r;objs.append(o)
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0];bpy.ops.object.transform_apply(location=False,rotation=True,scale=True);bpy.ops.object.join()
    o=bpy.context.object;o.name='cow'
    sc.cursor.location=(0,0,0);bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    r=o.modifiers.new('r','REMESH');r.mode='VOXEL';r.voxel_size=0.012
    sm=o.modifiers.new('s','SMOOTH');sm.factor=0.6;sm.iterations=14
    cs=o.modifiers.new('c','CORRECTIVE_SMOOTH');cs.iterations=6
    bpy.ops.object.shade_smooth();return o
# ---------- material: colors painted by position (no seams) ----------
m=bpy.data.materials.new('skin');m.use_nodes=True;nt=m.node_tree;N=nt.nodes;L=nt.links;B=N['Principled BSDF']
B.inputs['Roughness'].default_value=0.42;B.inputs['Subsurface Weight'].default_value=0.25;B.inputs['Subsurface Radius'].default_value=(1,.5,.35);B.inputs['Subsurface Scale'].default_value=0.06
B.inputs['Coat Weight'].default_value=0.15;B.inputs['Coat Roughness'].default_value=0.3
geo0=N.new('ShaderNodeTexCoord')
class _G: pass
geo=_G();geo.outputs={'Position':geo0.outputs['Object']}
cur=N.new('ShaderNodeRGB');cur.outputs[0].default_value=lin('#fffaf1');cur=cur.outputs[0]
def sep():
    s=N.new('ShaderNodeSeparateXYZ');L.new(geo.outputs['Position'],s.inputs[0]);return s
def dist(c):
    d=N.new('ShaderNodeVectorMath');d.operation='DISTANCE';L.new(geo.outputs['Position'],d.inputs[0]);d.inputs[1].default_value=c;return d.outputs['Value']
def ramp(val,a,b):  # 1 when val<=a, 0 when val>=b (smooth)
    r=N.new('ShaderNodeMapRange');r.interpolation_type='SMOOTHSTEP';r.inputs['From Min'].default_value=a;r.inputs['From Max'].default_value=b;r.inputs['To Min'].default_value=1;r.inputs['To Max'].default_value=0;L.new(val,r.inputs['Value']);return r.outputs['Result']
def mul(a,b):
    x=N.new('ShaderNodeMath');x.operation='MULTIPLY';L.new(a,x.inputs[0])
    if isinstance(b,float):x.inputs[1].default_value=b
    else:L.new(b,x.inputs[1])
    return x.outputs[0]
def layer(mask,col):
    global cur
    x=N.new('ShaderNodeMix');x.data_type='RGBA';L.new(mask,x.inputs['Factor']);L.new(cur,x.inputs[6]);x.inputs[7].default_value=lin(col);cur=x.outputs[2]
S=sep()
# apricot patches
layer(ramp(dist((0.62,-0.18,1.72)),0.36,0.38),'#f5a04a')
layer(ramp(dist((-0.95,-0.15,0.95)),0.24,0.26),'#f5a04a')
layer(ramp(dist((0.55,0.25,0.4)),0.3,0.32),'#f5a04a')
layer(ramp(dist((0.02,-0.08,2.05)),0.17,0.2),'#f5a04a')     # tuft
layer(ramp(dist((0.3,0.55,0.55)),0.12,0.14),'#f5a04a')       # tail tip
# horns cream
for s in(-1,1): layer(ramp(dist((s*0.36,0.02,2.02)),0.13,0.15),'#f3dcae')
# inner ears pink
for s in(-1,1): layer(mul(ramp(dist((s*0.9,-0.1,1.47)),0.12,0.15),ramp(S.outputs['Y'],-0.03,0.0)),'#f4a796')
# muzzle pink (front lower face)
mz=mul(mul(ramp(dist((0,-0.62,1.06)),0.34,0.37),ramp(S.outputs['Y'],-0.5,-0.44)),ramp(mul(S.outputs['Z'],-1.0),-0.9,-0.86));layer(mz,'#f7bba9')
# blush
for s in(-1,1): layer(mul(ramp(dist((s*0.5,-0.5,1.17)),0.05,0.14),0.85),'#f39282')
# petrol collar band painted on the neck
xy=N.new('ShaderNodeVectorMath');xy.operation='MULTIPLY';L.new(geo.outputs['Position'],xy.inputs[0]);xy.inputs[1].default_value=(1,1.15,0)
ln=N.new('ShaderNodeVectorMath');ln.operation='LENGTH';L.new(xy.outputs[0],ln.inputs[0])
layer(mul(mul(ramp(S.outputs['Z'],1.0,1.02),ramp(mul(S.outputs['Z'],-1.0),-0.9,-0.88)),ramp(ln.outputs['Value'],0.7,0.73)),'#2a86a8')
# hooves (bottom of feet and arm tips)
layer(ramp(S.outputs['Z'],0.07,0.1),'#7a5641')
for s in(-1,1): layer(ramp(dist((s*0.3,-0.47,0.1)),0.13,0.145),'#7a5641')
layer(ramp(dist((-0.2,-0.52,0.5)),0.15,0.165),'#f5a04a')
def edist(c,k):
    sb=N.new('ShaderNodeVectorMath');sb.operation='SUBTRACT';L.new(geo.outputs['Position'],sb.inputs[0]);sb.inputs[1].default_value=c
    mm=N.new('ShaderNodeVectorMath');mm.operation='MULTIPLY';L.new(sb.outputs[0],mm.inputs[0]);mm.inputs[1].default_value=k
    ln=N.new('ShaderNodeVectorMath');ln.operation='LENGTH';L.new(mm.outputs[0],ln.inputs[0]);return ln.outputs['Value']
for s in(-1,1):
    layer(mul(ramp(edist((s*0.135,-0.7,1.1),(1.25,1,0.85)),0.02,0.06),0.55),'#e8958a')   # soft halo
    layer(ramp(edist((s*0.135,-0.7,1.1),(1.25,1,0.85)),0.034,0.044),'#c9726a')          # nostril

HOOFN={}
for s in(-1,1):
    d=N.new('ShaderNodeVectorMath');d.operation='DISTANCE';L.new(geo.outputs['Position'],d.inputs[0]);d.inputs[1].default_value=(s*0.775,-0.22,0.235);HOOFN[s]=d
    layer(ramp(d.outputs['Value'],0.165,0.18),'#7a5641')
L.new(cur,B.inputs['Base Color'])

# ---------- face details ----------
def mat(col,rough,metal=0,coat=0,emit=0):
    mm=bpy.data.materials.new(col);mm.use_nodes=True;b=mm.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=lin(col);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;b.inputs['Coat Weight'].default_value=coat
    if emit:b.inputs['Emission Color'].default_value=lin(col);b.inputs['Emission Strength'].default_value=emit
    return mm
EYE=mat('#2b1d15',0.12,0,1);WHT=mat('#ffffff',0.3,0,0,3);LINE=mat('#5b4433',0.5);NOS=mat('#b0685a',0.5)
def sph(n,loc,sc_,mm,parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,location=loc);o=bpy.context.object;o.name=n;o.scale=sc_;o.data.materials.append(mm);bpy.ops.object.shade_smooth();return o
def tube(n,pts,r,mm):
    cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=4;cu.use_fill_caps=True
    sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(pts)-1)
    for bp,p in zip(sp.bezier_points,pts):bp.co=p;bp.handle_left_type=bp.handle_right_type='AUTO'
    o=bpy.data.objects.new(n,cu);sc.collection.objects.link(o);cu.materials.append(mm);return o
FACE=[]
for s in(-1,1):
    e=sph('eye',(s*0.29,-0.58,1.33),(0.1,0.05,0.12),EYE);FACE.append(e)
    FACE.append(sph('hl',(s*0.29+0.035,-0.628,1.38),(0.034,0.012,0.04),WHT))
    FACE.append(sph('hl2',(s*0.29-0.035,-0.622,1.285),(0.012,0.008,0.012),WHT))
# petrol bandana-free accent: small collar with bell under the chin
bell=sph('bell',(0,-0.6,0.8),(0.09,0.075,0.09),mat('#f2bb43',0.25,1))
# ---------- shadow decal ----------
bpy.ops.mesh.primitive_plane_add(size=2,location=(0,-0.05,0.001));pl=bpy.context.object;pl.scale=(0.85,0.55,1)
sm=bpy.data.materials.new('sh');sm.use_nodes=True;t=sm.node_tree;n=t.nodes;l=t.links;n.remove(n['Principled BSDF'])
tc=n.new('ShaderNodeTexCoord');g=n.new('ShaderNodeTexGradient');g.gradient_type='SPHERICAL';l.new(tc.outputs['Object'],g.inputs[0])
pw=n.new('ShaderNodeMath');pw.operation='POWER';pw.inputs[1].default_value=1.8;l.new(g.outputs['Fac'],pw.inputs[0])
mu=n.new('ShaderNodeMath');mu.operation='MULTIPLY';mu.inputs[1].default_value=0.5;l.new(pw.outputs[0],mu.inputs[0])
tr=n.new('ShaderNodeBsdfTransparent');em=n.new('ShaderNodeEmission');em.inputs[0].default_value=lin('#3b2a1e');em.inputs[1].default_value=0
mx=n.new('ShaderNodeMixShader');l.new(mu.outputs[0],mx.inputs[0]);l.new(tr.outputs[0],mx.inputs[1]);l.new(em.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],n['Material Output'].inputs[0])
pl.data.materials.append(sm);pl.visible_shadow=False
# ---------- light / camera ----------
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=lin('#f6f0e6');w.node_tree.nodes['Background'].inputs[1].default_value=0.6
def area(loc,en,size,c='#ffffff'):
    li=bpy.data.lights.new('a','AREA');li.energy=en;li.size=size;li.color=lin(c)[:3];o=bpy.data.objects.new('L',li);sc.collection.objects.link(o);o.location=loc
    o.rotation_euler=(Vector((0,0,1.0))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area((-2,-3.5,5.5),650,3,'#fff1de');area((3.5,-2.5,1.8),140,4,'#e9f2ff');area((0.5,3.5,3.5),380,3)
cam=bpy.data.cameras.new('c');cam.lens=85;co=bpy.data.objects.new('C',cam);sc.collection.objects.link(co);sc.camera=co
co.location=(0.55,-8.2,2.2);co.rotation_euler=(Vector((0,0,1.02))-co.location).to_track_quat('-Z','Y').to_euler()
# ---------- animation (48 frames loop) ----------
base={k:v[0].copy() for k,v in E.items()}
FACEB=[(o,o.location.copy(),o.scale.copy()) for o in FACE]
others=[bell]
OB=[(o,o.location.copy()) for o in others]
WAVE=0.0;RIG={'hop':0,'sq':0}
def pose(f):
    global WAVE
    t=(f-1)/48*2*math.pi
    if MODE=='still': t=0
    RIG['hop']=max(0,math.sin(2*t))*0.06 if MODE!='still' else 0
    RIG['sq']=(math.cos(4*t)*0.025) if MODE!='still' else 0
    up=(0.5-0.5*math.cos(t)) if MODE in('anim','wave') else 0
    if MODE=='wave': up=1
    wig=math.sin(6*t)*12*up if MODE=='anim' else 0
    # right arm rotates around shoulder pivot
    piv=Vector((0.52,-0.2,0.76));c0=Vector((0.63,-0.2,0.55))
    ang=math.radians(-18-115*up+wig)   # roll around Y axis (outward / up)
    from mathutils import Matrix
    M_=Matrix.Rotation(math.radians(25*up),3,'Z')@Matrix.Rotation(-math.radians(100*up-wig),3,'Y')
    E['arm1'][0]=piv+M_@(c0-piv);E['arm1'][2]=-25+100*up-wig
    tip=piv+M_@(Vector((0.775,-0.22,0.235))-piv)
    HOOFN[1].inputs[1].default_value=tuple(tip)
    for s_ in(-1,1):
        E[f'ear{s_}'][2]=s_*(22+6*math.sin(t*2+0.8)) if MODE!='still' else s_*22
    for o,l0,s0 in FACEB:
        if o.name.startswith('eye') or o.name.startswith('hl'):
            bl=1.0
            if MODE=='blink' or (MODE=='anim' and 34<=f<=37): bl=0.22 if MODE=='blink' else [0.5,0.1,0.1,0.5][f-34]
            if o.name.startswith('eye'): o.scale=(s0.x*(1.15 if bl<0.2 else 1),s0.y,s0.z*bl)
            elif bl<0.6: o.scale=(0,0,0)
pose(FRAME)
cow=build();cow.data.materials.append(m)
rig=bpy.data.objects.new('rig',None);sc.collection.objects.link(rig)
for o in [cow,bell]+FACE: o.parent=rig
rig.location.z=RIG['hop'];rig.scale=(1-RIG['sq']*0.6,1-RIG['sq']*0.6,1+RIG['sq'])
pl.scale=(0.85*(1-RIG['hop']),0.55*(1-RIG['hop']),1)
sc.frame_set(FRAME)
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=SAMPLES;sc.cycles.use_denoising=True
sc.render.film_transparent=True;sc.render.resolution_x=RES;sc.render.resolution_y=int(RES*1.08);sc.render.filepath=OUT
sc.view_settings.view_transform='AgX'
try: sc.view_settings.look='AgX - Medium High Contrast'
except Exception as e: print(e)
sc.render.image_settings.color_mode='RGBA'
bpy.ops.render.render(write_still=True);print('DONE')
