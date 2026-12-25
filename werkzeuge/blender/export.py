# Schreibt das Modell als kompakte Binärdatei + WebP-Texturen
import sys;sys.path.insert(0,'/tmp/work/bl')
import bpy,numpy as np,pickle,json,struct
from PIL import Image,ImageFilter
from scipy.spatial import cKDTree
OUT='/home/user/Aschenkrone/modelle/'
def pack(path,parts,bones,meta,scale=2.0,shells=None):
    """parts: Liste (name,pos,nrm,tan4,uv,region,joints4,weights4,tris)"""
    vb=[];ib=[];rg={};base=0;io=0
    for n,p,nr,tg,uv,rgn,jo,we,tr in parts:
        k=len(p);a=np.zeros(k,dtype=[('p','<i2',3),('r','<i2'),('n','i1',4),('t','i1',4),('u','<u2',2),('j','u1',4),('w','u1',4)])
        a['p']=np.round(np.clip(p/scale,-1,1)*32767);a['r']=rgn;a['n'][:,:3]=np.round(nr*127);a['t']=np.round(tg*127);a['u']=np.round(np.clip(uv,0,1)*65535);a['j']=jo
        w=np.round(we*255).astype(int);w[np.arange(len(w)),w.argmax(1)]+=255-w.sum(1);a['w']=w;vb.append(a);ib.append(np.asarray(tr).ravel()+base);rg[n]=[io,len(tr)*3];base+=k;io+=len(tr)*3
    vb=np.concatenate(vb);ib=np.concatenate(ib);assert base<65536
    h=json.dumps(dict(v=base,i=len(ib),s=scale,r=rg,b=bones,**meta),separators=(',',':')).encode();h+=b' '*((4-len(h)%4)%4)
    open(path,'wb').write(b'AKM1'+struct.pack('<I',len(h))+h+vb.tobytes()+ib.astype('<u2').tobytes());print(path,base,'Punkte',len(ib)//3,'Dreiecke')
def yup(v):v=np.asarray(v);return np.stack([v[...,0],v[...,2],-v[...,1]],-1)
def top4(W):
    j=np.argsort(-W,1)[:,:4];w=np.take_along_axis(W,j,1);return j,w/w.sum(1,keepdims=True)
def split(o,flipv=True):
    """Blender-Mesh -> eindeutige Punkte mit Tangenten"""
    m=o.data;m.calc_loop_triangles();m.calc_tangents();uv=m.uv_layers[0].data;L=[];key={};T=[]
    for t in m.loop_triangles:
        r=[]
        for l in t.loops:
            lo=m.loops[l];k=(lo.vertex_index,round(uv[l].uv.x,5),round(uv[l].uv.y,5),lo.bitangent_sign)
            if k not in key:key[k]=len(L);L.append((lo.vertex_index,*m.vertices[lo.vertex_index].co,*lo.normal,*lo.tangent,lo.bitangent_sign,*uv[l].uv))
            r.append(key[k])
        T.append(r)
    a=np.array(L);return a[:,0].astype(int),a[:,1:4],a[:,4:7],a[:,7:11],a[:,11:13],np.array(T)
