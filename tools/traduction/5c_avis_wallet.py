# Wallet p1 (DE) : remplace l avis FINAL NOTICE du frigo (suivi du bandeau rouge, inpainting + texte allemand). usage: 5c_avis_wallet.py <dossier> [images_test]
import cv2, numpy as np, json, sys
from PIL import Image, ImageDraw, ImageFont
D=sys.argv[1]
hdr={int(k):v for k,v in json.load(open(f"{D}/header.json")).items()}
# fill gaps
hdr={k:v for k,v in hdr.items() if v[3]>=60}
ks=sorted(hdr)
last=ks[-1]; a=hdr[last]; b=hdr[last-3]
for k in range(last+1,last+12):
    n=k-last; hdr[k]=[a[0]+(a[0]-b[0])/3*n, a[1]+(a[1]-b[1])/3*n, 1080-(a[0]+(a[0]-b[0])/3*n), a[3]+(a[3]-b[3])/3*n]
    if hdr[k][0]>1075: del hdr[k]; break
for a,b in zip(ks,ks[1:]):
    if b-a>4: continue
    for k in range(a+1,b):
        t=(k-a)/(b-a); hdr[k]=[hdr[a][j]*(1-t)+hdr[b][j]*t for j in range(4)]
RX,RY,RW=160,20,760
LS="/usr/share/fonts/truetype/liberation/"; MB="/home/claude/claude-tik-tok/assets/fonts/Montserrat-Black.ttf"
NAVY=(60,55,65); RED=(200,53,48)
# boxes (ref coords): exact text bounds measured on frame 189
REG={'hdr':(273,68,800,126),'rent':(235,257,542,287),'amt':(232,433,620,475),'p800':(242,524,593,621),
     'pay':(236,719,854,777),'or':(234,823,830,864),'sig':(486,1010,847,1049)}
S=2  # supersample overlay
ov=Image.new("RGBA",(1080*S,1120*S),(0,0,0,0)); d=ImageDraw.Draw(ov)
def put(parts,box,align="left",maxw=None):
    x0,y0,x1,y1=box; h=y1-y0
    # parts: list of (text,font,color); size so that cap height ≈ h
    size=200
    while True:
        fs=[ImageFont.truetype(f,size*S) for _,f,_ in parts]
        ws=[d.textbbox((0,0),t,font=F) for (t,_,_),F in zip(parts,fs)]
        H=max(b[3]-b[1] for b in ws); W=sum(b[2]-b[0] for b in ws)+ (len(parts)-1)*14*S
        if H<=h*S*1.02 and W<=(maxw or (x1-x0))*S: break
        size-=1
    x = x0*S if align=="left" else (x1*S-W if align=="right" else ((x0+x1)*S-W)/2)
    top=min(b[1] for b in ws)
    for (t,_,c),F,b in zip(parts,fs,ws):
        d.text((x-b[0], y1*S-(b[3])), t, font=F, fill=c+(255,)) if False else d.text((x-b[0], (y0*S - top) + (h*S-H)), t, font=F, fill=c+(255,))
        x+=b[2]-b[0]+14*S
put([("LETZTE MAHNUNG",MB,(250,248,248))],REG['hdr'],"center",maxw=680)
put([("MIETRÜCKSTAND",LS+"LiberationSans-Bold.ttf",NAVY)],REG['rent'],maxw=560)
put([("Offener Betrag:",LS+"LiberationSans-Bold.ttf",NAVY)],REG['amt'],maxw=600)
put([("800 €",MB,RED)],REG['p800'],maxw=520)
put([("Zahlbar bis",LS+"LiberationSans-Bold.ttf",NAVY),("FREITAG",MB,NAVY)],REG['pay'],maxw=640)
put([("sonst müssen Sie ausziehen.",LS+"LiberationSans-Bold.ttf",NAVY)],REG['or'],maxw=640)
put([("R. Price, Vermieter",LS+"LiberationSerif-Italic.ttf",(85,84,89))],REG['sig'],"right",maxw=640)
ov=np.asarray(ov.resize((1080,1120),Image.LANCZOS)).astype(np.float32)
ovbgr=ov[...,[2,1,0]]; ova=ov[...,3:]/255
pad=14
regm=np.zeros((1120,1080),np.uint8)
for k,(x0,y0,x1,y1) in REG.items():
    if k=='hdr': continue
    regm[y0-pad:y1+pad, x0-pad:x1+pad+ (40 if k=='pay' else 0)]=255
hdrm=np.zeros((1120,1080),np.uint8); hdrm[24:168,170:910]=255
cap=cv2.VideoCapture(f"{D}/video.mp4"); fps=30
out=cv2.VideoWriter(f"{D}/.pre.avi",cv2.VideoWriter_fourcc(*"FFV1"),fps,(1080,1920))
i=0; PEEK=[int(x) for x in sys.argv[2].split(",")] if len(sys.argv)>2 else None; peeks=[]
while True:
    ok,f=cap.read()
    if not ok: break
    if i in hdr:
        x,y,w,h=hdr[i]
        s=w/RW if (x>1 and x+w<1079) else h/152.0
        if x+w>=1078 and x>1:
            col=f[int(y+h):,int(x)+25:int(x)+40].max(2).max(1)
            dk=np.nonzero(col[int(300*s):]<90)[0]
            if len(dk): s=(dk[0]+int(300*s)+h)/1074.0
        if x<=1: x=x+w-RW*s   # left clipped: anchor right edge
        M=np.float32([[s,0,x-RX*s],[0,s,y-RY*s]])
        wa=lambda im,interp=cv2.INTER_LINEAR: cv2.warpAffine(im,M,(1080,1920),flags=interp)
        orig=f.copy(); fi=f.astype(int)
        R=wa(regm,cv2.INTER_NEAREST)>0; Hm=wa(hdrm,cv2.INTER_NEAREST)>0
        red=(fi[...,2]-fi[...,1])>70
        txt=(R&((fi.max(2)<225)|red)) | (Hm&(fi.min(2)>150))
        txt=cv2.dilate(txt.astype(np.uint8)*255,np.ones((7,7),np.uint8))
        ys,xs=np.nonzero(txt)
        if len(ys):
            y0,y1,x0,x1=max(ys.min()-10,0),min(ys.max()+10,1920),max(xs.min()-10,0),min(xs.max()+10,1080)
            f[y0:y1,x0:x1]=cv2.inpaint(f[y0:y1,x0:x1],txt[y0:y1,x0:x1],5,cv2.INPAINT_TELEA)
        ob=cv2.warpAffine(ovbgr,M,(1080,1920)); oa=cv2.warpAffine(ova,M,(1080,1920))[...,None]
        f=(f*(1-oa)+ob*oa).clip(0,255).astype(np.uint8)
        # keep the red pen circle drawn around FRIDAY
        payx0,payy0,payx1,payy1=REG['pay']; pm=np.zeros((1120,1080),np.uint8); pm[payy0-40:payy1+40,560:960]=255
        keep=(wa(pm,cv2.INTER_NEAREST)>0)&red
        f[keep]=orig[keep]
    if PEEK is None: out.write(f)
    elif i in PEEK: peeks.append(cv2.resize(f,(540,960)))
    if PEEK and i>max(PEEK): break
    i+=1
if PEEK: cv2.imwrite(f"{D}/notice_peek.jpg",np.hstack(peeks))
out.release()
