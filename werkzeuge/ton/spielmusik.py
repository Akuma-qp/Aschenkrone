# Musik für das Spiel (Orte, Wildnis, Dungeons, Bosse). Alles selbst geschrieben, gespielt von fluidsynth mit dem freien
# Klangsatz MuseScore_General (MIT, Teile CC0). Der Hall wird hier gerechnet. Aufruf: spielmusik.py ZIELORDNER [Name ...]
# Braucht: fluidsynth, Paket musescore-general-soundfont-lossless, ffmpeg, mido, numpy, scipy, soundfile, pyloudnorm
import sys,os,subprocess as S,tempfile,numpy as np,soundfile as sf,mido,pyloudnorm as pl
from scipy import signal as sg
SF='/usr/share/sounds/sf2/MuseScore_General_Full.sf2';R=44100
GM=dict(harfe=46,streicher=48,sanft=49,tremolo=44,pizz=45,pauke=47,chor=52,summen=53,posaune=57,tuba=58,horn=60,bass=43,cello=42,bratsche=41,geige=40,glocke=14,floete=73,blockfl=74,panfl=75,oboe=68,laute=24,taiko=116,englisch=69,fagott=70,klar=71,celesta=8,spiel=9,hackbrett=15,sitar=104,fiedel=110,waerme=89,hand=-1)
# Platz im Raum: (links/rechts 0..127, Anteil Hall)
RAUM=dict(harfe=(42,.30),streicher=(64,.42),sanft=(64,.45),tremolo=(58,.45),pizz=(56,.3),pauke=(70,.45),chor=(64,.6),summen=(64,.5),posaune=(84,.45),tuba=(80,.4),horn=(44,.55),bass=(82,.3),cello=(78,.34),bratsche=(56,.36),geige=(48,.38),glocke=(90,.65),floete=(54,.42),blockfl=(54,.38),panfl=(52,.5),oboe=(72,.4),laute=(70,.24),taiko=(64,.42),englisch=(72,.42),fagott=(76,.36),klar=(50,.38),celesta=(88,.5),spiel=(92,.5),hackbrett=(84,.3),sitar=(80,.3),fiedel=(50,.32),waerme=(64,.4),hand=(58,.25))
HALTEN={'streicher','sanft','tremolo','chor','summen','posaune','tuba','horn','bass','cello','bratsche','geige','floete','blockfl','panfl','oboe','englisch','fagott','klar','fiedel','waerme'}
ST=dict(C=0,D=2,E=4,F=5,G=7,A=9,H=11)
def ton(k):
    v=ST[k[0]];i=1
    while k[i] in '#b':v+=1 if k[i]=='#' else -1;i+=1
    return 12*(int(k[i:])+1)+v
ART={'':(0,4,7),'m':(0,3,7),'s':(0,5,7),'2':(0,2,7),'7':(0,4,7,10),'m7':(0,3,7,10),'M7':(0,4,7,11),'o':(0,3,6),'5':(0,7,12)}
def akk(s):
    s,_,b=s.partition('/');i=2 if len(s)>1 and s[1] in '#b' else 1;g=(ST[s[0]]+{'#':1,'b':-1}.get(s[1:2],0))%12
    bb=g if not b else (ST[b[0]]+{'#':1,'b':-1}.get(b[1:2],0))%12
    return g,[(g+x)%12 for x in ART[s[i:]]],bb
class Stueck:
    """Takte nacheinander: teil(Akkorde, Schichten...) hängt einen Abschnitt an. Zeit in Schlägen"""
    def __init__(s,tempo,takt,schluss=3):s.b=60/tempo;s.T=takt;s.t=0;s.N=[];s.enden=[];s.schluss=schluss;s.warn=[]
    def teil(s,ak,*L):
        ak=[akk(a) for a in ak.split()]
        for f in L:f(s,ak)
        s.t+=len(ak)*s.T;s.enden.append(s.t);return s
    def n(s,i,p,t,d,v):s.N.append((i,int(p),s.t+t,d,v))
def flaeche(i,v,mitte=58,st=3,binde=True):   # liegende Akkorde mit kleinen Schritten von einem zum nächsten
    def f(s,ak):
        alt=None;halt={}
        for k,(g,tn,b) in enumerate(ak):
            best=None
            for u in range(mitte-10,mitte+5):
                if u%12 not in tn:continue
                V=[u];p=u
                while len(V)<st:
                    p+=1
                    if p%12 in tn:V.append(p)
                c=abs(np.mean(V)-mitte)*.6+(sum(abs(a-c_) for a,c_ in zip(V,alt)) if alt else 0)
                if best is None or c<best[0]:best=(c,V)
            V=alt=best[1];neu={}
            for p in V:
                if binde and p in halt:a=halt[p]
                else:a=k
                neu[p]=a
            for p,a in halt.items():
                if p not in neu:s.n(i,p,a*s.T,(k-a)*s.T+.12,v)
            halt=neu
        for p,a in halt.items():s.n(i,p,a*s.T,(len(ak)-a)*s.T+.12,v)
    return f
def grund(i,v,lage=38,muster='0:0:1',akz=1):   # Bass. Muster: Schlag:Halbtöne über Grundton:Länge als Anteil des Takts
    M=[[float(x) for x in m.split(':')] for m in muster.split()]
    def f(s,ak):
        for k,(g,tn,b) in enumerate(ak):
            p=lage-6+(b-(lage-6))%12
            for a,h,d in M:s.n(i,p+h,k*s.T+a,d*s.T,v*(1 if a==0 else .82))
    return f
def zupf(i,v,muster,lage=50,nach=1.6,jede=1):   # gebrochene Akkorde: Nummern der Akkordtöne von unten, '-' = Pause, '+' verbindet
    M=muster.split()
    def f(s,ak):
        st=s.T/len(M)
        for k,(g,tn,b) in enumerate(ak):
            if k%jede:continue
            L=[p for p in range(lage,lage+40) if p%12 in tn];u=next(j for j,p in enumerate(L) if p%12==g);u=0 if u>1 else u
            for j,m in enumerate(M):
                if m=='-':continue
                for q in m.split('+'):s.n(i,L[u+int(q)],k*s.T+j*st+(.02*int(q) if '+' in m else 0),max(st*nach,.4),v*(1.12 if j==0 else .9 if j%2 else 1))
    return f
def lied(i,v,r,okt=0,leg=.97,ab=0,pruef=True):   # Melodie 'D4:2 A4:1 r:1'
    def f(s,ak):
        t=ab;W=r.split();hs=[ton(w.split(':')[0]) for w in W if w[0]!='r'];lo,hi=min(hs),max(hs)+1
        for w in W:
            k,d=w.split(':');d=float(d)
            if k!='r':
                for z in k.split('+'):
                    p=ton(z);s.n(i,p+12*okt,t,d*leg,v*(.9+.16*(p-lo)/(hi-lo)))
                    kt=int(t//s.T)
                    if pruef and kt<len(ak) and d>=s.T/2.01 and p%12 not in ak[kt][1]:s.warn.append(f'{k} Takt {kt+1}')
            t+=d
        if abs(t-len(ak)*s.T)>.01 and pruef:s.warn.append(f'Länge {t} statt {len(ak)*s.T}')
    return f
def schlag(i,muster,v=1,jede=1):   # 'Schlag:Ton:Stärke'
    M=[[float(x) for x in m.split(':')] for m in muster.split()]
    def f(s,ak):
        for k in range(0,len(ak),jede):
            for a,p,w in M:s.n(i,p,k*s.T+a,.5,w*v)
    return f
def einz(i,v,r):   # einzelne Töne 'Takt:Schlag:Ton:Länge'
    def f(s,ak):
        for w in r.split():a,b,p,d=w.split(':');s.n(i,ton(p),float(a)*s.T+float(b),float(d),v)
    return f
P={}
def stueck(f):P[f.__name__]=f;return f
KRONE='D4:2 A4:2 G4:1 A4:1 F4:2 D4:1.5 E4:.5 F4:2 F4:1 G4:1 A4:2 Hb4:2 A4:1 G4:1 A4:2 F4:2 G4:1 F4:1 D4:2 E4:3 r:1'
@stueck
def titel():   # Kronenthema, es kehrt in anderen Stücken wieder
    a='Dm Dm Hb F Gm Dm Hb A'
    return Stueck(69,4,4).teil('D5 D5',flaeche('sanft',42,50,2),einz('glocke',40,'0:0:D4:8')).teil(a,lied('horn',66,KRONE),flaeche('sanft',46,53),grund('bass',44),zupf('harfe',38,'0 2 3 4 5 4 3 2',45)).teil('F C Dm Hb F C Gm A',lied('streicher',66,'C5:2 A4:1 C5:1 G4:3 E4:1 F4:1 G4:1 A4:2 D5:2 C5:1 Hb4:1 A4:2 C5:2 E5:2 D5:1 C5:1 D5:2 Hb4:1 G4:1 A4:4'),flaeche('chor',50,55),grund('cello',62),grund('bass',54,30),zupf('harfe',46,'0 2 3 5 6 5 3 2',45)).teil(a,lied('streicher',78,KRONE,1),lied('horn',66,KRONE),flaeche('chor',62,57,4),flaeche('streicher',54,53),grund('bass',66,30),grund('posaune',48,42),schlag('pauke','0:38:62 3:38:34 3.5:38:44',1,2),zupf('harfe',46,'0 2 3 5 6 5 3 2',45)).teil('Dm Hb/D D5 D5',lied('floete',50,'A4:2 D5:2 D5:4 A4:4 r:4'),flaeche('sanft',46,53),zupf('harfe',38,'0 2 3 4 5 4 3 2',45,1.6,2),grund('bass',44))
@stueck
def dorf():   # Eichenhain bei Tag: hell, gemütlich, drei Viertel
    m='A4:1 D5:1 C#5:1 D5:2 A4:1 H4:1.5 A4:.5 G4:1 A4:3 F#4:1 A4:1 G4:1 F#4:2 D4:1 E4:1 F#4:1 G4:1 E4:3'
    m2=m.rsplit(' ',4)[0]+' E4:1 G4:1 C#4:1 D4:3'
    z='0 2 3 4 3 2'
    return Stueck(96,3).teil('D G/D D A',zupf('laute',56,z,45),flaeche('sanft',30,57)).teil('D D G D D Hm G A',lied('blockfl',58,m),zupf('laute',56,z,45),flaeche('sanft',34,57)).teil('D D G D D Hm A D',lied('blockfl',58,m2),lied('oboe',40,'r:3 F#4:3 D4:3 F#4:3 D4:3 D4:3 C#4:3 D4:3'),zupf('laute',56,z,45),flaeche('sanft',40,57),grund('cello',48)).teil('G A F#m Hm G D Em A',lied('geige',56,'H4:2 D5:1 C#5:2 A4:1 A4:1.5 H4:.5 C#5:1 D5:3 H4:1 D5:1 G5:1 F#5:2 D5:1 E5:1.5 D5:.5 H4:1 A4:3'),zupf('harfe',48,'0 2 4 5 4 2',45),flaeche('sanft',44,57),grund('cello',52)).teil('D D G D D Hm A D',lied('geige',58,m2),lied('blockfl',46,m2,0),zupf('laute',56,z,45),zupf('harfe',38,'5 - 4 - 3 -',50),flaeche('sanft',44,57),grund('cello',54,38,'0:0:.6 2:7:.3')).teil('G D A D D',lied('oboe',46,'r:1 D5:1 H4:1 A4:3 E4:2 C#4:1 D4:3 r:3'),zupf('laute',50,z,45),flaeche('sanft',38,57))
@stueck
def markt():   # zweites Lied der Stadt: wärmer, Cello und Klarinette
    z='0 2 3 2 4 2 3 2'
    m='C5:1.5 A4:.5 F4:1 A4:1 G4:2 E4:1 C4:1 D4:1 F4:1 Hb4:1.5 A4:.5 A4:2 G4:2 F4:1 A4:1 C5:1 D5:1 D5:1 C5:1 Hb4:1 F4:1 G4:1.5 A4:.5 G4:1 E4:1 F4:3 r:1'
    return Stueck(84,4).teil('F C/E',zupf('harfe',46,z,46),flaeche('sanft',32,57)).teil('F C Hb F/A F Hb C F',lied('cello',66,m,-1),zupf('laute',50,z,46),flaeche('sanft',34,60)).teil('F C Hb F/A F Hb C F',lied('klar',52,m),lied('cello',48,'F3:4 E3:4 D3:4 C3:4 A3:4 Hb3:4 C4:4 A3:4'),zupf('laute',50,z,46),flaeche('sanft',40,60)).teil('Dm Am Hb F Gm Dm Hb C',lied('oboe',52,'D5:2 F5:1 E5:1 C5:3 A4:1 Hb4:1 C5:1 D5:2 C5:3 r:1 Hb4:1.5 A4:.5 G4:1 Hb4:1 A4:2 D5:2 D5:1 C5:1 Hb4:2 C5:4'),zupf('harfe',46,'0 2 3 4 5 4 3 2',45),flaeche('sanft',46,58),grund('cello',50)).teil('F C Hb F/A F Hb C F',lied('floete',50,m),lied('cello',50,m,-1),zupf('harfe',44,'0 2 3 4 5 4 3 2',46),flaeche('sanft',44,60),grund('bass',46)).teil('Hb F Fs F',zupf('harfe',40,z,46),flaeche('sanft',36,57),lied('klar',42,'D5:2 Hb4:2 A4:4 G4:2 F4:2 F4:4',pruef=False))
@stueck
def nacht():   # Stadt bei Nacht: Wiegenlied, das Kronenthema in Dur
    return Stueck(60,4,4).teil('D M7 D'.replace('M7','GM7'),zupf('harfe',44,'0 2 3 4 5 4 3 2',45),flaeche('sanft',28,57)).teil('D D Hm F#m G D G A',lied('floete',46,'D4:2 A4:2 G4:1 A4:1 F#4:2 D4:1.5 E4:.5 F#4:2 F#4:1 G#4:1 A4:2 H4:2 A4:1 G4:1 A4:2 F#4:2 G4:1 F#4:1 D4:2 E4:3 r:1',pruef=False),zupf('harfe',42,'0 2 3 4 5 4 3 2',45),flaeche('sanft',32,57)).teil('Hm G D A Hm G Em A',lied('cello',54,'D4:2 C#4:1 H3:1 H3:3 G3:1 A3:1 D4:1 F#4:2 E4:4 D4:2 F#4:1 D4:1 D4:3 H3:1 G3:1 H3:1 E4:2 C#4:3 r:1'),zupf('harfe',42,'0 2 3 4 5 4 3 2',45),flaeche('summen',34,58),flaeche('sanft',32,54)).teil('D GM7 D D',lied('celesta',38,'A4:2 D5:2 F#5:4 D5:4 r:4',pruef=False),zupf('harfe',38,'0 2 3 4 5 - - -',45),flaeche('sanft',30,57))
@stueck
def haus():   # am Herd: eine Laute, später ein Cello dazu
    z='0 2 3 4 3 2'
    return Stueck(80,3).teil('G C/G G D',zupf('laute',56,z,43)).teil('G Em C D G Em Am D',lied('laute',70,'H4:2 D5:1 H4:3 C5:1 H4:1 G4:1 A4:3 H4:1 D5:1 G5:1 E5:3 C5:1 H4:1 A4:1 A4:3'),zupf('laute',42,z,43)).teil('C G Am Em C G D G',lied('cello',56,'E4:2 C4:1 D4:3 C4:1 H3:1 A3:1 H3:3 C4:1 D4:1 E4:1 D4:2 H3:1 A3:1.5 H3:.5 C4:1 H3:3',pruef=False),zupf('laute',50,z,43),flaeche('sanft',26,55)).teil('G Em C D G C D G G',lied('laute',66,'H4:2 D5:1 H4:3 C5:1 H4:1 G4:1 A4:3 H4:1 A4:1 G4:1 E4:3 F#4:1 A4:1 F#4:1 G4:3 r:3'),zupf('laute',42,z,43),lied('cello',40,'G3:3 G3:3 E3:3 F#3:3 G3:3 E3:3 D3:3 G3:6'),flaeche('sanft',26,55))
@stueck
def weite():   # Wiesen und Wälder bei Tag: schön, aber man ist allein und nicht mehr sicher
    z='0 2 3 4 5 4 3 2'
    return Stueck(72,4,4).teil('D5 D5',flaeche('sanft',38,54,3),einz('horn',44,'0:2:A3:2 1:0:D4:3')).teil('Dm C G/H Dm Dm C Hb C',lied('englisch',58,'A4:3 G4:1 E4:2 G4:2 D4:1 G4:1 H4:2 A4:4 D5:2 C5:1 A4:1 G4:2 E4:2 F4:1 G4:1 D4:2 E4:3 r:1'),zupf('harfe',40,z,45),flaeche('sanft',42,55)).teil('F C Dm Am Hb F Gm Am',lied('streicher',56,'A4:2 C5:2 G4:3 E4:1 F4:1 A4:1 D5:2 C5:3 A4:1 Hb4:1 D5:1 F5:2 E5:1 C5:3 D5:2 Hb4:1 A4:1 A4:4',pruef=False),zupf('harfe',44,z,45),flaeche('sanft',44,55),grund('cello',56),lied('horn',42,'F3:4 E3:4 F3:4 E3:4 D3:4 F3:4 G3:4 E3:4',1)).teil('Dm C G/H Dm Hb C Dm D5',lied('floete',54,'A4:3 G4:1 E4:2 G4:2 D4:1 G4:1 H4:2 A4:4 F4:1 G4:1 D5:2 E5:1 D5:1 C5:2 D5:4 r:4'),lied('bratsche',44,'F4:4 E4:4 D4:4 F4:4 D4:4 E4:4 F4:4 D4:4'),zupf('harfe',40,z,45),flaeche('sanft',42,55),grund('cello',46),schlag('taiko','0:36:36 2.5:36:20',1,2)).teil('D5 D5 D5',flaeche('sanft',34,54),einz('horn',38,'0:0:A3:3 1:0:D4:4'),zupf('harfe',32,'0 2 3 - - - - -',45))
@stueck
def wildnacht():   # draußen nachts: etwas ist hier
    return Stueck(58,4,4).teil('D5 D5',grund('bass',56,26),einz('tremolo',34,'1:0:D5:4 1:2:Eb5:2')).teil('Dm Dm Eb/D Dm Dm Ab/D Gm/D A',lied('fagott',54,'D3:2 A3:2 G3:1 A3:1 F3:2 Eb3:3 D3:1 D3:4 F3:2 A3:2 Ab3:3 G3:1 G3:1 F3:1 D3:2 E3:4'),flaeche('tremolo',34,57),grund('bass',54,26),schlag('taiko','0:36:44 .5:36:26',1,2)).teil('Dm Eb Dm Ab Gm Eb A A',lied('panfl',50,'r:1 A4:1 D5:2 Hb4:3 G4:1 A4:4 r:1 C5:1 Eb5:2 D5:3 Hb4:1 G4:2 Hb4:2 A4:3 G4:1 E4:4'),flaeche('chor',34,52),flaeche('sanft',34,55),grund('cello',46),schlag('taiko','0:36:48 .5:36:28 3:36:22',1,2),einz('glocke',30,'0:0:D4:6 4:0:G3:6')).teil('Dm Eb/D D5 D5',flaeche('tremolo',28,57),grund('bass',50,26),einz('klar',38,'0:0:A3:3 1:0:Hb3:3 2:0:A3:4'))
@stueck
def fell():   # Roffelheim: Holz, Flöten, Handtrommeln, nah am Boden
    h='0:64:54 1:63:30 1.5:62:40 2:64:44 2.5:63:30 3:62:42 3.5:63:26';z='0 - 2 3 - 2 4 3'
    m='E5:1 D5:.5 H4:.5 A4:1 H4:1 G4:2 E4:2 A4:1 H4:.5 D5:.5 H4:2 A4:3 r:1 G4:1 A4:.5 H4:.5 D5:1 H4:1 E5:2 D5:1 H4:1 A4:1 G4:1 F#4:1 D4:1 E4:3 r:1'
    return Stueck(88,4).teil('Em Em',schlag('hand',h),zupf('pizz',54,z,40)).teil('Em C G D G Em D Em',lied('panfl',58,m,pruef=False),schlag('hand',h),zupf('pizz',54,z,40),flaeche('sanft',28,55)).teil('Am Em C G Am Em H7 Em',lied('klar',52,'A4:1 C5:1 E5:2 D5:1 H4:1 G4:2 E4:1 G4:1 C5:2 H4:3 A4:1 C5:1.5 H4:.5 A4:1 E4:1 G4:2 H4:2 A4:1 F#4:1 D#4:2 E4:4'),schlag('hand',h),zupf('laute',50,'0 2 3 4 3 2 4 3',43),flaeche('sanft',36,55),grund('cello',46)).teil('Em C G D G Em D Em',lied('panfl',56,m,pruef=False),lied('summen',50,'H3:4 C4:4 H3:4 A3:4 H3:4 H3:4 A3:4 H3:4'),schlag('hand',h),schlag('taiko','0:38:50 2.5:38:32'),zupf('laute',50,'0 2 3 4 3 2 4 3',43),flaeche('sanft',36,55),grund('bass',46,30)).teil('C D Em Em',lied('blockfl',46,'E4:2 G4:2 F#4:2 A4:2 H4:4 r:4'),schlag('hand',h,.7,2),zupf('pizz',46,z,40),flaeche('sanft',32,55))
@stueck
def frost():   # Schnee und Gipfel: weit, kalt, still
    return Stueck(60,4,4).teil('Em Em',flaeche('streicher',28,71),einz('celesta',44,'0:1:E5:3 0:2:H5:3 1:1:F#5:3 1:2:H5:3')).teil('Em C G D Em C Am H',lied('horn',48,'E4:3 F#4:1 G4:2 E4:2 D4:3 H3:1 A3:4 H3:2 E4:2 G4:3 F#4:1 E4:2 C4:2 D#4:4'),flaeche('streicher',34,67),zupf('celesta',34,'- 3 - 5 - 4 - 6',52,2),grund('bass',40,30)).teil('C G D Em C G Am H',lied('geige',50,'G5:3 F#5:1 D5:4 A4:1 D5:1 F#5:2 E5:3 H4:1 C5:1 E5:1 G5:2 D5:3 H4:1 C5:2 A4:2 H4:4'),flaeche('chor',42,60),flaeche('sanft',40,55),grund('cello',48),zupf('harfe',38,'0 2 3 4 5 6 5 4',45)).teil('Em C G D Em C Em',lied('chor',48,'E4:3 F#4:1 G4:2 E4:2 D4:3 H3:1 A3:4 H3:2 E4:2 G4:3 F#4:1 E4:4'),flaeche('streicher',32,71),zupf('celesta',34,'- 3 - 5 - 4 - 6',52,2),grund('bass',40,30))
@stueck
def wueste():   # Dünen: lange Linien über einem Liegeton
    return Stueck(66,4,4).teil('D5 D5',flaeche('waerme',40,50,2),einz('sitar',48,'0:0:D3:3 0:1.5:A3:2 1:0:D4:3')).teil('D D Eb D Cm D Eb D',lied('englisch',58,'A4:3 Hb4:.5 A4:.5 F#4:2 Eb4:1 D4:1 G4:3 F#4:.5 G4:.5 A4:4 C5:2 Hb4:1 G4:1 A4:1.5 G4:.5 F#4:2 Eb4:1 F#4:1 G4:2 D4:4'),flaeche('waerme',40,50,2),grund('bass',40,26),schlag('hand','0:64:40 2.5:63:22 3:64:28',1,2)).teil('Gm D Cm D Gm Eb D D',lied('geige',50,'D5:2 C5:1 Hb4:1 A4:3 F#4:1 G4:1 C5:1 Eb5:2 D5:4 Hb4:1 D5:1 G5:2 Eb5:2 D5:1 C5:1 D5:1 C5:.5 Hb4:.5 A4:1 F#4:1 D4:4',pruef=False),flaeche('sanft',38,55),grund('cello',48),zupf('sitar',38,'0 - 2 - 3 - 2 -',48),schlag('hand','0:64:46 1:63:24 1.5:63:28 2.5:64:36 3.5:63:26')).teil('D Eb D D5',lied('englisch',50,'A4:3 F#4:1 G4:2 Eb4:2 D4:4 r:4'),flaeche('waerme',38,50,2),einz('sitar',42,'0:0:D3:3 2:0:D3:3 2:1:A3:3 2:2:D4:4'),schlag('hand','0:64:36 2.5:63:20',1,2))
@stueck
def basar():   # Städte in der Wüste: Trommeln, Laute, Hackbrett
    h='0:64:62 1:63:34 1.5:64:46 2:62:36 3:64:52 3.5:63:34';z='0 2 3 2 4 3 2 3'
    m='D5:1 Eb5:.5 D5:.5 C5:1 Hb4:1 A4:2 F#4:1 A4:1 Hb4:.5 C5:.5 Hb4:1 A4:1 G4:1 A4:3 r:1 G4:1 A4:.5 Hb4:.5 C5:1 Eb5:1 D5:2 A4:2 Hb4:1 A4:.5 G4:.5 F#4:1 Eb4:1 D4:3 r:1'
    return Stueck(100,4).teil('D D',schlag('hand',h),zupf('laute',54,z,45)).teil('D D Gm D Cm D Eb D',lied('hackbrett',60,m,pruef=False),schlag('hand',h),zupf('laute',52,z,45),grund('bass',46,38)).teil('Gm D Cm D Gm Cm D D',lied('klar',54,'D5:1.5 C5:.5 Hb4:1 D5:1 A4:3 F#4:1 G4:1 C5:1 Eb5:1 C5:1 D5:4 Hb4:1 D5:1 G5:1 F5:1 Eb5:2 C5:2 D5:1 C5:.5 Hb4:.5 A4:1 G4:1 F#4:4',pruef=False),schlag('hand',h),zupf('laute',52,z,45),flaeche('sanft',38,55),grund('cello',52)).teil('D D Gm D Cm D Eb D',lied('geige',54,m,pruef=False),lied('hackbrett',50,m,pruef=False),schlag('hand',h),schlag('taiko','0:38:48 1.5:38:30 3:38:40'),zupf('laute',52,z,45),flaeche('sanft',38,55),grund('bass',50,38)).teil('Gm Eb D D',lied('klar',46,'G4:2 Hb4:2 G4:2 Eb4:2 D4:4 r:4'),schlag('hand',h,.75),zupf('laute',46,z,45),flaeche('sanft',34,55))
@stueck
def moor():   # Sumpf, Nebel, Düsterwald: Morhavens Wildnis
    return Stueck(54,4,4).teil('C5 C5',grund('bass',54,24),einz('glocke',36,'0:0:C4:8'),einz('chor',30,'1:0:G3:4')).teil('Cm Ab Fm G Cm Ab Db G',lied('klar',54,'G4:2 Eb4:1 D4:1 C4:3 Eb4:1 Ab4:2 G4:1 F4:1 G4:3 r:1 C5:2 H4:1 G4:1 Ab4:3 Eb4:1 F4:2 Db4:2 D4:4'),flaeche('sanft',36,53),grund('cello',46),zupf('harfe',34,'0 - 3 - 4 - 3 -',43)).teil('Fm Cm Db Ab Fm Cm Db G',lied('bratsche',56,'C5:2 Ab4:2 G4:3 Eb4:1 F4:1 Ab4:1 Db5:2 C5:4 Ab4:2 F4:1 Ab4:1 G4:2 C5:2 Db5:2 Ab4:1 F4:1 G4:4'),flaeche('chor',40,55),flaeche('sanft',34,50),grund('bass',48,28),einz('glocke',32,'0:0:F3:8 4:0:F3:8')).teil('Cm Ab Cm C5',lied('klar',44,'G4:2 Eb4:2 C4:4 C4:4 r:4'),flaeche('sanft',32,53),zupf('harfe',30,'0 - 3 - 4 - - -',43),grund('bass',46,24))
@stueck
def raben():   # Morhavens Städte: schwarzer Walzer
    z='0 3+4 3+4'
    m='C5:2 D5:1 Eb5:2 C5:1 Ab4:2 C5:1 Eb5:3 F5:2 Eb5:1 D5:1 C5:1 Ab4:1 H4:2 D5:1 G4:3'
    return Stueck(100,3).teil('Cm Cm Ab G',zupf('pizz',52,z,43,.8),grund('bass',50,31),einz('glocke',32,'0:0:C4:6')).teil('Cm Cm Ab Ab Fm Fm G G',lied('bratsche',62,m,pruef=False),zupf('pizz',48,z,43,.8),grund('bass',52,31),flaeche('sanft',30,57)).teil('Cm Cm Ab Ab Fm G Cm Cm',lied('geige',56,m.rsplit(' ',6)[0]+' H4:1 D5:1 G4:1 C5:3 r:3',pruef=False),lied('cello',46,'C4:3 G3:3 Ab3:3 C4:3 Ab3:3 G3:3 Eb4:3 C4:3'),zupf('harfe',46,z,48,1),grund('bass',52,31),flaeche('sanft',38,57)).teil('Eb Hb Cm Gm Ab Eb Fm G',lied('oboe',54,'G4:2 Hb4:1 D5:3 C5:2 Eb5:1 D5:3 C5:1 Hb4:1 Ab4:1 G4:3 Ab4:1 G4:1 F4:1 G4:3'),zupf('harfe',46,'0 2 4 5 4 2',45),flaeche('sanft',42,57),grund('cello',52)).teil('Cm Cm Ab Ab Fm G Cm Cm',lied('bratsche',60,m.rsplit(' ',6)[0]+' H4:1 D5:1 G4:1 C5:3 r:3',pruef=False),flaeche('chor',44,58),zupf('pizz',50,z,43,.8),grund('bass',56,31),einz('glocke',32,'0:0:C4:6 4:0:F3:6')).teil('Ab Fm Cm Cm',lied('oboe',42,'Eb5:3 C5:3 C5:3 r:3'),zupf('pizz',42,z,43,.8),grund('bass',46,31),flaeche('sanft',30,57))
@stueck
def asche():   # Ascheland und Ödnis: Trommeln in der Ferne
    h='0:36:60 1.5:36:34 2:40:40 3.5:36:36'
    return Stueck(66,4,4).teil('E5 E5',flaeche('waerme',40,45,2),schlag('taiko',h,.7),grund('bass',50,28)).teil('Em F Em Dm Em F Dm Em',lied('cello',64,'E3:2 H3:2 A3:1 G3:1 F3:2 E3:4 F3:1 E3:1 D3:2 G3:2 H3:2 C4:2 A3:2 A3:1 G3:1 F3:2 E3:4',pruef=False),flaeche('sanft',38,50),schlag('taiko',h,.8),grund('bass',52,28)).teil('Am Em F C Am Em F H',lied('horn',60,'A3:1 C4:1 E4:2 H3:3 G3:1 A3:1 C4:1 F4:2 E4:4 C4:2 A3:1 C4:1 H3:2 E4:2 F4:1 E4:1 C4:2 D#4:4'),flaeche('chor',48,52),flaeche('tremolo',34,60),schlag('taiko',h),grund('bass',56,28),grund('tuba',42,33)).teil('Em F Em E5',lied('cello',54,'E3:2 H3:2 A3:1 G3:1 F3:2 E3:8',pruef=False),flaeche('sanft',34,50),schlag('taiko',h,.6),grund('bass',48,28))
@stueck
def gewoelbe():   # Dungeons und Höhlen: viel Stille, tiefe Streicher, ferner Chor
    return Stueck(50,4,4).teil('C5 C5',grund('bass',58,24),einz('chor',28,'1:0:C3:4 1:0:G3:4')).teil('Cm Cm Db/C Cm Cm F#o Db/C Cm',flaeche('sanft',34,48),grund('bass',54,24),einz('celesta',42,'0:2:G5:2 0:3:Eb5:2 1:1:C5:3 2:2:Ab5:2 2:3:F5:3 4:2:G5:2 4:3:Eb5:2 5:1:C5:3 6:2:F5:2 6:3:Db5:3'),einz('glocke',30,'3:2:C3:6')).teil('Ab Cm Db G Ab Cm Db G',lied('cello',50,'C4:3 Hb3:1 G3:4 Ab3:2 F3:2 G3:4 Eb4:3 C4:1 C4:2 G3:2 F3:3 Ab3:1 G3:4'),flaeche('chor',38,52),grund('bass',52,26),einz('tremolo',26,'2:0:Ab5:4 6:0:Ab5:4 3:0:G5:4 7:0:G5:4'),schlag('pauke','0:36:30 .6:36:20',1,4)).teil('Cm Db/C C5 C5',flaeche('sanft',32,48),grund('bass',54,24),einz('celesta',36,'0:2:G5:2 0:3:Eb5:2 1:1:Db5:3 2:2:C5:4'))
def kampf():   # Bosse, läuft in einer Schleife: Kronenthema als Schlachtlied
    ost='0 0 2 0 3 0 2 0';t='0:36:118 .75:40:70 1.5:40:88 2:36:106 2.75:43:70 3:40:90 3.5:40:82'
    s=Stueck(138,4)
    def tief(s,ak):
        for k,(g,tn,b) in enumerate(ak):
            p=38-5+(b-33)%12
            for j,x in enumerate((0,0,3 if (b+3)%12 in tn else 4,0,7,0,5,2)):
                for i,o,v in(('cello',0,84),('bass',-12,72),('bratsche',12,60)):s.n(i,p+o+x,k*4+j*.5,.3,v*(1.2 if j in(0,4) else .9))
    a='Dm Dm Hb F Gm Dm Hb A'
    s.teil('Dm Dm Eb Dm',tief,schlag('taiko',t),einz('horn',84,'0:0:A3:3 0:3:Hb3:1 1:0:A3:4 2:0:G3:3 2:3:Hb3:1 3:0:A3:4'),flaeche('tremolo',46,69))
    s.teil(a,tief,schlag('taiko',t),lied('horn',92,KRONE),lied('posaune',74,KRONE,-1),flaeche('tremolo',50,69))
    s.teil('F C Dm Hb Gm Eb A A',tief,schlag('taiko',t),lied('streicher',90,'C5:3 D5:1 E5:2 C5:2 D5:3 E5:1 F5:2 D5:2 G5:3 F5:1 Eb5:2 G5:2 E5:4 C#5:4'),flaeche('chor',86,57,4),grund('tuba',72,33),grund('pauke',80,38,'0:0:.5'))
    s.teil(a,tief,schlag('taiko',t),lied('streicher',92,KRONE,1),lied('horn',92,KRONE),flaeche('chor',88,60,4),lied('posaune',80,KRONE,-1),grund('tuba',74,33),grund('pauke',84,38,'0:0:.5'))
    s.teil('Dm Eb Dm A',tief,schlag('taiko','0:36:120 2:36:90 2.5:40:80 3:40:90 3.25:40:84 3.5:40:96 3.75:40:104'),flaeche('tremolo',60,72),flaeche('chor',70,55),grund('tuba',70,33));return s
P['kampf']=kampf
LAUT=dict(kampf=-16,gewoelbe=-22,wildnacht=-21,nacht=-22,haus=-22)
_ir={}
def ir(sek=3.0):
    if sek not in _ir:
        g=np.random.default_rng(5);n=int(sek*R);t=np.arange(n)/R;x=np.zeros((n,2))
        for lo,hi,T in((90,350,sek),(350,1400,sek*.9),(1400,4200,sek*.6),(4200,9000,sek*.3)):   # Höhen verklingen schneller
            x+=sg.sosfilt(sg.butter(2,(lo,hi),'bp',fs=R,output='sos'),g.normal(size=(n,2)),axis=0)*np.exp(-6.9*t/T)[:,None]
        x[:int(.022*R)]=0;k=int(.05*R);x[int(.022*R):int(.022*R)+k]*=np.linspace(0,1,k)[:,None]
        _ir[sek]=x/np.sqrt((x**2).sum(0))
    return _ir[sek]
def spiele(s,wdh=1):
    """ergibt den fertigen Klang: je Hallstufe eine Spur, dann trocken + Hall"""
    rg=np.random.default_rng(11);N=[(i,n,t+w*s.t,d,v) for w in range(wdh) for i,n,t,d,v in s.N];ende=wdh*s.t
    # Zeitverlauf: am Ende jedes Abschnitts ganz leicht langsamer, am Schluss deutlich
    g=np.arange(0,ende+40,.25);st=np.full(len(g),s.b)
    if wdh==1:
        for e in s.enden[:-1]:st*=1+.07*np.exp(-((g-e+.8)/1.1)**2)
        st*=1+.35*np.clip((g-(ende-s.T*1.5))/(s.T*1.5),0,1)
    zt=np.concatenate([[0],np.cumsum(st*.25)[:-1]]);zeit=lambda b:float(np.interp(b,g,zt))
    gruppen={}
    for x in N:gruppen.setdefault(round(RAUM[x[0]][1]*5)/5,[]).append(x)
    aus=None;n=int((zeit(ende)+(s.schluss if wdh==1 else .2)+1.5)*R);d=tempfile.mkdtemp()
    for gi,(h,L) in enumerate(gruppen.items()):
        m=mido.MidiFile(ticks_per_beat=480);tr=mido.MidiTrack();m.tracks.append(tr);ins=sorted({x[0] for x in L});fr=[c for c in range(16) if c!=9];ch={i:9 if i=='hand' else fr[k] for k,i in enumerate(ins)};ev=[]
        cc=lambda t,i,c,v:ev.append((t,0,mido.Message('control_change',channel=ch[i],control=c,value=int(np.clip(v,0,127)))))
        for i in ins:
            if i!='hand':ev.append((0,0,mido.Message('program_change',channel=ch[i],program=GM[i])))
            cc(0,i,10,RAUM[i][0]);cc(0,i,91,0);cc(0,i,93,0)
            if i in HALTEN:   # Bögen über vier Takte: an- und abschwellen
                for b in np.arange(0,ende+4,.5):cc(zeit(b),i,11,94+24*np.sin(np.pi*((b/(4*s.T))%1)))
        for i,p,t,dd,v in L:
            a=max(0,zeit(t)+rg.normal(0,.011 if i!='taiko' and wdh==1 else .004));e=max(a+.08,zeit(t+dd))
            ev+=[(a,2,mido.Message('note_on',channel=ch[i],note=p,velocity=int(np.clip(v+rg.normal(0,3),1,127)))),(e,1,mido.Message('note_off',channel=ch[i],note=p))]
        ev.sort(key=lambda e:(e[0],e[1]));q=0;tr.append(mido.MetaMessage('set_tempo',tempo=500000))
        for t,_,msg in ev:k=round(t*960);tr.append(msg.copy(time=k-q));q=k
        tr.append(mido.MetaMessage('end_of_track',time=4000));f=f'{d}/{gi}';m.save(f+'.mid')
        S.run(['fluidsynth','-q','-ni','-g','.4','-r',str(R),'-o','synth.reverb.active=0','-o','synth.chorus.active=0','-O','float','-F',f+'.wav',SF,f+'.mid'],check=True,stdout=S.DEVNULL,stderr=S.DEVNULL)
        x,_=sf.read(f+'.wav',always_2d=True);x=np.pad(x,((0,max(0,n-len(x))),(0,0)))[:n]
        x=x*(1-h*.35)+sg.fftconvolve(x,ir(),axes=0)[:n]*h*.9;aus=x if aus is None else aus+x
    S.run(['rm','-r',d]);return sg.sosfilt(sg.butter(2,32,'hp',fs=R,output='sos'),aus,axis=0),zeit
def rechne(name):
    s=P[name]();schl=None
    if name=='kampf':
        x,z=spiele(s,2);L=z(s.t);a=int(z(s.t)*R);x=x[:int((2*L+.15)*R)];k=int(.1*R);a+=0;e=int(2*L*R)
        vor=int(3*s.T*s.b*R)*0;x=x[a-int(.1*R):];schl=[.1,.1+L];f=np.linspace(0,1,k)[:,None];x[:k]*=f   # Datei = zweiter Durchgang mit Hall vom ersten, nahtlos
        x=np.concatenate([x[:int(schl[1]*R)],x[k:k+int(.1*R)]])
    else:x,z=spiele(s);k=int(3*R);x[-k:]*=np.cos(np.linspace(0,np.pi/2,k))[:,None]**2
    for _ in range(2):
        x=x*10**((LAUT.get(name,-20)-pl.Meter(R).integrated_loudness(x))/20);q=np.abs(x);x=np.where(q>.7,np.sign(x)*(.7+.25*np.tanh((q-.7)/.25)),x)
    return x,schl,s
if __name__=='__main__':
    Z=sys.argv[1];os.makedirs(Z,exist_ok=True)
    for n in sys.argv[2:] or P:
        x,schl,s=rechne(n);w=f'{Z}/{n}.wav';sf.write(w,x,R);S.run(['ffmpeg','-v','error','-y','-i',w,'-ar','32000','-c:a','libmp3lame','-b:a','80k',f'{Z}/o_{n}.mp3'],check=True);os.remove(w)
        print(n,round(len(x)/R,1),'s',schl and [round(q,3) for q in schl] or '','Spitze',round(np.abs(x).max(),2),s.warn or '',flush=True)
