# Hütchen, Stangenhütchen und Ball aus derselben Werkstatt
import sys,re
src=open('figur.py').read().split("poses=sys.argv[2]")[0]
sys.argv=['x',sys.argv[1],'','','','200','48']; exec(src)
def shot(n,parts,span,z):
    cam.ortho_scale=span; t=V((0,0,z)); co.location=t+V((0,-6*math.cos(EL),6*math.sin(EL)))
    sc.render.filepath=f'{out}/{n}.png'; bpy.ops.render.render(write_still=True)
    for o in parts: bpy.data.objects.remove(o)
def cone(h,col):
    c=mat('c',col,.45); w2=mat('w','FFFFFF',.5)
    def seg(a,b): return lambda bm:bmesh.ops.create_cone(bm,cap_ends=True,segments=48,radius1=.15*(1-a)+.025*a,radius2=.15*(1-b)+.025*b,depth=(b-a)*h,matrix=M.Translation((0,0,.03+(a+b)/2*h)))
    def base(bm):
        bmesh.ops.create_cube(bm,size=1,matrix=M.Translation((0,0,.015))@M.Diagonal((.42,.42,.03,1)))
    return [part('b',c,base,None),part('1',c,seg(0,.38),None),part('2',w2,seg(.38,.62),None),part('3',c,seg(.62,1),None)]
for n,col in(('o','F0641E'),('g','F6B21A'),('b','2578C8'),('r','D8392F'),('w','F2F4F5')):
    shot('cone-'+n,cone(.42,col),.62,.2); 
shot('tall-o',cone(.95,'F0641E'),1.1,.45)
# Ball: Fünfecke eines Ikosaeders dunkel
import itertools
wm=mat('bw','FAFAFA',.35); bk=mat('bs','16191C',.35)
bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1); ico=[v.co.normalized() for v in bm.verts]; bm.free()
o=part('ball',wm,lambda b:bmesh.ops.create_icosphere(b,subdivisions=6,radius=.11),None); o.data.materials.append(bk)
for p in o.data.polygons:
    if max(p.center.normalized().dot(i) for i in ico)>.942: p.material_index=1
o.rotation_euler=(.5,.35,.2); o.location.z=.11; shot('ball',[o],.26,.11)
