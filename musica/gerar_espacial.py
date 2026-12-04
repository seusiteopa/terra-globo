import numpy as np, scipy.signal as ss, subprocess, sys
rng=np.random.default_rng(7)
SR=44100; BPM=76; beat=60/BPM; bar=4*beat
BARS=64; L=int(round(BARS*bar*SR)); TAIL=int(9*SR); LT=L+TAIL
T=np.arange(LT)/SR
def mf(m): return 440*2**((np.asarray(m,float)-69)/12)
def zeros(): return np.zeros((2,LT),np.float32)
def put(buf,x,i0,pan=0.0):
    """soma mono x no buffer estéreo a partir do índice i0, com pan -1..1"""
    if i0>=LT: return
    n=min(len(x),LT-i0)
    if n<=0: return
    a=np.cos((pan+1)*np.pi/4); b=np.sin((pan+1)*np.pi/4)
    buf[0,i0:i0+n]+=x[:n]*a; buf[1,i0:i0+n]+=x[:n]*b

# ---------- harmonia ----------
CH={'Dm':([50,53,57,62],38),'Bb':([46,53,58,62],34),'F':([53,57,60,65],41),'C':([48,55,60,64],36),'Gm':([43,50,55,58],31),'A':([45,52,57,61],33)}
prog=[]
for cyc in range(4):
    prog+= ['Dm','Bb','F','C'] if cyc<3 else ['Dm','Bb','Gm','A']
chord_len=4*bar

# ---------- PAD ----------
pad=zeros()
def pad_voice(f,t,ph):
    out=np.zeros_like(t)
    for det in (-7,0,7):
        ff=f*2**(det/1200)
        for h in range(1,7):
            lfo=0.55+0.45*np.sin(2*np.pi*0.045*t+ph+h*.4)
            out+=np.sin(2*np.pi*ff*h*t+rng.uniform(0,6.28))*(h**-1.15)*lfo**(h-1)
    return out/9
for k,name in enumerate(prog):
    notes,root=CH[name]; t0=k*chord_len
    n=int((chord_len+6)*SR); i0=int(round(t0*SR))
    t=np.arange(n)/SR
    env=np.minimum(1,t/3.2)*np.clip((chord_len+3-t)/3.2,0,1)   # sobe 3s, solta 3s depois do fim
    for j,m in enumerate(notes):
        v=pad_voice(mf(m),t,j)*env
        put(pad,v.astype(np.float32)*0.16,i0,pan=(-.5+j/3))
# ---------- BAIXO (sub + harmônico) ----------
bass=zeros()
for k,name in enumerate(prog):
    notes,root=CH[name]; t0=k*chord_len; n=int((chord_len+4)*SR); t=np.arange(n)/SR
    env=np.minimum(1,t/1.5)*np.clip((chord_len+2-t)/2.0,0,1)
    f=mf(root); vib=1+0.0015*np.sin(2*np.pi*.25*t)
    x=(np.sin(2*np.pi*f*t*vib)*0.9+np.sin(2*np.pi*2*f*t)*0.28+np.sin(2*np.pi*3*f*t)*0.08)*env
    put(bass,x.astype(np.float32)*0.5,int(round(t0*SR)))
# ---------- ARPEJO ----------
arp=zeros(); step=beat/2
pat=[0,2,1,3,2,3,1,2]
def pluck(f,dur=1.6):
    n=int(dur*SR); t=np.arange(n)/SR
    e=np.minimum(1,t/.004)*np.exp(-t/.33)
    return (np.sin(2*np.pi*f*t)+.42*np.sin(2*np.pi*2*f*t)+.16*np.sin(2*np.pi*3*f*t)+.06*np.sin(2*np.pi*4*f*t))*e/1.6
start_bar=8
nstep=int((BARS-start_bar)*4*beat/step)
for s in range(nstep):
    tt=start_bar*bar+s*step; k=int(tt//chord_len)
    if k>=len(prog): break
    notes,root=CH[prog[k]]
    idx=pat[s%8]; m=notes[idx]+12+(12 if (s//8)%2==1 and idx==3 else 0)
    lvl=np.interp(tt/bar,[8,16,24,48,60,64],[.05,.13,.2,.24,.18,.07])
    pan=.55*np.sin(s*.9)
    put(arp,pluck(mf(m)).astype(np.float32)*lvl,int(tt*SR),pan)
# delay pontuado (3/4 de tempo) com realimentação, cruzando os canais
d=int(.75*beat*SR); arp_d=arp.copy()
for r in range(1,5):
    g=.42**r
    arp_d[0,d*r:]+=arp[1,:LT-d*r]*g; arp_d[1,d*r:]+=arp[0,:LT-d*r]*g
# ---------- BRILHOS (sinos agudos) ----------
bells=zeros(); pent=[62,65,67,69,72,74]  # Ré menor pentatônica
tcur=bar*16
while tcur<(BARS-3)*bar:
    m=pent[rng.integers(len(pent))]+12*rng.integers(1,3)
    n=int(3.5*SR); t=np.arange(n)/SR; f=mf(m)
    x=sum(a*np.sin(2*np.pi*f*r*t) for a,r in ((1,1),(.4,2.01),(.2,3.02),(.1,4.2)))*np.minimum(1,t/.003)*np.exp(-t/1.1)/1.7
    put(bells,x.astype(np.float32)*rng.uniform(.04,.09),int(tcur*SR),rng.uniform(-.8,.8))
    tcur+=beat*rng.choice([1.5,2,2.5,3,4])
# ---------- VENTO CÓSMICO ----------
wind=zeros()
nz=rng.standard_normal((2,LT)).astype(np.float32)
for lo,hi,rate,ph in ((250,800,.021,0),(900,2800,.033,2),(3000,7000,.017,4)):
    sos=ss.butter(2,[lo,hi],'bandpass',fs=SR,output='sos'); f=ss.sosfilt(sos,nz,axis=1).astype(np.float32)
    amp=(.5+.5*np.sin(2*np.pi*rate*T+ph)).astype(np.float32)**1.6
    wind+=f*amp*np.array([[.05],[.05]],np.float32)*(hi<4000 and 1 or .5)
# ---------- RITMO (a partir do compasso 24) ----------
drums=zeros(); sc=np.ones(LT,np.float32)
def kick():
    n=int(.5*SR); t=np.arange(n)/SR; f=45+90*np.exp(-t/.035)
    ph=2*np.pi*np.cumsum(f)/SR
    return np.sin(ph)*np.exp(-t/.22)*np.minimum(1,t/.002)
def hat():
    n=int(.06*SR); x=rng.standard_normal(n); x=ss.sosfilt(ss.butter(2,7000,'high',fs=SR,output='sos'),x)
    return x*np.exp(-np.arange(n)/SR/.015)
K=kick(); H=hat()
def dm(b): return np.interp(b,[23,25,56,60,64],[0,1,1,.3,0])
for b in range(int(23*4),int(64*4)):
    tt=b*beat; a=dm(tt/bar)
    if a<=.01: continue
    put(drums,K.astype(np.float32)*.55*a,int(tt*SR),0)
    i=int(tt*SR); m=min(int(.22*SR),LT-i)
    if m>0: sc[i:i+m]=np.minimum(sc[i:i+m],(1-.38*a*np.exp(-np.arange(m)/SR/.09)).astype(np.float32))
    if b>=33*4 and b<57*4:
        put(drums,H.astype(np.float32)*.12*a,int((tt+beat/2)*SR),.25)
# impactos e subidas
def riser(dur):
    n=int(dur*SR); t=np.arange(n)/SR; x=rng.standard_normal(n)
    fc=np.linspace(300,9000,n)  # varredura simples via mistura de bandas
    y=ss.sosfilt(ss.butter(2,[500,9000],'bandpass',fs=SR,output='sos'),x)*(t/dur)**2.2
    y+=np.sin(2*np.pi*np.cumsum(200+1800*(t/dur)**2)/SR)*(t/dur)**3*.25
    return y*0.35
def boom():
    n=int(3*SR); t=np.arange(n)/SR; return (np.sin(2*np.pi*np.cumsum(70*np.exp(-t/.6)+28)/SR))*np.exp(-t/.9)
fx=zeros()
for b,d in ((24,8),(32,4),(48,8)):
    r=riser(d*beat); put(fx,r.astype(np.float32),int((b*bar-d*beat)*SR),0)
    put(fx,boom().astype(np.float32)*.45,int(b*bar*SR),0)
# ---------- REVERB (resposta sintética em estéreo) ----------
def make_ir(sec=5.5):
    n=int(sec*SR); t=np.arange(n)/SR; ir=rng.standard_normal((2,n))*np.exp(-t/1.5)
    ir[:, :int(.02*SR)]*=0  # pré-atraso
    sos=ss.butter(2,5200,'low',fs=SR,output='sos'); ir=ss.sosfilt(sos,ir,axis=1)
    return (ir/np.sqrt((ir**2).sum(1,keepdims=True))).astype(np.float32)
IR=make_ir()
def rev(x):
    y=np.stack([ss.fftconvolve(x[0],IR[0])[:LT],ss.fftconvolve(x[1],IR[1])[:LT]]); return y.astype(np.float32)
pad_w=rev(pad); arp_w=rev(arp_d); bell_w=rev(bells)
lvl_pad=np.interp(T/bar,[0,6,16,24,56,64],[.45,.6,.7,.8,.8,.55]).astype(np.float32)
lvl_wind=np.interp(T/bar,[0,8,24,56,64],[1.0,.7,.45,.45,.9]).astype(np.float32)
mix=(pad*sc*.55*lvl_pad+pad_w*.4*lvl_pad+bass*sc*1.0+arp_d*sc*1.2+arp_w*.6+bell_w*1.6+bells*.7+wind*.7*lvl_wind+drums*1.5+fx*1.2)
# ---------- laço perfeito: a cauda volta para o começo ----------
out=mix[:, :L].copy(); out[:, :TAIL]+=mix[:, L:L+TAIL]
# filtros finais: tira graves inaudíveis, suaviza o topo, limita
sos=ss.butter(2,25,'high',fs=SR,output='sos'); out=ss.sosfilt(sos,out,axis=1)
g=.18/np.sqrt((out**2).mean()); out=np.tanh(out*g*1.15)/1.0
if np.abs(out).max()>.92: out=out*(.92/np.abs(out).max())
# fade curtíssimo só para garantir que não haja estalo se tocar uma vez só
pcm=(out.T*32767).astype('<i2')
import wave
w=wave.open('/home/claude/musica/espacial.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes()); w.close()
rms=np.sqrt((out**2).mean(0))
print('duração s',L/SR,'pico',np.abs(out).max(),'rms global',float(np.sqrt((out**2).mean())))
for s in range(0,int(L/SR),12): print(s,'s rms',round(float(rms[s*SR:(s+12)*SR].mean()),3))
