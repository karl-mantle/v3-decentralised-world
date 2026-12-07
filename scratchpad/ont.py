import re, glob, sys, numpy as np
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS=None
G="C:/Program Files (x86)/Steam/steamapps/common/Victoria 3/game"
land={}; 
for f in glob.glob(G+"/map_data/state_regions/*.txt"):
    t=open(f,encoding="utf-8-sig").read()
    for m in re.finditer(r"(STATE_\w+)\s*=\s*\{.*?provinces\s*=\s*\{([^}]*)\}",t,re.S):
        for p in re.findall(r"x([0-9A-Fa-f]{6})",m.group(2)): land[int(p,16)]=m.group(1)
img=np.asarray(Image.open(G+"/map_data/provinces.png").convert("RGB"))
x0,y0,x1,y1=[int(v) for v in sys.argv[1:5]]
c=img[y0:y1,x0:x1]; key=(c[...,0].astype(np.int32)<<16)|(c[...,1].astype(np.int32)<<8)|c[...,2]
out=np.zeros(c.shape,np.uint8)+np.array([120,160,210],np.uint8)
u,inv=np.unique(key,return_inverse=True)
col=np.array([[230,60,60] if land.get(k)==sys.argv[5] else ([200,200,190] if k in land else [120,160,210]) for k in u],np.uint8)
out=col[inv.reshape(key.shape)]
# borders
b=(key[1:,:]!=key[:-1,:]); out[1:][b]=out[1:][b]//2*1+0
im=Image.fromarray(out); d=ImageDraw.Draw(im)
for gx in range((x0//50+1)*50,x1,50): d.line([(gx-x0,0),(gx-x0,y1-y0)],fill=(0,0,0)); d.text((gx-x0+2,2),str(gx),fill=(0,0,0))
for gy in range((y0//50+1)*50,y1,50): d.line([(0,gy-y0),(x1-x0,gy-y0)],fill=(0,0,0)); d.text((2,gy-y0+2),str(gy),fill=(0,0,0))
im.save(sys.argv[6]); print(im.size)
