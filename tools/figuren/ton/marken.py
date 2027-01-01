import json,subprocess,shutil,os,re
R=os.path.abspath(os.path.join(os.path.dirname(__file__),'../../..'));os.makedirs(R+'/video/ton',exist_ok=True)
M=json.load(open(os.path.join(R,'tools/figuren/ton/marken.json')))
S=json.loads(subprocess.check_output(['node','--input-type=module','-e',"""import fs from 'node:fs';const h=fs.readFileSync('index.html','utf8');const E=new Function(h.slice(h.indexOf('// EXERCISE_ENGINE_START'),h.indexOf('// EXERCISE_ENGINE_END'))+';return {regie}')();const EX=[];for(const f of ['jung','mittel','alt','c','b','a'])for(const l of Object.values(JSON.parse(fs.readFileSync(`data/exercises/${f}.json`)).categories))for(const x of l)EX.push({f,...x});const o={};for(const k of JSON.parse(process.argv[1])){const e=EX.find(e=>e.f+'-'+e.id==k);o[k]=E.regie(e.diagram.scene).schritte}console.log(JSON.stringify(o))""",json.dumps(list(M))],cwd=R))
for k,(wav,mk) in M.items():
    out=[]
    for t,f in mk:
        s=[x for x in S[k] if x['a']-.13<=f<=x['b']+.001][0];out.append([t,s['nr'],round(min(1,max(0,(f-s['a'])/(s['b']-s['a']))),3)])
    d=f'video/ton/{k}.mp3'
    subprocess.check_call(['ffmpeg','-y','-v','error','-i',f'/tmp/ton/{wav}','-af','loudnorm=I=-16:TP=-1.5:LRA=11','-ar','44100','-ac','1','-b:a','64k',R+'/'+d])
    t,i=k.split('-',1);p=f'{R}/data/exercises/{t}.json';roh=open(p).read();D=json.loads(roh)
    for l in D['categories'].values():
        for e in l:
            if e['id']==i:e['diagram']['scene']['ton']={'datei':d,'marken':out}
    # nur schreiben, wenn das Format der Datei dabei gleich bleibt
    for kw in (dict(indent=2),dict(indent=1),dict(separators=(',',':'))):
        x=json.loads(roh)
        for nl in ('\n',''):
            if json.dumps(x,ensure_ascii=False,**kw)+nl==roh:open(p,'w').write(json.dumps(D,ensure_ascii=False,**kw)+nl);break
        else:continue
        break
    else:raise SystemExit('Format '+p)
    print(k,os.path.getsize(R+'/'+d),out)
