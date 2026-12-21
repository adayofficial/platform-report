# Usage: python3 -I card.py CARDS_JSON THUMBS_DIR OUT_DIR
# CARDS_JSON: [{"file","emoji","name","pill","logo_text","logo_path"(optional),"desc","thumbs":[3-4 file names in THUMBS_DIR]}]
import sys, json
from PIL import Image, ImageDraw, ImageFont
import os
D=os.path.dirname(os.path.abspath(__file__))
F=os.path.join(D,'..','fonts','wqy-zenhei.ttc')
EM=os.path.join(D,'..','fonts','NotoColorEmoji.ttf')
T=sys.argv[2].rstrip('/')+'/'
OUT=sys.argv[3].rstrip('/')+'/'
def font(s): return ImageFont.truetype(F, s)
def emoji(ch, size):
    f=ImageFont.truetype(EM,109); im=Image.new('RGBA',(160,160),(0,0,0,0))
    ImageDraw.Draw(im).text((10,10),ch,font=f,embedded_color=True)
    im=im.crop(im.getbbox()); r=size/im.height
    return im.resize((round(im.width*r),size),Image.LANCZOS)
def rr_mask(w,h,r):
    m=Image.new('L',(w*4,h*4),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w*4-1,h*4-1),r*4,fill=255)
    return m.resize((w,h),Image.LANCZOS)
def circle_logo(text, path=None):
    S=165
    if path: im=Image.open(path).convert('RGB').resize((S,S),Image.LANCZOS)
    else:
        im=Image.new('RGB',(S,S),(240,240,240)); d=ImageDraw.Draw(im)
        f=font(26 if len(text)<=7 else 21); w=d.textlength(text,font=f)
        d.text(((S-w)/2,S/2-15),text,font=f,fill=(40,40,40))
    m=Image.new('L',(S*4,S*4),0); ImageDraw.Draw(m).ellipse((0,0,S*4-1,S*4-1),fill=255)
    return im, m.resize((S,S),Image.LANCZOS)
def build(c):
    W,H=1200,860; cv=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(cv)
    lg,mk=circle_logo(c['logo_text'], c.get('logo_path')); cv.paste(lg,(50,100),mk)
    d.ellipse((50,100,215,265),outline=(225,225,225),width=2)
    x=245
    e=emoji(c['emoji'],58); cv.paste(e,(x,118),e); x+=e.width+18
    fb=font(64); d.text((x,108),c['name'],font=fb,fill=(10,10,10),stroke_width=2,stroke_fill=(10,10,10))
    x+=d.textlength(c['name'],font=fb)+28; fp=font(26)
    pw=d.textlength(c['pill'],font=fp)+40
    d.rounded_rectangle((x,128,x+pw,172),22,fill=(240,240,240)); d.text((x+20,135),c['pill'],font=fp,fill=(70,70,70))
    d.text((247,205),c['desc'],font=font(34),fill=(70,70,70))
    tw,th,gap=260,463,22; n=len(c['thumbs']); x=(W-(n*tw+(n-1)*gap))//2
    for t in c['thumbs']:
        im=Image.open(T+t).convert('RGB')
        r=max(tw/im.width, th/im.height); im=im.resize((round(im.width*r),round(im.height*r)),Image.LANCZOS)
        l=(im.width-tw)//2; tp=(im.height-th)//2; im=im.crop((l,tp,l+tw,tp+th))
        cv.paste(im,(x,320),rr_mask(tw,th,24)); x+=tw+gap
    cv.save(OUT+c['file'],quality=90)
for c in json.load(open(sys.argv[1])): build(c)
