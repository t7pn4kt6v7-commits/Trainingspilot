# Figuren-Werkstatt: rendert stilisierte Fußballfiguren (eigenes Modell, nur Grundkörper) als freigestellte Bilder.
# Aufruf: python figur.py <ausgabeordner> [pose,pose] [richtungen] [teams] [groesse] [samples]
import bpy, math, sys, os
from mathutils import Vector as V, Matrix as M
out=sys.argv[1]; os.makedirs(out,exist_ok=True)
R=lambda a:math.radians(a)
# Hüfte vor(+)/zurück, Knie Beugung, Hüfte seitlich; Schulter vor/zurück, seitlich, Ellbogen
POSE={
 'steh': dict(lean=2,L=(4,6,5),Rr=(-4,4,5),aL=(8,14,18),aR=(-6,14,18)),
 'lauf': dict(lean=14,L=(52,62,2),Rr=(-28,48,2),aL=(-48,14,82),aR=(46,12,88),up=.05),
 'schuss':dict(lean=-6,L=(-6,14,6),Rr=(48,14,4),aL=(38,48,30),aR=(-42,34,25)),
 'abwehr':dict(lean=20,L=(42,62,16),Rr=(22,52,16),aL=(18,46,36),aR=(18,46,36)),
 'tw':   dict(lean=16,L=(36,56,16),Rr=(36,56,16),aL=(52,44,42),aR=(52,44,42)),
 'jubel':dict(lean=0,L=(3,4,8),Rr=(-3,4,8),aL=(168,22,12),aR=(168,22,12)),
 'trainer':dict(lean=1,L=(2,3,7),Rr=(-2,3,7),aL=(12,16,24),aR=(62,14,62)),
}
TEAM={'b':('1F74C4','FFFFFF','1F74C4'),'r':('D63A2F','FFFFFF','D63A2F'),'y':('F4B51E','20252B','F4B51E'),
      't':('24382E','24382E','24382E'),'w':('EDF1F4','4A565F','EDF1F4')}
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple((x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4) for x in c)+(1,)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def mat(name,h,rough=.6):
    m=bpy.data.materials.new(name); m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=lin(h); b.inputs['Roughness'].default_value=rough
    return m
def link(o): sc.collection.objects.link(o); return o
import bmesh
def cap(bm,a,b,r1,r2,seg=20):
    a,b=V(a),V(b); d=b-a
    for p,r in((a,r1),(b,r2)):
        bmesh.ops.create_uvsphere(bm,u_segments=seg,v_segments=12,radius=r,matrix=M.Translation(p))
    if d.length>1e-4:
        q=d.to_track_quat('Z','Y').to_matrix().to_4x4()
        bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r1,radius2=r2,depth=d.length,matrix=M.Translation((a+b)/2)@q)
def ell(bm,c,r,rot=None):
    m=M.Translation(V(c))@(rot or M.Identity(4))@M.Diagonal((r[0],r[1],r[2],1))
    bmesh.ops.create_uvsphere(bm,u_segments=28,v_segments=18,radius=1,matrix=m)
def part(name,m,fn,vox=.011,sm=6):
    bm=bmesh.new(); fn(bm); me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o=link(bpy.data.objects.new(name,me)); me.materials.append(m)
    if vox:
        r=o.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=vox; r.use_smooth_shade=True
        s=o.modifiers.new('s','SMOOTH'); s.iterations=sm; s.factor=.5
    else:
        for p in me.polygons: p.use_smooth=True
    return o
def build(pose,team,hair):
    P=POSE[pose]; shirt,shorts,socks=TEAM[team]; coach=team=='t'
    ms=mat('shirt',shirt,.7); mh=mat('shorts',shorts,.7); mk=mat('socks',socks,.8); sk=mat('skin','E8B48C',.5)
    mb=mat('boot','15181C',.35); hr=mat('hair',hair,.6); wt=mat('white','FFFFFF',.7); gl=mat('glove','F7F7F7',.6)
    lean=R(P['lean']); hip=V((0,0,.70)); up=V((0,math.sin(lean),math.cos(lean)))
    fwd=V((0,math.cos(lean),-math.sin(lean)))
    chest=hip+up*.36; neck=hip+up*.47; head=hip+up*.67+V((0,.02,0))
    legs=[]
    for sx,(h,k,ab) in((-1,P['L']),(1,P['Rr'])):
        a=hip+V((sx*.085,0,-.02)); h,k,ab=R(h),R(k),R(ab)
        d=V((sx*math.sin(ab),math.sin(h)*math.cos(ab),-math.cos(h)*math.cos(ab)))
        kn=a+d*.32; d2=V((sx*math.sin(ab)*.5,math.sin(h-k),-math.cos(h-k))).normalized(); an=kn+d2*.33
        ft=V((sx*.12,math.cos((h-k)*.9),math.sin((h-k)*.9))).normalized()
        legs.append((sx,a,kn,an,ft))
    arms=[]
    for sx,(f,ab,e) in((-1,P['aL']),(1,P['aR'])):
        s=chest+up*.04+V((sx*.165,0,0)); f,ab,e=R(f),R(ab),R(e)
        d=V((sx*math.sin(ab),math.sin(f)*math.cos(ab),-math.cos(f)*math.cos(ab))); el=s+d*.215
        d2=V((sx*math.sin(ab)*.4,math.sin(f+e),-math.cos(f+e))).normalized(); ha=el+d2*.20
        arms.append((sx,s,el,ha,d2))
    rot=M.Rotation(-lean,4,'X')
    def fshirt(bm):
        ell(bm,hip+up*.31,(.162,.115,.16),rot); ell(bm,hip+up*.21,(.150,.113,.16),rot); ell(bm,hip+up*.09,(.146,.115,.13),rot)
        cap(bm,chest+up*.05+V((-.12,0,0)),chest+up*.05+V((.12,0,0)),.07,.07)
        for sx,s,el,ha,d2 in arms:
            cap(bm,s,el if coach else s.lerp(el,.78),.070,.066 if not coach else .055)
            if coach: cap(bm,el,ha-d2*.03,.055,.048)
    def fshorts(bm):
        ell(bm,hip+up*.0,(.150,.118,.10),rot)
        for sx,a,kn,an,ft in legs:
            if coach: cap(bm,a,kn,.088,.066); cap(bm,kn,an+V((0,0,.02)),.066,.055)
            else: cap(bm,a,a.lerp(kn,.66),.086,.088)
    def fskin(bm):
        cap(bm,chest,head,.05,.05); ell(bm,head,(.124,.132,.142),rot)
        ell(bm,head+fwd*.130-up*.012,(.018,.022,.018))
        for sx in(-1,1): ell(bm,head+V((sx*.124,0,0))-up*.01,(.018,.026,.032))
        for sx,s,el,ha,d2 in arms:
            cap(bm,s,el,.045,.040); cap(bm,el,ha,.040,.032); 
            if team!='y': ell(bm,ha+d2*.025,(.036,.036,.042))
        for sx,a,kn,an,ft in legs: cap(bm,a,kn,.07,.052); cap(bm,kn,kn.lerp(an,.35),.052,.05)
    def fsocks(bm):
        for sx,a,kn,an,ft in legs: cap(bm,kn.lerp(an,.27),kn.lerp(an,.5),.052,.056); cap(bm,kn.lerp(an,.5),an,.056,.042)
    def fboot(bm):
        for sx,a,kn,an,ft in legs: cap(bm,an-ft*.025+V((0,0,-.025)),an+ft*.12+V((0,0,-.03)),.045,.038)
    def fhair(bm):
        ell(bm,head+up*.040-fwd*.022,(.136,.136,.130),rot); ell(bm,head+up*.115+fwd*.060,(.085,.05,.035),rot)
    def feyes(bm):
        for sx in(-1,1): ell(bm,head+fwd*.123+up*.012+V((sx*.042,0,0)),(.013,.012,.018))
    obs=[part('shirt',ms,fshirt,.012,8),part('shorts',mh,fshorts,.011,6),part('skin',sk,fskin,.008,5),part('hair',hr,fhair,.009,3),
         part('boot',mb,fboot,.008,4),part('eyes',mb,feyes,None)]
    if not coach: obs.append(part('socks',mk,fsocks,.008,4))
    if team=='y': obs.append(part('gl',gl,lambda bm:[ell(bm,ha+d2*.035,(.052,.045,.062)) for sx,s,el,ha,d2 in arms],.009,3))
    if coach: # Klemmbrett
        def brd(bm): 
            sx,s,el,ha,d2=arms[1]; bmesh.ops.create_cube(bm,size=1,matrix=M.Translation(ha+V((-.05,.05,.03)))@M.Rotation(R(-55),4,'X')@M.Diagonal((.17,.23,.012,1)))
        obs.append(part('brd',wt,brd,None))
    if not coach and team!='w': # Rückennummer-Streifen: helle Seitenbahn als Kragen
        obs.append(part('kr',wt,lambda bm:cap(bm,neck-up*.01,neck+up*.02,.066,.058),None))
    root=link(bpy.data.objects.new('root',None))
    zmin=min((an.z-.075+min(0,ft.z*.12)) for _,_,_,an,ft in legs)-P.get('up',0)
    for o in obs: o.parent=root; o.location.z=-zmin
    return root,obs
# Licht und Kamera
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.80,.90,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.75
sun=bpy.data.lights.new('s','SUN'); sun.energy=3.6; sun.angle=.25; sun.color=(1,.96,.88); so=link(bpy.data.objects.new('s',sun)); so.rotation_euler=(R(42),R(-18),0)
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; co=link(bpy.data.objects.new('c',cam)); sc.camera=co
EL=R(24); SPAN=2.0; cz=.72
cam.ortho_scale=SPAN; tgt=V((0,0,cz)); co.location=tgt+V((0,-6*math.cos(EL),6*math.sin(EL))); co.rotation_euler=(math.pi/2-EL,0,0)
size=int(sys.argv[5]) if len(sys.argv)>5 else 256
sc.render.engine='CYCLES'; sc.cycles.samples=int(sys.argv[6]) if len(sys.argv)>6 else 24; sc.cycles.use_denoising=True
sc.render.film_transparent=True; sc.render.resolution_x=sc.render.resolution_y=size; sc.view_settings.view_transform='Standard'
sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'
poses=sys.argv[2].split(',') if len(sys.argv)>2 and sys.argv[2] else list(POSE)
dirs=[int(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else [0,45,90,135,180,225,270,315]
teams=sys.argv[4].split(',') if len(sys.argv)>4 else ['b','r']
HAIR={'b':'4A2F1C','r':'2A1D16','y':'6B4423','t':'5A5550','w':'8A5A2B'}
for t in teams:
  for p in poses:
    root,obs=build(p,t,HAIR[t])
    for d in dirs: # d: Blickrichtung, 0 = nach rechts, 90 = nach hinten (weg von der Kamera)
        root.rotation_euler=(0,0,R(d-90)); sc.render.filepath=f'{out}/{t}-{p}-{d}.png'; bpy.ops.render.render(write_still=True)
    for o in obs+[root]: bpy.data.objects.remove(o)
