# Packt die gerenderten Figuren (sx/1, sx/2), Gegenstände (sp) und den Rasen zu data/figuren.json: Name -> [x, y, Breite, Höhe (Anteile), WebP als Base64]
import glob,os,json,base64,io,sys
from PIL import Image
ziel,px,q=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); S={}; tot=0
def add(n,im,q,px):
    global tot
    im=im.convert('RGBA'); im=im.convert('RGBa').resize((px,px),Image.LANCZOS).convert('RGBA') if im.width>px else im
    im.putalpha(im.getchannel('A').point(lambda v:0 if v<10 else v)); b=im.getchannel('A').getbbox(); W=im.width; im=im.crop(b); o=io.BytesIO()
    im.save(o,'WEBP',quality=q,method=6,alpha_quality=50); d=o.getvalue(); tot+=len(d)
    S[n]=[round(b[0]/W,4),round(b[1]/W,4),round((b[2]-b[0])/W,4),round((b[3]-b[1])/W,4),base64.b64encode(d).decode()]
for f in sorted(glob.glob('sx/*/*.png')):
    v=f.split('/')[1]; n=os.path.basename(f)[:-4]; add(n[0]+v+n[1:],Image.open(f),q,px)
for f in sorted(glob.glob('sp/*.png')):
    n=os.path.basename(f)[:-4]
    if n.startswith(('cone','tall','ball')): add(n,Image.open(f),q,160)
g=Image.open('gras.webp'); o=io.BytesIO(); g.resize((g.width*2//3,g.height*2//3),Image.LANCZOS).save(o,'WEBP',quality=45,method=6,alpha_quality=40); S['gras']=[0,0,1,1,base64.b64encode(o.getvalue()).decode()]; tot+=len(o.getvalue())
open(ziel,'w').write('{\n'+',\n'.join(json.dumps(k)+':'+json.dumps(v,separators=(',',':')) for k,v in S.items())+'\n}\n'); print(len(S),'Bilder',tot//1024,'KB',os.path.getsize(ziel)//1024,'KB Datei','gras',len(o.getvalue())//1024)
