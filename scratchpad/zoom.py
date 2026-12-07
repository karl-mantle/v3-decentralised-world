import re, sys, numpy as np
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS=None
G="C:/Program Files (x86)/Steam/steamapps/common/Victoria 3/game"
M="C:/Users/Karl Mantle/Documents/Paradox Interactive/Victoria 3/mod/v3-decentralised-world"
st=open(M+"/common/history/states/00_states.txt",encoding="utf-8-sig").read()
blk=re.search(r"s:STATE_ONTARIO = \{(.*?)\n\t\}",st,re.S).group(1)
cols={"DS111":(219,175,81),"DS219":(233,116,10),"DS220":(191,118,224),"DS113":(61,170,123)}
own={}
import glob
land=set()
for f in glob.glob(G+"/map_data/state_regions/*.txt"):
    land|=set(int(p,16) for p in re.findall(r"x([0-9A-Fa-f]{6})",open(f,encoding="utf-8-sig").read()))
for t,pv in re.findall(r"country = c:(\w+)\s*owned_provinces = \{ ([^}]*) \}",blk):
    for p in pv.split(): own[int(p[1:],16)]=t
img=np.asarray(Image.open(G+"/map_data/provinces.png").convert("RGB"))
x0,y0,x1,y1=map(int,sys.argv[1:5]); S=int(sys.argv[5])
c=img[y0:y1,x0:x1]; key=(c[...,0].astype(np.int32)<<16)|(c[...,1].astype(np.int32)<<8)|c[...,2]
u,inv=np.unique(key,return_inverse=True)
col=np.array([cols[own[k]] if k in own else ((215,215,205) if k in land else (130,170,215)) for k in u],np.uint8)
out=col[inv.reshape(key.shape)].copy()
b=(key[1:,:]!=key[:-1,:]); out[1:][b]=(out[1:][b]*0.6).astype(np.uint8)
b=(key[:,1:]!=key[:,:-1]); out[:,1:][b]=(out[:,1:][b]*0.6).astype(np.uint8)
im=Image.fromarray(out).resize(((x1-x0)*S,(y1-y0)*S),Image.NEAREST); d=ImageDraw.Draw(im)
for gx in range((x0//10+1)*10,x1,10): d.line([((gx-x0)*S,0),((gx-x0)*S,(y1-y0)*S)],fill=(120,120,120)); d.text(((gx-x0)*S+2,2),str(gx),fill=(0,0,0))
for gy in range((y0//10+1)*10,y1,10): d.line([(0,(gy-y0)*S),((x1-x0)*S,(gy-y0)*S)],fill=(120,120,120)); d.text((2,(gy-y0)*S+2),str(gy),fill=(0,0,0))
im.save(sys.argv[6])
