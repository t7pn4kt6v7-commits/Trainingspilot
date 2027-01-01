import torch,soundfile as sf,sys
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(4)
ref="Jetzt kommt dein erster Plan. Wähle die Altersklasse, und gib an, wie viele Spieler und Trainer da sind, wie lange ihr trainiert, und ob ihr draußen oder in der Halle seid. Wenn du magst, suchst du noch ein Thema aus. Dann tippst du auf Trainingsplan erstellen."
m=Qwen3TTSModel.from_pretrained('/tmp/qbase',device_map='cpu',dtype=torch.bfloat16)
p=m.create_voice_clone_prompt(ref_audio='/tmp/ton/k3_t1.wav',ref_text=ref)
T={
'jung-von-huetchen-zu-huetchen':"Zwei Kinder, ein Ball. Kind A hat den Ball, Kind B wartet hinter dem ersten Hütchentor. Kind A passt den Ball durch das erste Tor zu Kind B. Sofort nach dem Pass läuft A los, außen herum, bis hinter das zweite Tor. Erst wenn A dort angekommen ist, passt B den Ball durch das zweite Tor zurück zu A. Jetzt schießt Kind A aufs Minitor. Wichtig ist: Nach dem Pass nicht stehen bleiben, sondern gleich loslaufen.",
'mittel-pass-karussell':"Vier Kinder stehen an den vier Ecken, der Ball liegt bei Kind A. Kind A passt flach zum Kind rechts neben sich. Und jetzt kommt das Wichtigste: A bleibt nicht stehen, sondern läuft dem Ball sofort hinterher, bis auf den Platz des Kindes, das den Ball bekommen hat. Dieses Kind passt gleich weiter zur nächsten Ecke und läuft auch seinem Pass hinterher. So wandern Ball und Kinder immer weiter im Kreis.",
'a-kombination-ueber-die-dritte-person':"A und D stehen an den Enden, B und C in der Mitte. Der Ball startet bei A. Und A passt flach zu B. B lässt den Ball direkt zu C klatschen. C spielt mit dem ersten Kontakt weiter zu D. Jetzt läuft A los, außen herum, bis zum anderen Ende. Gleichzeitig spielt D den Ball wieder zurück, erst zu C, dann zu B, und von dort zum Nächsten am Start. Merke dir: B und C bleiben in der Mitte, und A läuft immer außen herum, nie durch die Mitte.",
}
for k in sys.argv[2:] or T:
    torch.manual_seed(int(sys.argv[1]));n=2;w,sr=m.generate_voice_clone(text=[T[k]]*n,language=['German']*n,voice_clone_prompt=p*n,max_new_tokens=700)
    for i,a in enumerate(w):sf.write(f'/tmp/ton/{k}_{i}.wav',a,sr);print(k,i,round(len(a)/sr,1),flush=True)
