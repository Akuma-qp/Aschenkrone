"""Rauschen für Gelände und Wolken"""
import numpy as np
def _h(ix,iy,s): 
    n=(ix*374761393+iy*668265263+s*1274126177)&0xffffffff;n=((n^(n>>13))*1274126177)&0xffffffff;return ((n^(n>>16))&0xffff)/65535.
def rausch2(x,y,s=0):
    x=np.asarray(x,np.float64);y=np.asarray(y,np.float64);ix=np.floor(x).astype(np.int64);iy=np.floor(y).astype(np.int64);fx=x-ix;fy=y-iy;u=fx*fx*fx*(fx*(fx*6-15)+10);v=fy*fy*fy*(fy*(fy*6-15)+10)
    return (_h(ix,iy,s)*(1-u)+_h(ix+1,iy,s)*u)*(1-v)+(_h(ix,iy+1,s)*(1-u)+_h(ix+1,iy+1,s)*u)*v
def fbm(x,y,okt=6,s=0,rau=.5,grat=False):
    a,f,r,n=1.,1.,0.,0.
    for i in range(okt):
        q=rausch2(np.asarray(x)*f+i*17.3,np.asarray(y)*f-i*9.1,s+i)
        if grat: q=1-np.abs(2*q-1);q=q*q
        r=r+a*q;n+=a;a*=rau;f*=2.03
    return r/n
