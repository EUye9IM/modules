"""用模型三角面生成装配、开孔和测试盒口预览。"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from body import body
from lid import lid
from slider import slider, place
from parameters import INSERT, TRAVEL
from build123d import Pos

S=2
img=np.full((850*S,1320*S,3),[241,245,247],dtype=np.uint8)
zbuf=np.full(img.shape[:2],-np.inf)
blue,green,orange=[119,169,205],[66,177,156],[242,149,62]
def draw(parts,eye,scale,center,target):
    eye=np.array(eye)/np.linalg.norm(eye)
    u=np.cross([0,0,1],eye);u/=np.linalg.norm(u)
    v=np.cross(eye,u)
    for part,col in parts:
        verts,faces=part.tessellate(.015,.12)
        pts=np.array([tuple(i) for i in verts])-target
        proj=pts@np.array([u,-v,eye]).T*scale*S
        proj[:,:2]+=np.array(center)*S
        for tri in faces:
            a,b,c=pts[list(tri)]
            n=np.cross(b-a,c-a); n/=max(np.linalg.norm(n),1e-15)
            if n@eye<=0:continue
            a,b,c=proj[list(tri)]
            x0,y0=np.maximum(0,np.floor(np.minimum(np.minimum(a,b),c)[:2]).astype(int))
            x1,y1=np.minimum(img.shape[:2][::-1],np.ceil(np.maximum(np.maximum(a,b),c)[:2]).astype(int)+1)
            if x0>=x1 or y0>=y1:continue
            y,x=np.ogrid[y0:y1,x0:x1];x=x-a[0];y=y-a[1];b-=a;c-=a
            det=b[0]*c[1]-b[1]*c[0]
            if abs(det)<1e-10:continue
            s=(x*c[1]-y*c[0])/det;t=(y*b[0]-x*b[1])/det
            d=a[2]+s*b[2]+t*c[2];z=zbuf[y0:y1,x0:x1]
            mask=(s>=-1e-7)&(t>=-1e-7)&(s+t<=1.0000001)&(d>z)
            z[mask]=d[mask]
            img[y0:y1,x0:x1][mask]=np.clip(np.array(col)*(.53+.48*max(0,n@[-.32,-.55,.77])+.14*(n@eye)),0,255)

b,l,t=body(),lid(),slider()
test=body(True)
draw([(b,blue),(l,blue),(place(t),orange)],[.76,-1,.76],5.7,(310,447),(0,0,-51))
draw([(test,blue),(l,green),(place(t,TRAVEL),orange)],[.12,-.35,2.1],6.7,(947,243),(0,0,0))
slide=Pos(-INSERT,0,6)
draw([(test,blue),(slide*l,green),(slide*place(t),orange)],[.36,-1,1.5],5.1,(931,666),(-20,0,-3))
im=Image.fromarray(img).resize((1320,850),Image.Resampling.LANCZOS)
d=ImageDraw.Draw(im);font=ImageFont.load_default(size=22)
for p,text in [((50,22),'01   V5.3 A   /   CLOSED'),((659,22),'02   OPEN   /   6 mm'),((659,447),'03   REFILL   /   40 mm LEFT + LIFT')]:d.text(p,text,font=font,fill='#193e50')
im.save(Path(__file__).parent/'output'/'preview.png')
