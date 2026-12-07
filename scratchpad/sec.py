import re, json, sys, numpy as np
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS=None
G="C:/Program Files (x86)/Steam/steamapps/common/Victoria 3/game"
M="C:/Users/Karl Mantle/Documents/Paradox Interactive/Victoria 3/mod/v3-decentralised-world"
cen={}
for l in open(M+"/_tools/province_centroids.csv").read().split("\n")[1:]:
    if l: p,x,y,n=l.split(","); cen[int(p[1:],16)]=(int(x),int(y))
t=open(G+"/map_data/state_regions/05_north_america.txt",encoding="utf-8-sig").read()
st=[int(p,16) for p in re.findall(r"x([0-9A-F]{6})", re.search(r"STATE_ONTARIO\s*=\s*\{.*?provinces\s*=\s*\{([^}]*)\}",t,re.S).group(1))]
h=open(G+"/common/history/states/00_states.txt",encoding="utf-8-sig").read()
blk=h[h.index("s:STATE_ONTARIO"):h.index("s:STATE_QUEBEC")]
ont=set(int(p,16) for p in re.findall(r"x([0-9A-F]{6})", blk[blk.index("c:ONT"):]))
anchors=json.loads(sys.argv[1])
cols={"anglo_canadian":(219,175,81),"iroquoian":(150,60,160),"algonquian":(60,130,200),"cree":(61,170,123)}
assign={}
for p in st:
    x,y=cen[p]; assign[p]=min(((c,(x-ax)**2+(y-ay)**2) for c,al in anchors.items() for ax,ay in al),key=lambda v:v[1])[0]
img=np.asarray(Image.open(G+"/map_data/provinces.png").convert("RGB"))
x0,y0,x1,y1=1900,630,2420,1090
c=img[y0:y1,x0:x1]; key=(c[...,0].astype(np.int32)<<16)|(c[...,1].astype(np.int32)<<8)|c[...,2]
u,inv=np.unique(key,return_inverse=True)
col=np.array([cols[assign[k]] if k in assign else (215,215,205) for k in u],np.uint8)
out=col[inv.reshape(key.shape)].copy()
b=(key[1:,:]!=key[:-1,:]); out[1:][b]=(out[1:][b]*0.7).astype(np.uint8)
b=(key[:,1:]!=key[:,:-1]); out[:,1:][b]=(out[:,1:][b]*0.7).astype(np.uint8)
im=Image.fromarray(out).resize(((x1-x0)*2,(y1-y0)*2),Image.NEAREST); d=ImageDraw.Draw(im)
for p in ont:
    x,y=cen[p]; d.point([((x-x0)*2,(y-y0)*2)],fill=(0,0,0))
for cc,al in anchors.items():
    for ax,ay in al: d.ellipse([((ax-x0)*2-4,(ay-y0)*2-4),((ax-x0)*2+4,(ay-y0)*2+4)],outline=(255,255,255),width=2)
for gx in range(1950,x1,50): d.text(((gx-x0)*2+2,2),str(gx),fill=(0,0,0))
for gy in range(650,y1,50): d.text((2,(gy-y0)*2+2),str(gy),fill=(0,0,0))
im.save("sec.png")
import collections; print(collections.Counter(assign.values()), "ONT provs", len(ont), collections.Counter(assign[p] for p in ont))
