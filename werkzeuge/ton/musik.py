# Musik fürs Intro: kleine Partituren als Notenlisten, gespielt von fluidsynth mit dem freien Klangsatz MuseScore_General (MIT, Teile CC0).
# Aufruf: musik.py ZIELORDNER [Name ...]   Braucht: fluidsynth, Paket musescore-general-soundfont-lossless, mido, numpy, scipy, soundfile, pyloudnorm
# Jedes Stück: (Schlaglänge s, Schläge Vorlauf, Schläge Schleife, Noten). Note = (Instrument, Ton, Schlag, Dauer in Schlägen, Lautstärke)
import sys,subprocess as S,numpy as np,soundfile as sf,mido,pyloudnorm as pl
SF='/usr/share/sounds/sf2/MuseScore_General_Full.sf2';R=44100
GM=dict(harfe=46,streicher=48,sanft=49,tremolo=44,pizz=45,pauke=47,chor=52,summen=53,posaune=57,tuba=58,horn=60,blech=61,bass=43,cello=42,bratsche=41,glocke=14,floete=73,oboe=68,laute=24,taiko=116,englisch=69,fagott=70)
def noten(r):
    """Folge 'D3:2 F3:1 r:1 D3+A3:4' ab Schlag 0"""
    o=[];t=0
    for w in r.split():
        n,d=w.split(':');d=float(d)
        if n!='r':
            for k in n.split('+'):
                i=2 if len(k)>2 and k[1] in '#b' else 1;h={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'H':11}[k[0]]+{'#':1,'b':-1}.get(k[1],0)
                o.append((12*(int(k[i:])+1)+h,t,d))
        t+=d
    return o,t
def st(inst,r,v,ab=0,mal=1,akz=None,leg=1.0):
    o,t=noten(r);L=[]
    for m in range(mal):
        for k,(n,b,d) in enumerate(o):L.append((inst,n,ab+m*t+b,d*leg,min(127,int(v*(akz[int(b*2)%len(akz)] if akz else 1)))))
    return L
def stueck(name):
    if name=='ruhe':   # Nacht, friedlich, etwas wehmütig
        h='D3:.5 A3:.5 D4:.5 F4:.5 A4:.5 F4:.5 D4:.5 A3:.5 C3:.5 G3:.5 C4:.5 E4:.5 G4:.5 E4:.5 C4:.5 G3:.5 Bb2:.5 F3:.5 Bb3:.5 D4:.5 F4:.5 D4:.5 Bb3:.5 F3:.5 A2:.5 E3:.5 A3:.5 C4:.5 E4:.5 C4:.5 A3:.5 E3:.5'.replace('Bb','Hb')
        return .72,0,16,lambda o:st('harfe',h,58,o)+st('sanft','D3+A3+F4:4 C3+G3+E4:4 Hb2+F3+D4:4 A2+E3+C4:4',46,o)+st('floete','r:2 A4:1 C5:1 D5:3 C5:1 A4:3 F4:1 E4:4',50,o)
    if name=='angst':  # es stimmt etwas nicht
        return .55,4,20,lambda o:st('bass','D1+D2:20',70,o)+st('tremolo','D3+Eb3:8 D3+E3:4 D3+Eb3+Ab3:8',54,o)+st('streicher','A5:8 Hb5:4 Ab5+A5:8',30,o)+[('pauke',38,o+b,1,v) for k in range(0,20,2) for b,v in((k,52),(k+.45,38))]+st('fagott','r:4 D2:3 Eb2:1 D2:4 r:2 Ab2:3 G2:1 D2:2',52,o)
    if name=='drache': # Angriff: treibende Celli, tiefe Blechbläser, Chor, Trommeln
        b=.4545;ost='D2:.5 D2:.5 F2:.5 D2:.5 Ab2:.5 G2:.5 F2:.5 Eb2:.5'
        def f(o):
            L=[]
            for bar,tr in enumerate([0,0,0,1,0,0,-4,-2,0,0,1,0]):
                L+=[(i,n+tr+12*(i=='bratsche'),a,d,v) for i,g in(('cello',88),('bass',74),('bratsche',66)) for (_,n,a,d,v) in st('x',ost,g,o+bar*4,akz=[1.2,.8,1,.8,1.15,.85,1,.9],leg=.62)]
                L+=[('taiko',n,o+bar*4+p,1,v) for p,n,v in((0,36,122),(.75,40,80),(1.5,40,92),(2,36,112),(2.75,43,76),(3,40,96),(3.5,40,88))]
                if bar%4==3:L+=[('taiko',40+k%3*2,o+bar*4+2+k*.25,.5,78+6*k) for k in range(8)]
                if bar%4==0:L+=[('pauke',38,o+bar*4,3,118),('tuba',26,o+bar*4,3.5,100)]
            L+=st('posaune','D2+D3:3 F3+F2:1 E2+E3:2 Eb2+Eb3:2 D2+D3:6 r:2 D2+D3:3 F2+F3:1 Ab2+Ab3:2 G2+G3:2 Hb2+F3+Hb3:4 C3+G3+C4:4 D2+D3+A3:3 F2+F3:1 E2+E3:2 Eb2+Eb3:2 Eb2+Hb2+Eb3+Gb3:4 D2+A2+D3+F3:4',98,o)
            L+=st('horn','r:8 A3:3 Hb3:1 A3:2 Ab3:2 A3:4 D4:4 D4+F4:4 E4+G4:4 A4:3 Hb4:1 A4:2 Ab4:2 Gb4+Hb4:4 F4+A4:4',92,o)
            L+=st('chor','D3+A3+D4:8 D3+F3+A3+D4:4 Eb3+Gb3+Hb3+Eb4:4 D3+A3+D4+F4:8 Hb2+F3+Hb3+D4:4 C3+G3+C4+E4:4 D3+A3+D4+F4:8 Eb3+Hb3+Eb4+Gb4:4 D3+A3+D4+F4:4',96,o)
            return L+st('tremolo','D5+F5:8 D5+F5:4 Eb5+Gb5:4 A5+F5:8 Hb5+F5:4 C6+G5:4 D6+A5:8 Hb5+Gb5:4 A5+F5:4',58,o)
        return b,0,48,f
    if name=='verlust':# danach: ein einzelnes Cello
        return .95,0,16,lambda o:st('cello','D3:3 E3:1 F3:3 D3:1 Hb2:3 C3:1 A2:4',84,o)+st('sanft','D2+A2+D3+F3:4 D2+Hb2+D3+F3:4 G2+D3+G3+Hb3:4 A2+E3+A3+C#4:4',50,o)+st('summen','r:4 F4:2 E4:2 D4:4 C#4:4',42,o)
    if name=='morgen': # Licht
        return .8,0,24,lambda o:st('sanft','D3+A3+F#4:4 G2+D3+H3+G4:4 D3+A3+F#4:4 A2+E3+C#4+A4:4 H2+F#3+D4:4 G2+D3+H3+D4:2 A2+E3+C#4:2',56,o)+st('harfe','D3:1 A3:1 D4:1 F#4:1 G2:1 D3:1 G3:1 H3:1 D3:1 A3:1 D4:1 F#4:1 A2:1 E3:1 A3:1 C#4:1 H2:1 F#3:1 H3:1 D4:1 G2:1 D3:1 A2:1 E3:1',54,o)+st('oboe','r:2 F#4:1 A4:1 H4:3 A4:1 F#4:2 E4:1 D4:1 E4:4 r:1 D4:1 F#4:1 A4:1 G4:2 E4:2',60,o)
    if name=='wald':   # Roffelheim bei Nacht: wachsam, nah am Boden
        return .6,0,24,lambda o:st('pizz','E2:1 r:.5 H2:.5 E3:1 r:1 E2:1 r:.5 H2:.5 G3:1 F#3:1',74,o,3)+st('streicher','E3+H3:8 E3+C4:8 D3+H3:4 D#3+H3:4',40,o)+st('floete','r:2 E4:1 G4:1 F#4:2.5 E4:.5 H3:5 r:2 G4:1 A4:1 H4:2.5 G4:.5 F#4:3 D#4:2',56,o)+[('taiko',40,o+k*4+p,1,v) for k in range(6) for p,v in((0,46),(2.5,32))]
    if name=='summ':   # jemand summt beim Kräuterbinden
        return .7,0,24,lambda o:st('summen','G4:2 E4:1 G4:1.5 A4:.5 G4:1 E4:3 r:3 D4:2 E4:1 G4:1.5 E4:.5 D4:1 C4:3 r:3',86,o,1,None,.96)+st('harfe','C3:1 G3:1 E4:1 C3:1 G3:1 E4:1 A2:1 E3:1 C4:1 A2:1 E3:1 C4:1 G2:1 D3:1 H3:1 G2:1 D3:1 H3:1 C3:1 G3:1 E4:1 C3:1 G3:1 C4:1',44,o)+st('sanft','C3+G3:6 A2+E3:6 G2+D3:6 C3+G3:6',34,o)
    if name=='jagd':   # Männer mit Netzen: Anspannung ohne Blech
        def f(o):
            L=st('cello','E2:.5 E2:.5 G2:.5 E2:.5 F2:.5 E2:.5 D2:.5 E2:.5',84,o,8,[1.2,.8,1,.8,1.1,.8,1,.85],.6)+st('bass','E1:4 E1:4 C2:4 H1:4',84,o,2)+st('tremolo','E4+H4:8 E4+C5:4 D#4+H4:4 E4+H4+G5:8 F4+C5+A5:4 D#4+H4+F#5:4',60,o)
            L+=[('taiko',n,o+b*4+p,1,v) for b in range(8) for p,n,v in((0,36,108),(1.5,40,76),(2,36,92),(3,40,80),(3.5,40,70))]
            return L+st('horn','r:8 E3:3 F3:1 E3:4 r:4 E3:2 G3:2 F3:4 D#3:4',80,o)
        return .5,0,32,f
    if name=='raben':  # Morhaven: schwarzer Walzer mit Totenglocke
        return .62,0,24,lambda o:st('bass','C2:3 C2:3 Ab1:3 Ab1:3 F1:3 F1:3 G1:3 G1:3',76,o)+st('pizz','r:1 G3+Eb3:1 G3+Eb3:1 r:1 G3+Eb3:1 G3+Eb3:1 r:1 Ab3+Eb3:1 Ab3+Eb3:1 r:1 Ab3+Eb3:1 Ab3+Eb3:1 r:1 Ab3+F3:1 Ab3+F3:1 r:1 Ab3+F3:1 Ab3+F3:1 r:1 G3+D3:1 G3+D3:1 r:1 G3+H3:1 G3+H3:1',52,o)+st('bratsche','C4:2 Eb4:1 G4:2 F#4:1 Ab4:3 G4:2 Eb4:1 F4:2 Ab4:1 C5:2 H4:1 G4:3 D4:3',74,o)+st('chor','C3+G3+Eb4:6 Ab2+Eb3+C4:6 F2+C3+Ab3:6 G2+D3+H3:6',54,o)+[('glocke',48,o,8,70),('glocke',43,o+12,8,62)]
LAUT=dict(summ=-20,ruhe=-21,angst=-19,drache=-14.5,verlust=-19,morgen=-19,wald=-20,jagd=-16.5,raben=-19)
NAMEN=['summ','ruhe','angst','drache','verlust','morgen','wald','jagd','raben']
def spiel(L,b,ende):
    m=mido.MidiFile(ticks_per_beat=480);tr=mido.MidiTrack();m.tracks.append(tr);ins=sorted({x[0] for x in L});ch={i:(k if k<9 else k+1) for k,i in enumerate(ins)};ev=[]
    PAN=dict(cello=78,bass=86,bratsche=58,horn=44,posaune=82,harfe=40,floete=54,oboe=70,pauke=64,taiko=64)
    for i in ins:ev+=[(0,0,mido.Message('program_change',channel=ch[i],program=GM[i])),(0,0,mido.Message('control_change',channel=ch[i],control=10,value=PAN.get(i,64))),(0,0,mido.Message('control_change',channel=ch[i],control=91,value=70))]
    rg=np.random.default_rng(3)
    for i,n,t,d,v in L:
        if v<1:continue
        a=max(0,t*b+rg.normal(0,.006));ev+=[(a,2,mido.Message('note_on',channel=ch[i],note=int(n),velocity=int(np.clip(v+rg.normal(0,3),1,127)))),(a+d*b,1,mido.Message('note_off',channel=ch[i],note=int(n)))]
    ev.sort(key=lambda e:(e[0],e[1]));p=0;tr.append(mido.MetaMessage('set_tempo',tempo=500000))
    for t,_,g in ev:k=round(t*960);tr.append(g.copy(time=k-p));p=k
    tr.append(mido.MetaMessage('end_of_track',time=2880));m.save('/tmp/w/m.mid')
    S.run(['fluidsynth','-q','-ni','-g','.5','-r',str(R),'-o','synth.reverb.room-size=.82','-o','synth.reverb.level=.7','-o','synth.reverb.damp=.35','-o','synth.chorus.active=0','-F','/tmp/w/m.wav',SF,'/tmp/w/m.mid'],check=True,stdout=S.DEVNULL,stderr=S.DEVNULL)
    x,_=sf.read('/tmp/w/m.wav',always_2d=True);n=int(ende*R);return np.pad(x,((0,max(0,n-len(x))),(0,0)))[:n]
def rechne(name):
    b,I,L,f=stueck(name);V=f(0)
    if I:V=[(i,n,t,d,v*min(1,.35+.65*t/10)) for i,n,t,d,v in V]
    s=2.0;f0=.5;x=spiel(V+f(L)+f(2*L),b,2*L*b+s+.2);a,e=L*b+s,2*L*b+s   # Schleife läuft vom zweiten Durchgang, der Anfang bleibt einmalig
    if not I:a,e=s,L*b+s
    a,e,k=int(a*R),int(e*R),int(f0*R);w=np.linspace(0,1,k)[:,None];x=x[:e+R//5].copy();x[e-k:e]=x[e-k:e]*np.cos(w*np.pi/2)**2+x[a-k:a]*np.sin(w*np.pi/2)**2;x[e:]=x[a:a+len(x)-e]
    x*=10**((LAUT[name]-pl.Meter(R).integrated_loudness(x))/20);q=np.abs(x);x=np.where(q>.7,np.sign(x)*(.7+.25*np.tanh((q-.7)/.25)),x);return x,a/R,e/R
if __name__=='__main__':
    import json,os;Z=sys.argv[1];os.makedirs(Z,exist_ok=True);os.makedirs('/tmp/w',exist_ok=True)
    for n in sys.argv[2:] or NAMEN:
        x,a,e=rechne(n);sf.write(f'{Z}/m_{n}.wav',x,R);json.dump([round(a,4),round(e,4)],open(f'{Z}/m_{n}.json','w'));print(n,round(len(x)/R,1),'s Schleife',round(a,2),round(e,2),'Spitze',round(np.abs(x).max(),2))
