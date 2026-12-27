#!/usr/bin/env python3
import os, glob
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance

HOME=os.path.expanduser('~')
OUT=os.path.join(HOME,'workspace/your_files/cag-instagram-covers-strong')
os.makedirs(OUT,exist_ok=True)
NAVY=(7,20,42); GOLD=(216,178,60); GOLD2=(240,205,105); WHITE=(255,255,255)
FB='/usr/share/fonts/truetype/noto/NotoKufiArabic-Black.ttf'
FS='/usr/share/fonts/truetype/noto/NotoKufiArabic-Bold.ttf'
LOGO=Image.open(os.path.join(HOME,'workspace/user/cag-group/brand/cag-logo-white-transparent.png')).convert('RGBA')
W,H=1080,1920

def find(p):
    g=glob.glob(os.path.join(HOME,'workspace/user/files',p+'*.jpg')); return g[0]

# slug, category, big line, second line, image, crop box fractions or None
POSTS=[
 ('01-kitchen-measurements','توعية','ست مقاسات','تفرق في مطبخك',find('38252AB1'),(0.075,0.295,0.925,0.765)),
 ('02-bathroom-3d','تصميم ثلاثي الأبعاد','حمام أوسع','من مساحته',os.path.join(HOME,'workspace/user/cag-group/bathroom-post/img-000.jpg'),None),
 ('03-classic-bedroom','تنفيذ','غرفة نوم','كلاسيك فاخرة',os.path.join(HOME,'workspace/user/cag-group/reels/facade-neoclassic/cover-clean.jpg'),(0,0,1,0.79)),
]

def load(path,crop):
    src=ImageOps.exif_transpose(Image.open(path).convert('RGB'))
    if crop:
        w,h=src.size
        src=src.crop((int(w*crop[0]),int(h*crop[1]),int(w*crop[2]),int(h*crop[3])))
    src=ImageEnhance.Color(src).enhance(1.08)
    src=ImageEnhance.Contrast(src).enhance(1.07)
    src=ImageEnhance.Sharpness(src).enhance(1.15)
    return src

def font(p,s): return ImageFont.truetype(p,s)
def tw(d,s,f):
    b=d.textbbox((0,0),s,font=f); return b[2]-b[0]
def fit(d,lines,start,maxw):
    s=start
    while s>60:
        f=font(FB,s)
        if all(tw(d,l,f)<=maxw for l in lines): return f,s
        s-=4
    return font(FB,s),s

def chip(d,cat,cx,cy,align='center'):
    f=font(FS,44); w=tw(d,cat,f)+76; h=80
    x=cx-w//2 if align=='center' else cx
    d.rounded_rectangle([x,cy,x+w,cy+h],radius=40,fill=GOLD)
    d.text((x+w//2,cy+h//2-5),cat,font=f,fill=NAVY,anchor='mm')
    return w,h

def logo(im,y,w=300):
    h=int(LOGO.height*w/LOGO.width)
    lg=LOGO.resize((w,h),Image.LANCZOS)
    im.paste(lg,((W-w)//2,y),lg)
    return h

def gradient(im,y0,y1,max_alpha=235):
    ov=Image.new('RGBA',(W,H),(0,0,0,0)); px=ov.load()
    for y in range(y0,y1):
        a=int(max_alpha*((y-y0)/(y1-y0))**1.35)
        for x in range(0,W,4):
            for xx in range(x,min(x+4,W)): px[xx,y]=(4,13,30,a)
    return Image.alpha_composite(im.convert('RGBA'),ov).convert('RGB')

def title_block(d,lines,cy,align='center'):
    f,s=fit(d,lines,168,960)
    lh=int(s*1.22)
    for i,l in enumerate(lines):
        col=GOLD2 if i==0 else WHITE
        x=W//2 if align=='center' else W-64
        anch='mm' if align=='center' else 'rm'
        d.text((x,cy+lh//2),l,font=f,fill=col,anchor=anch,stroke_width=5,stroke_fill=(4,13,30))
        cy+=lh
    return cy

def design_a(post):
    slug,cat,l1,l2,path,crop=post
    src=load(path,crop)
    im=ImageOps.fit(src,(W,H),Image.LANCZOS,centering=(0.5,0.42))
    im=gradient(im,600,H,252)
    # top shade for chip
    im=gradient_top(im)
    d=ImageDraw.Draw(im,'RGBA')
    chip(d,cat,W//2,300)
    # gold rule above title
    d.rounded_rectangle([W//2-70,1032,W//2+70,1046],radius=7,fill=GOLD)
    end=title_block(d,[l1,l2],1070)
    logo(im,1510,300)
    out=os.path.join(OUT,slug+'-A.jpg'); im.save(out,quality=93); return out

def gradient_top(im):
    ov=Image.new('RGBA',(W,H),(0,0,0,0)); px=ov.load()
    for y in range(0,560):
        a=int(150*(1-y/560)**1.4)
        for x in range(W): px[x,y]=(4,13,30,a)
    return Image.alpha_composite(im.convert('RGBA'),ov).convert('RGB')

def design_b(post):
    slug,cat,l1,l2,path,crop=post
    src=load(path,crop)
    im=Image.new('RGB',(W,H),NAVY)
    photo_h=1000
    photo=ImageOps.fit(src,(W,photo_h),Image.LANCZOS,centering=(0.5,0.42))
    im.paste(photo,(0,0))
    d=ImageDraw.Draw(im,'RGBA')
    # diagonal gold seam
    d.polygon([(0,photo_h-70),(W,photo_h+40),(W,photo_h+58),(0,photo_h-52)],fill=GOLD)
    d.polygon([(0,photo_h-52),(W,photo_h+58),(W,H),(0,H)],fill=NAVY)
    # chip overlapping seam, right aligned (RTL start)
    f=font(FS,44); w=tw(d,cat,f)+76
    chip(d,cat,W-64-w,photo_h-118,align='left')
    end=title_block(d,[l1,l2],photo_h+92,align='right')
    # logo bottom-left opposite title? keep centered per brand rule
    logo(im,1485,260)
    out=os.path.join(OUT,slug+'-B.jpg'); im.save(out,quality=93); return out

paths=[]
for p in POSTS:
    paths.append(design_a(p)); paths.append(design_b(p))

# comparison sheet: rows = posts, cols = A/B, 3:4 grid crop
tw_,th_=420,560
sheet=Image.new('RGB',(2*tw_+30,3*th_+40),(18,18,18))
for i,p in enumerate(paths):
    im=Image.open(p).crop((0,240,1080,1680)).resize((tw_,th_),Image.LANCZOS)
    x=10+(i%2)*(tw_+10); y=10+(i//2)*(th_+10)
    sheet.paste(im,(x,y))
sheet.save(os.path.join(OUT,'comparison-grid-3x4.jpg'),quality=92)
# thumbnail check
sheet.resize((sheet.width//3,sheet.height//3),Image.LANCZOS).save(os.path.join(OUT,'comparison-thumbnail.jpg'),quality=92)
print('\n'.join(paths))
