# Pausen straffen wie sy12.py, Lautstaerke angleichen, Wortzeiten + Erkennung
import numpy as np,soundfile as sf,glob,subprocess,json,os,sys
from faster_whisper import WhisperModel
os.chdir('/tmp/ton');m=WhisperModel('/tmp/whisper',device='cpu',compute_type='int8')
for f in sorted(glob.glob(sys.argv[1]+'*_?.wav')):
    x,sr=sf.read(f);k=int(.01*sr);e=np.array([np.sqrt(np.mean(x[i:i+k]**2)) for i in range(0,len(x)-k,k)]);q=e<.05*np.percentile(e,95)
    i=0;out=[];p=0;c=int(.008*sr)
    while i<len(q):
        if not q[i]:i+=1;continue
        j=i
        while j<len(q) and q[j]:j+=1
        d=(j-i)*.01;ziel=.17 if d<=.42 else .45
        if i>0 and j<len(q) and d>ziel+.03:
            a=i*k+int(ziel*.55*sr);b=j*k-int(ziel*.45*sr);y=x[p:a].copy();y[-c:]*=np.linspace(1,0,c);out.append(y);x[b:b+c]*=np.linspace(0,1,c);p=b
        i=j
    out.append(x[p:]);y=np.concatenate(out);g='s_'+f;sf.write(g,y,sr)
    a=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',g,'-ar','16000','-ac','1','-f','f32le','-']),np.float32)
    s,_=m.transcribe(a,language='de',word_timestamps=True,condition_on_previous_text=False)
    w=[(z.word.strip(),round(float(z.start),2),round(float(z.end),2)) for v in s for z in v.words]
    print(f,round(len(x)/sr,1),'->',round(len(y)/sr,1),' '.join(f'{z[0]}[{z[1]}]' for z in w),'\n',flush=True)
