from spiel import *
G=dict(geh1=('69_01-walk-forward',.8),geh2=('07_12-brisk-walk',1.1),geh5=('08_05-walk-stride',1.),geh6=('82_12-happy-or-fast-walk-forward',1.),geh7=('132_17-walk-fast',1.2),lauf1=('09_01-run',2.7),lauf2=('143_42-run',2.7))
I=dict(steh1=('111_28-standing-still',(300,540)),steh2=('137_28-normal-wait',(360,660)),steh3=('137_23-graceful-lady-wait',(360,660)),alt=('137_32-old-man-wait',(360,660)),red=('18_08-conversation-explain-with-hand-gestures-2-subjec',(420,900)))
A=dict(geh1='schlendern',geh2='zuegig',geh5='weit',geh6='munter',geh7='eilig',lauf1='lauf1',lauf2='lauf2',steh1='steh1',steh2='steh2',steh3='steh3',alt='stehalt',red='reden')
K=[];D=b''
for k,x in list(G.items())+list(I.items()):
    idle=k in I
    if idle: P,b=finde(x[0],x[1],0,9,idle=True);q,y,T,v=schleife(P,b[1],b[2],max(8,int((b[2]-b[1])/60*5)),True,40)
    else: P,b=finde(x[0],(30,56) if 'lauf' in k else (44,84),x[1],9 if 'lauf' in k else 3);q,y,T,v=schleife(P,b[1],b[2],24)
    if not idle: # Links und rechts gleich weit: Gang symmetrisch halten, Körper nicht schief
        y[:,0]-=y[:,0].mean()
    a=np.concatenate([np.round(np.clip(q.reshape(len(q),-1),-1,1)*32767),np.round(np.clip(y,-3,3)*10000)],1).astype('<i2');K.append((A[k],len(q),round(T,3),round(v,3)));D+=a.tobytes();print(K[-1],'fehler',round(b[0],3))
s='''// Echte Bewegungen für alle Menschen: Gehen, Laufen, Stehen und Reden als Schleifen, umgerechnet auf die 15 großen Knochen (siehe r3m.js, menschlich).
// Aus Bewegungsaufnahmen der Carnegie Mellon University: The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.
// Je Bild 15 Drehungen (x,y,z,w) und der Ort der Hüfte in Beinlängen; T Sekunden je Schleife, v Beinlängen je Sekunde. Gebaut mit werkzeuge/bewegung/schreibe.py
(()=>{const K=%s,b=atob('%s'),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);const D=new Int16Array(u.buffer),B={};let o=0;
for(const [n,N,T,v] of K){B[n]={N,T,v,d:D.subarray(o,o+N*63)};o+=N*63;}window.BEWEG=B;})();
'''%(json.dumps(K,separators=(',',':')),base64.b64encode(D).decode())
open('/home/user/Aschenkrone/bewegung.js','w').write(s);print(len(s))
