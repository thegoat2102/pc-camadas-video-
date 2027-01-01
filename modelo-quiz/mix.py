import json, wave, numpy as np
SR=48000; ev=json.load(open('events.json')); DUR=ev['dur']; n=int(DUR*SR); out=np.zeros(n)
L=json.load(open('voices/L.json')); L.pop('DUR')
def rd(p):
    w=wave.open(p); sr=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float)/32768
    if w.getnchannels()==2: x=x.reshape(-1,2).mean(1)
    return np.interp(np.arange(int(len(x)*SR/sr))*sr/SR, np.arange(len(x)), x)
voice=np.zeros(n)
for k,t in L.items():
    x=rd(f'voices/{k}.wav'); i=int(t*SR); voice[i:i+len(x)]+=x[:n-i]
voice/=np.max(np.abs(voice))+1e-9
rng=np.random.default_rng(3); sfx=np.zeros(n)
def add(t,y,g):
    i=int(t*SR); sfx[i:i+len(y)]+=g*y[:max(0,n-i)]
def tt(d): return np.arange(int(d*SR))/SR
for e in ev['ev']:
    t,ty=e['t'],e['type']
    if ty=='thud': a=tt(.25); add(t,np.sin(2*np.pi*(70+60*np.exp(-a*30))*a)*np.exp(-a*16),.6)
    elif ty=='tick': a=tt(.12); add(t,np.sin(2*np.pi*1320*a)*np.exp(-a*40),.25)       # woodblock-ish per icon
    elif ty=='pop': a=tt(.18); add(t,np.sin(2*np.pi*(520+400*a)*a)*np.exp(-a*25),.3)
    elif ty=='click': a=tt(.06); add(t,rng.standard_normal(len(a))*np.exp(-a*150)+np.sin(2*np.pi*2200*a)*np.exp(-a*90),.35)
    elif ty=='lift': a=tt(.5); add(t,np.sin(2*np.pi*(300+500*a)*a)*np.sin(np.pi*a/.5)**2,.12)
    elif ty=='whoosh':
        a=tt(.7); s=np.convolve(rng.standard_normal(len(a)),np.ones(40)/40,'same'); add(t,s*np.sin(np.pi*a/.7)**2*3,.15)
    elif ty=='snap':   # estalo de dedo do Bob
        a=tt(.08); add(t,np.diff(np.concatenate([[0],rng.standard_normal(len(a))]))*np.exp(-a*90)+np.sin(2*np.pi*2600*a)*np.exp(-a*120)*.5,.55)
    elif ty=='zap':    # teleporte: subida rápida
        a=tt(.3); add(t,np.sin(2*np.pi*(400+2400*a/.3)*a)*np.sin(np.pi*a/.3)**2,.18)
    elif ty=='chime':
        for f,dl in [(784,0),(988,.12),(1175,.24)]: a=tt(1.2); add(t+dl,np.sin(2*np.pi*f*a)*np.exp(-a*3),.18)
sfx=np.clip(sfx,-1,1)*0.35   # effects well under the voice
mix=voice*0.9+sfx
mix/=max(1,np.max(np.abs(mix)))
w=wave.open('out/mix.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767*.9).astype(np.int16).tobytes()); w.close()
print('ok',DUR)
