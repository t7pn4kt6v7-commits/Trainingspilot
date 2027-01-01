# Exportiert Körper (Kind kurz, Kind Zopf, Trainer*in) als kleine Gitter mit Knochen und alle Bewegungen als Knochendrehungen -> modelle.json
import sys,struct,base64,json; ziel=sys.argv[1]; sys.argv=['x']
exec(open('spieler.py').read().split("if __name__")[0])
from mathutils.bvhtree import BVHTree
from mathutils import Quaternion as Q
import random
KN=['pelvis','spine_01','spine_02','spine_03','neck_01','head','clavicle_l','upperarm_l','lowerarm_l','hand_l','clavicle_r','upperarm_r','lowerarm_r','hand_r','thigh_l','calf_l','foot_l','ball_l','thigh_r','calf_r','foot_r','ball_r']
ELT=[-1,0,1,2,3,4,3,6,7,8,3,10,11,12,0,14,15,16,0,18,19,20]
SLOT={'haut':0,'handschuh':1,'trikot':2,'hose':3,'stutzen':4,'schuh':5,'haar':6,'akzent':7,'auge':8,'pupille':9}
def netz(team,kw,ziele):
    setup(64,1); rig,h=person(team,**kw); sc=bpy.context.scene; k=rig.scale[0]
    # Finger leicht gekrümmt ins Gitter einfrieren
    for p in rig.pose.bones: p.matrix_basis=M.Identity(4)
    for n in('_l','_r'):
        for fi in('index','middle','ring','pinky'):
            for j in(1,2,3): twist(rig,f'{fi}_0{j}{n}',R(24),(rig.pose.bones['hand'+n].matrix.to_3x3()@V((1,0,0))).normalized()*-1)
    bpy.context.view_layer.update()
    teile=[]
    for o in [o for o in sc.objects if o.type=='MESH' and o.name!='boden']:
        for m in list(o.modifiers):
            if m.type in('SUBSURF','SOLIDIFY'): o.modifiers.remove(m)
        dg=bpy.context.evaluated_depsgraph_get(); dg.update(); e=o.evaluated_get(dg); me=bpy.data.meshes.new_from_object(e,preserve_all_data_layers=True,depsgraph=dg)
        if not len(me.polygons): continue
        nm=o.name.split('.')[-1] if '.' in o.name and not o.name.split('.')[-1].isdigit() else o.name
        typ='hair' if kw.get('hair','short02') in o.name else 'eyes' if 'eyes' in o.name else 'brow' if 'eyebrow' in o.name else 'shoes' if 'shoes' in o.name else 'body' if o.name.startswith('Human') else nm
        n2=bpy.data.objects.new('ex_'+typ,me); sc.collection.objects.link(n2)
        for g in o.vertex_groups: n2.vertex_groups.new(name=g.name)
        cur=len(me.polygons); z=ziele.get(typ,300)
        tri=sum(len(p.vertices)-2 for p in me.polygons)
        if tri>z:
            d=n2.modifiers.new('d','DECIMATE'); d.ratio=z/tri; d.use_collapse_triangulate=True
        else: n2.modifiers.new('t','TRIANGULATE')
        dg=bpy.context.evaluated_depsgraph_get(); dg.update(); m3=bpy.data.meshes.new_from_object(n2.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)
        teile.append((typ,m3,{g.index:g.name for g in n2.vertex_groups},[m.name.split('.')[0] if m else '' for m in o.data.materials]))
    vs=[];fs=[];allv=[]
    def bone(n):
        if n in KN: return KN.index(n)
        for s in('_l','_r'):
            if n.endswith(s) and n.split('_')[0] in('index','middle','ring','pinky','thumb'): return KN.index('hand'+s)
        return -1
    for typ,me,gn,mats in teile:
        key={}
        vn=me.vertices
        for p in me.polygons:
            tri=[]
            mn=mats[p.material_index] if p.material_index<len(mats) else ''
            for i in p.vertices:
                v=vn[i]; w={}
                for g in v.groups:
                    b=bone(gn.get(g.group,''))
                    if b>=0: w[b]=w.get(b,0)+g.weight
                if typ in('hair','eyes','brow'): w={5:1}
                w=sorted(w.items(),key=lambda a:-a[1])[:3] or [(0,1)]; s=sum(a[1] for a in w); w=[(a,b/s) for a,b in w]+[(0,0)]*(3-len(w))
                sl={'hair':6,'brow':6,'shoes':5,'eyes':8,'trikot':2,'hose':3,'stutzen':4,'saum':7}.get(typ,0)
                if typ=='body' and sum(b for a,b in w if a in(9,13))>.55: sl=1
                if (i,sl) not in key: key[i,sl]=len(vs); vs.append([v.co*k,v.normal.copy(),w,sl])
                tri.append(key[i,sl])
            fs.append(tri)
    # Pupillen: vorderste Punkte der Augen
    au=[v for v in vs if v[3]==8]
    for sgn in(1,-1):
        a=[v for v in au if v[0].x*sgn>0]
        if a:
            c=sum((v[0] for v in a),V())/len(a); r=max((v[0]-c).length for v in a); 
            for v in a:
                d=(v[0]-c).normalized()
                if -d.y>.80: v[3]=9
    bv=BVHTree.FromPolygons([v[0] for v in vs],fs); random.seed(1); dirs=[]
    while len(dirs)<64:
        d=V((random.uniform(-1,1),random.uniform(-1,1),random.uniform(-1,1)))
        if .1<d.length<1: dirs.append(d.normalized())
    for v in vs:
        f=t=0
        for d in dirs:
            c=d.dot(v[1])
            if c>.05:
                g=c*(1.2+d.z*.8); t+=g
                if bv.ray_cast(v[0]+v[1]*.006,d,.6)[0] is None: f+=g
        v.append(f/t if t else 1)
    buf=b''
    for co,no,w,sl,ao in vs:
        buf+=struct.pack('<3h3bB4B3Bx',*[int(round(c*10000)) for c in co],*[max(-127,min(127,int(n*127))) for n in no],int(ao*255),w[0][0],w[1][0],w[2][0],sl,*[int(round(x[1]*255)) for x in w])
    ib=b''.join(struct.pack('<3H',*f) for f in fs)
    gel=[[round(c*k,4) for c in rig.data.bones[b].head_local] for b in KN]
    print('##',team,kw.get('hair'),len(vs),'Punkte',len(fs),'Dreiecke',(len(buf)+len(ib))//1024,'KB',{t:len(m.polygons) for t,m,_,_ in teile})
    return rig,dict(n=len(vs),v=base64.b64encode(buf).decode(),i=base64.b64encode(ib).decode(),g=gel)
Z=dict(body=1900,hair=700,shoes=420,eyes=120,brow=60,trikot=900,hose=480,stutzen=420,saum=120)
out={'netze':{}}
_,out['netze']['zopf']=netz('b',dict(girl=True,hair='ponytail01',age=.22),Z)
_,out['netze']['trainer']=netz('t',{},Z)
rig,out['netze']['kurz']=netz('b',dict(age=.22),Z)
exec(open('bewegung.py').read())
out['clips']=clips(rig); out['elt']=ELT
open(ziel,'w').write(json.dumps(out,separators=(',',':'))); print('## Datei',os.path.getsize(ziel)//1024,'KB')
