# Hellt eingebackene Schatten am Tunikasaum des Mannes auf: dort steckte früher die Hose im Stoff (siehe gurt.py). Einmal ausführen.
# Aufruf aus dem Spielordner: python3 werkzeuge/blender/saum.py
import json,struct
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
r=open('modelle/mensch.bin','rb').read();k=struct.unpack_from('<I',r,4)[0];h=json.loads(r[8:8+k]);R=np.frombuffer(r,'<i2',h['v']*14,8+k).reshape(-1,14);y=R[:,1]*h['s']/32767
im=Image.open('modelle/mensch_f.webp').convert('RGB');uv=R.view('<u2')[:,8:10]/65535*im.size;ib=np.frombuffer(r,'<u2',h['i'],8+k+28*h['v']);a,c=h['r']['tunika'][:2];T=ib[a:a+c].reshape(-1,3);saum=y[np.unique(T)].min()
m=Image.new('L',im.size);d=ImageDraw.Draw(m)
for t in T:
    if y[t].min()<saum+.14:d.polygon([tuple(uv[i]) for i in t],fill=255)
M=np.asarray(m.filter(ImageFilter.MaxFilter(5)))>0;A=np.asarray(im).astype(float);L=A.mean(2);ziel=np.where(L<150,150+.25*(L-150),L);f=np.where(M,ziel/np.maximum(L,20),1)
Image.fromarray(np.clip(A*f[...,None],0,255).astype(np.uint8)).save('modelle/mensch_f.webp',quality=90,method=6)
