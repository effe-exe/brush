"""Spia, a see-through pocket console with a camera eye, in the painted look. python spia.py out [--final] [frame ...]"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "scripts"))
import bpy, bmesh, math, random, paint as P
from mathutils import Vector, noise
P.UNIT = 3.4; N = 48; rnd = random.Random(3); sc = P.start(12, 4, (1080, 1350)); lin = P.lin
def coll(o, parent=None): sc.collection.objects.link(o); o.parent = parent; return o
def empty(n, loc=(0, 0, 0), p=None): o = coll(bpy.data.objects.new(n, None), p); o.location = loc; return o
class NT:
    def __init__(s,name): s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.t.nodes.clear()
    def n(s,typ,**k):
        q=s.t.nodes.new(typ)
        for a,b in k.items(): setattr(q,a,b)
        return q
    def l(s,a,b): s.t.links.new(a,b)
    def put(s,v,sock):
        if v is None: return
        if hasattr(v,'is_output'): s.l(v,sock)
        else: sock.default_value=v
    def math(s,op,a,b=None):
        q=s.n('ShaderNodeMath',operation=op); s.put(a,q.inputs[0]); s.put(b,q.inputs[1]); return q.outputs[0]
    def vm(s,op,a,b=None,scale=None):
        q=s.n('ShaderNodeVectorMath',operation=op); s.put(a,q.inputs[0]); s.put(b,q.inputs[1])
        if scale is not None: s.put(scale,q.inputs[3])
        return q.outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        q=s.n('ShaderNodeMix',data_type='RGBA',blend_type=mode); s.put(f,q.inputs[0]); s.put(a,q.inputs[6]); s.put(b,q.inputs[7]); return q.outputs[2]
def m(n, c, s, kind="plain", l=None, **k): return P.mat(n, c, s, l, kind, **{**dict(stroke=.55, vary=.5, flecks=.5), **k})
M = dict(shell=m("shell", (22, 104, 110), (12, 26, 56), "enamel", (170, 236, 224), glass=.05, stroke=.9, vary=.25, flecks=.2), brass=m("brass", (196, 122, 54), (70, 28, 48), "metal", (255, 230, 166), stroke=.4),
         dark=m("dark", (34, 28, 48), (12, 10, 26), vary=.2, flecks=0.), pcb=m("pcb", (92, 34, 62), (30, 14, 44), stroke=.9, vary=.3, flecks=.1), chip=m("chip", (40, 42, 66), (16, 14, 34), stroke=.4, vary=.3, flecks=.2),
         cop=m("cop", (226, 128, 70), (110, 42, 48), "metal", (255, 236, 186), stroke=.3), cream=m("cream", (214, 190, 156), (90, 52, 80), l=(255, 244, 218), stroke=.6, vary=.3, bend=.7), mag=m("mag", (196, 34, 48), (70, 10, 50), l=(255, 170, 140), stroke=.4, vary=.35, bend=.8),
         cell=m("cell", (44, 92, 128), (20, 22, 62), l=(160, 220, 236), stroke=.4), glow=m("glow", (255, 160, 70), (180, 60, 30), glow=9, stroke=.3), lens=m("lens", (8, 12, 30), (18, 8, 40), "enamel", (120, 200, 255), vary=0., flecks=0.), iris=m("iris", (56, 176, 186), (20, 52, 110), l=(220, 255, 250), glow=.7, stroke=.2), name=m("name", (255, 230, 190), (255, 180, 120), glow=.45, stroke=.2, vary=0., flecks=0.))
# ---------- shapes
def fillet(P,r,n=8,sub=.07):
    out=[];m=len(P); T=[]
    for i in range(m):
        p=Vector(P[i]);a=(Vector(P[i-1])-p).normalized();b=(Vector(P[(i+1)%m])-p).normalized()
        th=a.angle(b)/2; d=r/math.tan(th); c=p+(a+b).normalized()*(r/math.sin(th)); s=p+a*d; e=p+b*d
        a0=math.atan2(*(s-c)[::-1]); a1=math.atan2(*(e-c)[::-1]); da=(a1-a0+math.pi)%(2*math.pi)-math.pi
        T.append([(c.x+r*math.cos(a0+da*k/n),c.y+r*math.sin(a0+da*k/n),math.cos(a0+da*k/n),math.sin(a0+da*k/n)) for k in range(n+1)])
    for i in range(m):
        out+=T[i]; x=T[i][-1]; y=T[(i+1)%m][0]; q=int(math.dist(x[:2],y[:2])/sub)
        out+=[(x[0]+(y[0]-x[0])*k/q,x[1]+(y[1]-x[1])*k/q,x[2],x[3]) for k in range(1,q)]
    return out
def box(w,h,r=.03): return fillet([(w/2,h/2),(-w/2,h/2),(-w/2,-h/2),(w/2,-h/2)],r,5)
def cc(r,n=56): return [(r*math.cos(6.283185*i/n),r*math.sin(6.283185*i/n),math.cos(6.283185*i/n),math.sin(6.283185*i/n)) for i in range(n)]
def solid(name,ol,y0,y1,bev,mat,loc=(0,0,0),parent=None,wob=.006,S=6,caps=True):
    V=[];F=[];n=len(ol)
    prof=[(y0+bev-bev*math.cos(math.pi/2*i/S),bev-bev*math.sin(math.pi/2*i/S)) for i in range(S+1)]+[(y1-bev+bev*math.sin(math.pi/2*i/S),bev-bev*math.cos(math.pi/2*i/S)) for i in range(S+1)]
    for y,ins in prof:
        for x,z,nx,nz in ol:
            p=Vector((x-nx*ins,y,z-nz*ins)); V.append(p+noise.noise_vector((p+Vector(loc))*2.1)*wob)   # nothing is perfectly straight
    k=len(prof)
    for j in range(k-1):
        for i in range(n): F.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    if caps: F+=[tuple(range(n)),tuple((k-1)*n+i for i in range(n))]
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); me.materials.append(M[mat] if isinstance(mat,str) else mat)
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth=len(p.vertices)<5
    o=bpy.data.objects.new(name,me); o.location=loc; return coll(o,parent or root)
def tube(name,pts,r,mat,parent=None,closed=False,jit=.004,taper=False):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=4; s=cu.splines.new('POLY'); s.points.add(len(pts)-1); s.use_cyclic_u=closed
    for i,p in enumerate(pts):
        q=Vector(p)+noise.noise_vector(Vector(p)*3)*jit; s.points[i].co=(*q,1); s.points[i].radius=(.35+.9*math.sin(math.pi*(i+.5)/len(pts))) if taper else 1
    s.use_smooth=True; cu.materials.append(M[mat]); return coll(bpy.data.objects.new(name,cu),parent or root)
def ringpts(r,y,n=56,cx=0,cz=0): return [(cx+r*math.cos(6.283185*i/n),y,cz+r*math.sin(6.283185*i/n)) for i in range(n)]
root=empty('root')
OUT=[(.80,1.40),(-.80,1.40),(-1.04,1.08),(-.92,-.88),(-.60,-1.42),(.60,-1.42),(.92,-.88),(1.04,1.08)]
sh=fillet(OUT,.13)
solid('shell',sh,-.32,.32,.10,'shell')
for y in(-.335,.335): tube(f'trim{y}',[(x-nx*.07,y,z-nz*.07) for x,z,nx,nz in sh],.022,'brass',closed=True)
tube('waist',[(x+nx*.012,0,z+nz*.012) for x,z,nx,nz in sh],.034,'brass',closed=True)
for x,z in((-.80,1.12),(.80,1.12),(-.62,-1.16),(.62,-1.16)): solid('screw',cc(.055,20),-.36,-.30,.02,'brass',(x,0,z)); solid('slot',box(.075,.014,.005),-.366,-.355,.003,'dark',(x,0,z))
# ---------- what you see through the shell
inn=fillet([(x*.86,z*.90) for x,z in OUT],.08); solid('pcb',inn,.02,.06,.015,'pcb')
def trace(pts,m='cop',r=.011): tube('tr',[(x,.005,z) for x,z in pts],r,m,jit=.002)
for i in range(9):
    x=-.62+.155*i; a=rnd.choice([-.12,.12,.2,-.2]); trace([(x,-.10),(x,-.30-.03*i%.2),(x+a,-.48-.03*(i%3)),(x+a,-.95-.05*(i%4))]); solid('pad',cc(.028,16),-.012,.03,.006,'cop',(x+a,0,-.95-.05*(i%4)))
for i in range(6): trace([(.78,1.05-.1*i),(.86,1.0-.1*i),(.80,.3-.06*i)],r=.009)
for x,z,w,h in((-.05,-.62,.34,.26),(.05,-1.05,.42,.18),(-.72,-.18,.16,.2)):
    solid('chip',box(w,h),-.07,.03,.02,'chip',(x,0,z))
    for k in range(int(w/.05)):
        for s in(-1,1): solid('pin',box(.018,.05,.006),-.02,.02,.005,'cop',(x-w/2+.03+.05*k,0,z+s*(h/2+.02)))
for i in range(12): solid('smd',box(.05,.03,.008),-.03,.03,.008,rnd.choice(['cream','cop','cell']),(rnd.uniform(-.55,.6),0,rnd.uniform(-1.2,-.25)))
for i,x in enumerate((-.30,.30)): solid(f'cell{i}',box(.52,.17,.05),.08,.25,.05,'cell',(x,0,-.6))
for i in range(5): tube('coil',ringpts(.10+.012*i,-.04-.012*i,30,.42,-1.02),.010,'cop',closed=True)
for x,z in((-.86,.62),(.86,-.18),(-.5,-1.2)): solid('led',cc(.034,16),-.09,-.02,.03,'glow',(x,0,z))
for i in range(4): tube('wire',[(-.72+.03*i+.05*math.sin(t*.5+i),-.05-.06*math.sin(t*.26),1.25-.12*t) for t in range(13)],.013,['mag','cream','cell','cop'][i],jit=.02)
# ---------- screen
bz=fillet([(.60,.52),(-.60,.52),(-.74,.38),(-.74,-.38),(-.60,-.52),(.60,-.52),(.74,-.38),(.74,.38)],.05)
solid('bezel',bz,-.375,-.05,.04,'dark',(0,0,.62)); tube('bezelring',[(x-nx*.05,-.385,z-nz*.05+.62) for x,z,nx,nz in bz],.026,'brass',closed=True)
nt=NT('screen'); tc=nt.n('ShaderNodeTexCoord'); sx=nt.n('ShaderNodeSeparateXYZ'); nt.l(tc.outputs['Object'],sx.inputs[0]); cu=nt.n('ShaderNodeCombineXYZ')
nt.l(nt.math('ADD',nt.math('DIVIDE',sx.outputs[0],1.16),.5),cu.inputs[0]); nt.l(nt.math('ADD',nt.math('DIVIDE',sx.outputs[2],.80),.5),cu.inputs[1])
ti=nt.n('ShaderNodeTexImage',interpolation='Closest'); ti.image=bpy.data.images.load(os.path.join(HERE,'spia-screen.png')); mp=nt.n('ShaderNodeMapping')   # 12 drawings on one sheet, 4 across and 3 down
mp.inputs['Scale'].default_value=(1/4,1/3,1); nt.l(cu.outputs[0],mp.inputs[0]); nt.l(mp.outputs[0],ti.inputs[0])
for f,d in enumerate([0,0,1,1,1,1,1,2,3,3,3,3,2,2,4,4,2,2,1,1,5,5,5,6,0,0,7,7,7,7,7,8,9,9,9,9,8,10,8,8,8,8,7,7,11,11,11,6]):
    mp.inputs['Location'].default_value=(d%4/4,(2-d//4)/3,0); mp.inputs['Location'].keyframe_insert('default_value',frame=f+1)
for c in P._curves(nt.t):
    for k in c.keyframe_points: k.interpolation='CONSTANT'
p=nt.n('ShaderNodeBsdfPrincipled'); p.inputs['Base Color'].default_value=(.01,.01,.02,1); p.inputs['Roughness'].default_value=.18; nt.l(ti.outputs[0],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=1.25
o=nt.n('ShaderNodeOutputMaterial'); nt.l(p.outputs[0],o.inputs[0])
solid('screen',box(1.16,.80,.05),-.383,-.36,.008,nt.m,(0,0,.62),wob=0)
# ---------- brass wheel, three lozenge keys, speaker, name
wh=empty('wheel',(-.44,-.34,-.42),root)
teeth=[]
for i in range(96):
    a=6.283185*i/96; r=.27+(.022 if (i//4)%2 else 0); teeth.append((r*math.cos(a),r*math.sin(a),math.cos(a),math.sin(a)))
solid('wheel',teeth,-.10,.04,.025,'brass',parent=wh); solid('wheelin',cc(.19),-.125,-.05,.02,'dark',parent=wh); solid('hub',cc(.07,30),-.17,-.05,.03,'brass',parent=wh)
for k in range(3): a=k*2.0944; tube('spoke',[(.06*math.cos(a),-.135,.06*math.sin(a)),(.125*math.cos(a),-.135,.125*math.sin(a)),(.19*math.cos(a),-.13,.19*math.sin(a))],.018,'brass',wh)
keys=[]
for i,(x,z) in enumerate(((.24,-.62),(.47,-.42),(.70,-.22))):
    loz=fillet([(.0,.15),(-.115,0),(0,-.15),(.115,0)],.03); big=fillet([(.0,.19),(-.15,0),(0,-.19),(.15,0)],.04)
    solid('seat',big,-.345,-.22,.02,'brass',(x,0,z)); k=empty(f'key{i}',(x,0,z),root); keys.append(k); solid('key',loz,-.42,-.28,.035,'mag',parent=k)
for i in range(5): solid('hole',box(.035,.19-.02*abs(i-2),.017),-.332,-.30,.006,'dark',(.18+.075*i,0,-1.08))
fc=bpy.data.curves.new('name','FONT'); fc.body='spia'; fc.font=bpy.data.fonts.load(os.path.join(HERE,'..','fonts','GochiHand.ttf')); fc.size=.36; fc.extrude=.006; fc.bevel_depth=.004; fc.materials.append(M['name'])
fo=coll(bpy.data.objects.new('name',fc),root); fo.location=(-.62,-.345,-1.06); fo.rotation_euler=(math.pi/2,-.09,0)
# ---------- the eye: a brass periscope that looks around
solid('collar',cc(.24),-.2,.2,.05,'brass',(-.36,0,1.40)).rotation_euler=(math.pi/2,0,0)
tube('neck',[(-.36,0,1.40+.04*i) for i in range(9)],.12,'dark',jit=0)
for i in range(4): tube('neckring',[(-.36+.125*math.cos(6.283*k/36),.125*math.sin(6.283*k/36),1.50+.055*i) for k in range(36)],.018,'cop',closed=True,jit=0)
eye=empty('eye',(-.36,0,1.98),root)
solid('ball',cc(.341),-.34,.34,.34,'cream',parent=eye,S=16); solid('barrel',cc(.235),-.42,-.12,.03,'brass',parent=eye); solid('barrel2',cc(.19),-.44,-.3,.02,'dark',parent=eye)
solid('iris',cc(.155),-.447,-.40,.01,'iris',parent=eye); solid('pupil',cc(.082),-.475,-.43,.03,'lens',parent=eye); 
for a in range(8): q=a*.7854; tube('blade',[(.09*math.cos(q),-.452,.09*math.sin(q)),(.15*math.cos(q+.5),-.452,.15*math.sin(q+.5))],.006,'dark',eye)
tube('eyeseam',ringpts(.338,.03),.013,'dark',eye,True)
solid('spark',cc(.026,16),-.50,-.47,.012,'name',(-.045,0,.05),eye)
tube('ant',[(.55+.012*i,.05,1.38+.09*i) for i in range(9)],.02,'brass'); solid('antb',cc(.056,24),-.055,.055,.055,'mag',(.655,.05,2.13))
# ---------- strokes, then the same light as the keyboard: one warm side, one cold edge, a small fire inside
for o in list(sc.objects):
    if o.type in {"MESH", "CURVE", "FONT"} and o.name != "screen": P.glue(o)
P.ambient((30, 30, 66), .55); P.lamp("key", (-4.4, -2.6, 3.4), (255, 184, 120), 900, .9, (0, 0, .4)); P.lamp("rim", (3.6, 3.4, 2.8), (96, 190, 230), 1500, 1.0, (0, 0, .5)); P.lamp("back", (-3.6, 3.4, -.4), (150, 80, 150), 320, 1.2, (0, 0, .2))
l = bpy.data.lights.new("inside", "POINT"); l.energy, l.color, l.shadow_soft_size = 60, (1, .56, .24), .1; coll(bpy.data.objects.new("inside", l), root).location = (-.05, -.22, -.82)
P.sky([(.36, (10, 9, 22)), (.50, (28, 18, 34)), (.62, (30, 40, 60)), (.74, (52, 86, 106))], distance=6, at=(0, 0, .4), strength=.8, stroke=1.7, clouds=1.6)
P.particles("ember", (255, 176, 100), ((-2.4, -2.5, -2.4), (2.4, 2, 2.8)), 14, .012, (.03, 0, .3), 1.6, 6, seed=6)
# ---------- motion: 4 s loop
for f in range(1,N+2):
    t=(f-1)/N*2*math.pi
    root.rotation_euler=(.07*math.sin(t+1.1),math.radians(6)+.03*math.sin(t),-math.radians(4)+.50*math.sin(t)); root.keyframe_insert('rotation_euler',frame=f)
    root.location=(0,0,.05*math.sin(t+.6)); root.keyframe_insert('location',frame=f)
    eye.rotation_euler=(.16*math.sin(2*t+.4),0,-.62*math.sin(t+.5)-.05); eye.keyframe_insert('rotation_euler',frame=f)
    wh.rotation_euler=(0,.7*math.sin(t),0); wh.keyframe_insert('rotation_euler',frame=f)
    for i,k in enumerate(keys): k.location.y=.06 if (f-1+i*5)%24<4 else 0; k.keyframe_insert('location',index=1,frame=f)
P.camera((0, -9, .75), look=(0, 0, .42), lens=56); c = sc.camera.data; c.sensor_fit, c.sensor_height = "VERTICAL", 30; c.dof.use_dof, c.dof.focus_distance, c.dof.aperture_fstop = True, 8.65, .5
P.coat(4.8, .5, lens=.5, vignette=.7)
CREDITS = "Made by effe.exe. Free to use and change, also for paid work (CC BY 4.0: say who made it).\nLettering: Gochi Hand, copyright 2011 Juan Pablo del Peral, SIL Open Font License 1.1, https://openfontlicense.org"
if __name__ == "__main__":
    if "--keep" in sys.argv: P.pack(sys.argv[1] + ".blend", CREDITS)
    else: P.render(sys.argv[1], [int(a) for a in sys.argv[2:] if a.isdigit()] or [1], preview="--final" not in sys.argv)
