# Realistische Spielerfiguren: MPFB (MakeHuman, CC0) + eigenes Trikot, aus dem Körper abgeleitet. Freigestellte Bilder.
import sys,os,math,bpy,json
from mathutils import Vector as V, Matrix as M, noise
sys.path.insert(0,'/tmp/werk'); from mpfbstart import start
IT='/tmp/mh/sim/characters/visuals/make_human/items/'
R=math.radians
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple((x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4) for x in c)+(1,)
def mat(n,h,rough=.7,sheen=0,bump=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=lin(h); b.inputs['Roughness'].default_value=rough
    if 'Sheen Weight' in b.inputs: b.inputs['Sheen Weight'].default_value=sheen
    return m
TEAM={ # Trikot, Akzent, Hose, Stutzen, Haarfarbe
 'b':('1B62C4','FFFFFF','F4F6F8','1B62C4'),'r':('D32F2A','FFFFFF','F4F6F8','D32F2A'),
 'w':('F1F3F5','5B6770','5B6770','F1F3F5'),'y':('F2B21A','1A1D21','1A1D21','F2B21A'),'t':('1F3A2C','F2B134','20262B','20262B')}
G=None
def setup(size,samples,el=30,span=2.3):
    global G; G=start(); sc=bpy.context.scene
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(.82,.91,1,1); bg.inputs[1].default_value=.62
    def sun(e,rx,rz,a,c):
        l=bpy.data.lights.new('s','SUN'); l.energy=e; l.angle=a; l.color=c; o=bpy.data.objects.new('s',l); sc.collection.objects.link(o); o.rotation_euler=(R(rx),0,R(rz)); return o
    sun(2.9,40,0,.12,(1,.96,.88)); s2=sun(.7,-60,0,.5,(1,1,1)); s2.data.use_shadow=False
    c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=span; o=bpy.data.objects.new('c',c); sc.collection.objects.link(o); sc.camera=o
    e=R(el); t=V((0,0,.72)); o.location=t+V((0,-8*math.cos(e),8*math.sin(e))); o.rotation_euler=(math.pi/2-e,0,0)
    bpy.ops.mesh.primitive_plane_add(size=8); p=bpy.context.object; p.is_shadow_catcher=True; p.name='boden'
    r=sc.render; r.engine='CYCLES'; sc.cycles.samples=samples; sc.cycles.use_denoising=True; r.film_transparent=True; r.resolution_x=r.resolution_y=size
    sc.cycles.max_bounces=4; sc.view_settings.view_transform='Standard'; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGBA'; r.use_persistent_data=True
def person(team,girl=False,age=.27,skin='D9A27E',hair='short02',haircol=None,height=1.5):
    hs=G('humanservice','HumanService'); ts=G('targetservice','TargetService'); coach=team=='t'
    md=ts.get_default_macro_info_dict(); md.update(gender=0. if girl else 1.,age=.62 if coach else age,muscle=.62,weight=.45,height=.55,proportions=.75); md['race']={'asian':0,'caucasian':1,'african':0}
    h=hs.create_human(macro_detail_dict=md,mask_helpers=True); rig=hs.add_builtin_rig(h,'game_engine')
    objs=[]
    hr=hs.add_mhclo_asset(IT+f'hair/{hair}/{hair}.mhclo',h,asset_type='Hair',subdiv_levels=0,material_type='MAKESKIN')
    sh=hs.add_mhclo_asset(IT+'clothes/shoes05/shoes05.mhclo',h,subdiv_levels=0,material_type='MAKESKIN')
    ey=hs.add_mhclo_asset('/tmp/mh/sim/characters/visuals/make_human/items/eyes/high_poly_eye/high_poly_eyes.mhclo',h,asset_type='Eyes',subdiv_levels=0,material_type='MAKESKIN')
    eb=hs.add_mhclo_asset(IT+'eyebrows/eyebrow001/eyebrow001.mhclo',h,asset_type='Eyebrows',subdiv_levels=0,material_type='MAKESKIN')
    # Grundform einfrieren
    dg=bpy.context.evaluated_depsgraph_get()
    if h.data.shape_keys:
        bpy.context.view_layer.objects.active=h
        h.shape_key_add(name='mix',from_mix=True); co=[v.co.copy() for v in h.data.shape_keys.key_blocks['mix'].data]
        h.shape_key_clear(); 
        for v,c in zip(h.data.vertices,co): v.co=c
    me=h.data; gn={g.index:g.name for g in h.vertex_groups}
    B={b.name:(b.head_local.copy(),b.tail_local.copy()) for b in rig.data.bones}
    tights={i for i,v in enumerate(me.vertices) if any(gn[g.group]=='helper-tights' and g.weight>.5 for g in v.groups)}
    def dom(v): 
        d={}; 
        for g in v.groups:
            n=gn[g.group]
            if n in B: d[n]=d.get(n,0)+g.weight
        return d
    DW={i:dom(me.vertices[i]) for i in tights}
    def along(p,b): a,c=B[b]; d=c-a; return (p-a).dot(d)/d.length_squared
    hipz=(B['thigh_l'][0].z); kneez=B['calf_l'][0].z; ankz=B['foot_l'][0].z; waist=hipz+(B['neck_01'][0].z-hipz)*.16
    def isarm(d): return sum(w for n,w in d.items() if n.startswith(('upperarm','lowerarm','hand')))
    def cloth(name,pick,m,off,flare=None,sm=8,thick=.006,fold=0):
        keep=[p for p in me.polygons if all(i in tights and pick(me.vertices[i].co,DW[i]) for i in p.vertices)]
        idx=sorted({i for p in keep for i in p.vertices}); mp={i:k for k,i in enumerate(idx)}
        nm=bpy.data.meshes.new(name); cos=[]
        for i in idx:
            v=me.vertices[i]; o=off(v.co,DW[i]) if callable(off) else off; c=v.co+v.normal*o
            if flare: c=flare(c,DW[i])
            if fold: c=c+v.normal*fold*noise.noise(V((c.x*9,c.y*9,c.z*5)))
            cos.append(c)
        nm.from_pydata(cos,[],[[mp[i] for i in p.vertices] for p in keep]); nm.update()
        ob=bpy.data.objects.new(name,nm); bpy.context.scene.collection.objects.link(ob); nm.materials.append(m)
        for p in nm.polygons: p.use_smooth=True
        for i in idx:
            for n,w in DW[i].items(): (ob.vertex_groups.get(n) or ob.vertex_groups.new(name=n)).add([mp[i]],w,'REPLACE')
        ob.parent=rig
        s=ob.modifiers.new('sm','SMOOTH'); s.iterations=sm; s.factor=.5
        a=ob.modifiers.new('a','ARMATURE'); a.object=rig
        c=ob.modifiers.new('cs','CORRECTIVE_SMOOTH'); c.iterations=6; c.rest_source='ORCO'
        so=ob.modifiers.new('so','SOLIDIFY'); so.thickness=thick; so.offset=1
        su=ob.modifiers.new('su','SUBSURF'); su.levels=su.render_levels=1
        return ob
    c1,c2,c3,c4=TEAM[team]
    ms=mat('trikot',c1,.75,.25); ma=mat('akzent',c2,.7); mh=mat('hose',c3,.75,.2); mk=mat('stutzen',c4,.85,.2)
    H=B['head'][0].z; sc_=H/1.45
    def legflare(amt):
        def f(c,d):
            L=sum(w for n,w in d.items() if n.startswith('thigh'))
            if c.z<hipz:
                t=min(1,(hipz-c.z)/(hipz-kneez)); s='l' if c.x>0 else 'r'; ax=B['thigh_'+s][0].lerp(B['thigh_'+s][1],t); q=V((c.x-ax.x,c.y-ax.y,0)); c=c+q*amt*t
            return c
        return f
    armlim=.99 if coach else .60
    def ptrikot(p,d):
        a=isarm(d)
        if a>.5:
            if coach: return along(p,'lowerarm_l' if p.x>0 else 'lowerarm_r')<.93
            return along(p,'upperarm_l' if p.x>0 else 'upperarm_r')<armlim
        return p.z>hipz-.02*sc_ and p.z<B['neck_01'][0].z+.025*sc_
    def phose(p,d): return isarm(d)<.5 and p.z<waist+.02*sc_ and p.z>(ankz+.03*sc_ if coach else kneez+.10*(hipz-kneez)+.02)
    def pstut(p,d): return p.z<kneez-.10*(kneez-ankz) and p.z>ankz-.015*sc_
    def otr(p,d): return (.020 if isarm(d)>.4 else .016+.010*max(0,1-(p.z-hipz)/(.3*sc_)))*sc_
    objs.append(cloth('trikot',ptrikot,ms,otr,sm=10,fold=.010*sc_))
    objs.append(cloth('hose',phose,mh,.013*sc_,legflare(.10 if coach else .34),sm=8,fold=.012*sc_))
    if not coach: objs.append(cloth('stutzen',pstut,mk,.006*sc_,sm=3,thick=.004))
    # Bündchen in Akzentfarbe: Ärmel und Stutzen
    if not coach:
        objs.append(cloth('saum',lambda p,d:isarm(d)>.5 and .47<along(p,'upperarm_l' if p.x>0 else 'upperarm_r')<armlim+.01,ma,.0225*sc_,sm=10,thick=.004))
    # Haut
    mskin=mat('haut',skin,.5); bs=mskin.node_tree.nodes['Principled BSDF']; bs.inputs['Subsurface Weight'].default_value=.15; bs.inputs['Subsurface Scale'].default_value=.02
    me.materials.clear(); me.materials.append(mskin)
    for p in me.polygons: p.use_smooth=True; p.material_index=0
    if team=='y':
        mg=mat('handschuh','F4F6F8',.6); me.materials.append(mg)
        hv={i for i,v in enumerate(me.vertices) if sum(g.weight for g in v.groups if gn[g.group].startswith(('hand_','index','middle','ring','pinky','thumb')))>.6}
        for p in me.polygons:
            if all(i in hv for i in p.vertices): p.material_index=1
    # Körper unter dem Stoff leicht einziehen, damit nichts durchscheint
    hide=set()
    for i,v in enumerate(me.vertices):
        if any(gn[g.group]=='body' for g in v.groups):
            d=dom(v)
            if not d: continue
            hand=sum(w for n,w in d.items() if n.startswith(('hand_','index','middle','ring','pinky','thumb','head','foot','ball')))
            arm=isarm(d); z=v.co.z
            deep=(along(v.co,'upperarm_l' if v.co.x>0 else 'upperarm_r')<(.99 if coach else .42)) if arm>.5 else (z>(ankz+.08*sc_ if coach else kneez+.26*(hipz-kneez)+.02))
            if hand<.5 and deep and z<B['neck_01'][0].z-.05*sc_: hide.add(i)
    vg=h.vertex_groups.new(name='weg'); vg.add([i for i in hide],1,'REPLACE')
    mk2=h.modifiers.new('weg','MASK'); mk2.vertex_group='weg'; mk2.invert_vertex_group=True
    if haircol:
        for m in hr.data.materials:
            for n in m.node_tree.nodes:
                if n.type=='BSDF_PRINCIPLED':
                    a=n.inputs['Alpha'].links[0].from_socket if n.inputs['Alpha'].links else None
                    for l in list(n.inputs['Base Color'].links): m.node_tree.links.remove(l)
                    n.inputs['Base Color'].default_value=lin(haircol); n.inputs['Roughness'].default_value=.55
    msh=mat('schuh','14171A' if team!='r' else '14171A',.4); sh.data.materials.clear(); sh.data.materials.append(msh)
    rig['H']=H; k=height/ (H*1.16); rig.scale=(k,k,k)
    return rig,h
def aim(rig,b,d):
    bpy.context.view_layer.update(); p=rig.pose.bones[b]; y=(p.matrix.to_3x3()@V((0,1,0))).normalized(); q=y.rotation_difference(V(d).normalized())
    hd=p.matrix.translation.copy(); p.matrix=M.Translation(hd)@q.to_matrix().to_4x4()@M.Translation(-hd)@p.matrix
def twist(rig,b,ang,axis):
    bpy.context.view_layer.update(); p=rig.pose.bones[b]; hd=p.matrix.translation.copy(); p.matrix=M.Translation(hd)@M.Rotation(ang,4,V(axis))@M.Translation(-hd)@p.matrix
POSE={
 'steh':dict(lean=2,L=(6,8,5),R=(-4,6,6),aL=(6,12,22),aR=(-4,12,24),tw=0),
 'lauf':dict(lean=13,L=(58,70,2),R=(-24,38,2),aL=(-46,12,86),aR=(44,10,92),tw=10,up=.05),
 'schuss':dict(lean=-4,L=(-10,14,8),R=(40,22,6),aL=(42,46,30),aR=(-38,34,30),tw=-12),
 'abwehr':dict(lean=20,L=(48,66,20),R=(20,54,20),aL=(16,44,42),aR=(14,46,40),tw=0),
 'tw':dict(lean=16,L=(40,62,20),R=(40,62,20),aL=(44,38,62),aR=(44,38,62),tw=0),
 'jubel':dict(lean=-2,L=(4,6,9),R=(-3,6,9),aL=(165,24,14),aR=(165,24,14),tw=0),
 'trainer':dict(lean=1,L=(3,4,8),R=(-3,5,8),aL=(6,12,22),aR=(48,16,70),tw=0)}
POSE['ausholen']=dict(lean=8,L=(16,22,6),R=(-46,70,6),aL=(40,40,40),aR=(-34,30,30),tw=14)
for _i in range(8):
    _f=_i/8*2*math.pi
    def _leg(f): c=math.cos(f); s_=math.sin(f); return (14+40*c, 16+78*max(0,-s_)**1.15+(6 if s_>0 else 0), 2)
    POSE[f'run{_i}']=dict(lean=13,L=_leg(_f),R=_leg(_f+math.pi),aL=(-44*math.cos(_f),12,82),aR=(44*math.cos(_f),12,82),tw=9*math.cos(_f),up=.045*abs(math.sin(_f)))
def pose(rig,P):
    for p in rig.pose.bones: p.matrix_basis=M.Identity(4)
    ln=R(P['lean']); dn=lambda f,ab,s:V((s*math.sin(R(ab)),-math.sin(R(f))*math.cos(R(ab)),-math.cos(R(f))*math.cos(R(ab))))
    twist(rig,'spine_01',ln*.6,(1,0,0)); twist(rig,'spine_02',ln*.4,(1,0,0))
    if P.get('tw'): twist(rig,'pelvis',R(-P['tw']*.5),(0,0,1)); twist(rig,'spine_02',R(P['tw']*1.4),(0,0,1))
    twist(rig,'neck_01',-ln*.45,(1,0,0)); twist(rig,'head',-ln*.35,(1,0,0))
    for s,n,sg in(('L','_l',1),('R','_r',-1)):
        hpf,kn,ab=P[s]; aim(rig,'thigh'+n,dn(hpf,ab,sg)); aim(rig,'calf'+n,dn(hpf-kn,ab*.4,sg))
        f=max(-55,min(35,(hpf-kn)*.8)); aim(rig,'foot'+n,V((sg*.14,-math.cos(R(f+P.get('fo',0))),math.sin(R(f))-.42)))
        sh,abd,el=P['a'+s]; aim(rig,'upperarm'+n,dn(sh+P['lean']*.3,abd,sg)); aim(rig,'lowerarm'+n,dn(sh+el,abd*.35-(8 if el>50 else 0),sg)); aim(rig,'hand'+n,dn(sh+el+6,abd*.3-(8 if el>50 else 0),sg))
        for fi in('index','middle','ring','pinky'):
            for j in(1,2,3): twist(rig,f'{fi}_0{j}{n}',R(22),(rig.pose.bones['hand'+n].matrix.to_3x3()@V((1,0,0))).normalized()*(-1 if n=='_l' else -1))
    bpy.context.view_layer.update()
    z=min(min((rig.matrix_world@rig.pose.bones[b+n].tail).z,(rig.matrix_world@rig.pose.bones[b+n].head).z) for b in('foot','ball') for n in('_l','_r'))
    return z-rig.location.z
def place(rig,P,d):
    rig.location=(0,0,0); rig.rotation_euler=(0,0,0); z=pose(rig,P); rig.location.z=-z+.035+P.get('up',0); rig.rotation_euler=(0,0,R(d+90))
def shot(f): bpy.context.scene.render.filepath=f; bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    out,team=sys.argv[1],sys.argv[2]; os.makedirs(out,exist_ok=True); poses=sys.argv[3].split(','); dirs=[int(x) for x in sys.argv[4].split(',')]
    setup(int(sys.argv[5]),int(sys.argv[6])); kw=json.loads(sys.argv[7]) if len(sys.argv)>7 else {}
    rig,h=person(team,**kw)
    for p in poses:
        for d in dirs: place(rig,POSE[p],d); shot(f'{out}/{team}-{p}-{d}.png')
