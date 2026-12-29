#!/usr/bin/env python3
# NEXT OS promo video — rendered entirely from code (PIL + ffmpeg), no AI imagery.
# 720x1280, 24fps, ~12.5s. Dark blue-silver, clean typography, smooth easing.
import math, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 720, 1280, 24
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
OUT = os.path.join(ASSETS, "next-os-promo.mp4")
POSTER = os.path.join(ASSETS, "next-os-promo-poster.jpg")
FD = "/usr/share/fonts/truetype/noto/"
def font(name, size): return ImageFont.truetype(FD + name, size)
F_BLACK = lambda s: font("NotoSansHebrew-Black.ttf", s)
F_BOLD  = lambda s: font("NotoSansHebrew-Bold.ttf", s)
F_MED   = lambda s: font("NotoSansHebrew-Medium.ttf", s)
F_REG   = lambda s: font("NotoSansHebrew-Regular.ttf", s)
F_LAT   = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", s)
F_LATR  = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", s)

TXT=(242,244,251); MUT=(167,174,196); ACC=(109,124,255); ACC2=(159,180,255); BLUE=(47,124,246)

def ease(t): t=max(0,min(1,t)); return 1-(1-t)**3
def ease_io(t): t=max(0,min(1,t)); return t*t*(3-2*t)
def clamp01(t): return max(0.0,min(1.0,t))

def bg():
    im = Image.new("RGB",(W,H),(7,8,15))
    px = im.load()
    for y in range(H):
        k=y/H
        r=int(7+10*k); g=int(8+12*k); b=int(15+26*k)
        for x in range(0,W,4):
            for dx in range(4):
                if x+dx<W: px[x+dx,y]=(r,g,b)
    glow = Image.new("RGB",(W,H),(0,0,0)); gd=ImageDraw.Draw(glow)
    gd.ellipse([W*0.35,-320,W*1.25,300],fill=(38,48,110))
    gd.ellipse([-420,H*0.45,180,H*1.05],fill=(22,30,74))
    gd.ellipse([W*0.15,H*0.78,W*1.05,H*1.3],fill=(26,34,84))
    glow=glow.filter(ImageFilter.GaussianBlur(140))
    from PIL import ImageChops
    return ImageChops.add(im,glow)
BG = bg()

def rounded(im, box, rad, fill=None, outline=None, width=1):
    ImageDraw.Draw(im).rounded_rectangle(box, radius=rad, fill=fill, outline=outline, width=width)

def text_c(im, cx, y, s, f, fill=TXT, alpha=255, rtl=True):
    if alpha<=0: return
    layer=Image.new("RGBA",(W,220),(0,0,0,0)); d=ImageDraw.Draw(layer)
    kw=dict(font=f, fill=fill+(alpha,), anchor="ma")
    if rtl: kw.update(direction="rtl", language="he")
    d.text((cx,0), s, **kw)
    im.paste(layer,(0,int(y)),layer)

def text_r(im, x, y, s, f, fill, rtl=True):
    d=ImageDraw.Draw(im); kw=dict(font=f, fill=fill, anchor="ra")
    if rtl: kw.update(direction="rtl", language="he")
    d.text((x,y), s, **kw)

def paste_alpha(im, src, x, y, alpha):
    if alpha>=255: im.paste(src,(int(x),int(y)),src); return
    a=src.split()[3].point(lambda v:int(v*alpha/255))
    im.paste(src,(int(x),int(y)),a)

def icon(name, size):
    im=Image.open(os.path.join(ASSETS,name)).convert("RGBA").resize((size,size),Image.LANCZOS)
    mask=Image.new("L",(size,size),0)
    ImageDraw.Draw(mask).rounded_rectangle([0,0,size-1,size-1],radius=int(size*0.24),fill=255)
    im.putalpha(mask); return im

NEXT_ICON = icon("next-os.png", 300)

# ---------- phone mockups (drawn from code, launcher design values) ----------
PW, PH = 430, 880
def phone_base(dark=False):
    im=Image.new("RGBA",(PW,PH),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,PW-1,PH-1],radius=56,fill=(16,17,24,255))
    d.rounded_rectangle([3,3,PW-4,PH-4],radius=53,outline=(90,96,120,255),width=2)
    scr=(0,0,0,255) if dark else (242,242,242,255)
    d.rounded_rectangle([14,14,PW-15,PH-15],radius=44,fill=scr)
    return im

def status(d, dark=False):
    c=(233,233,233) if dark else (22,22,22)
    d.text((44,34),"21:06",font=F_LATR(20),fill=c,anchor="ma")
    # signal bars + wifi + battery, left side
    for i in range(4):
        d.rounded_rectangle([PW-150+i*9,52-(i+1)*4,PW-144+i*9,52],radius=2,fill=c)
    for r in (7,12,17):
        d.arc([PW-108-r,34-r+8,PW-108+r,34+r+8],210,330,fill=c,width=3)
    d.rounded_rectangle([PW-82,38,PW-46,54],radius=5,outline=c,width=2)
    d.rounded_rectangle([PW-79,41,PW-56,51],radius=3,fill=c)

def screen_home():
    im=phone_base(dark=True); d=ImageDraw.Draw(im)
    # wallpaper gradient inside screen
    wp=Image.new("RGB",(PW-28,PH-28))
    for y in range(PH-28):
        k=y/(PH-28)
        for x in range(0,PW-28,4):
            c=(int(10+26*k),int(14+30*k),int(34+58*(1-k)))
            for dx in range(4):
                if x+dx<PW-28: wp.putpixel((x+dx,y),c)
    glow=Image.new("RGB",wp.size,(0,0,0)); gd=ImageDraw.Draw(glow)
    gd.ellipse([120,-160,520,240],fill=(52,66,150)); gd.ellipse([-220,430,180,820],fill=(30,42,104))
    from PIL import ImageChops
    wp=ImageChops.add(wp,glow.filter(ImageFilter.GaussianBlur(90)))
    mask=Image.new("L",wp.size,0); ImageDraw.Draw(mask).rounded_rectangle([0,0,wp.width-1,wp.height-1],radius=44,fill=255)
    im.paste(wp,(14,14),mask); d=ImageDraw.Draw(im)
    status(d,dark=True)
    d.text((PW//2,96),"21:06",font=F_LAT(80),fill=(255,255,255),anchor="ma")
    text_r(im,PW//2+118,196,"יום שלישי בערב",F_MED(23),(210,216,235))
    # widget card
    d.rounded_rectangle([42,258,PW-42,372],radius=28,fill=(255,255,255,38),outline=(255,255,255,70),width=1)
    text_r(im,PW-72,282,"NEXT OS",F_LAT(26),(255,255,255),rtl=False)
    text_r(im,PW-72,322,"הכול מוכן. יום טוב, נועם",F_REG(22),(205,212,232))
    d.ellipse([66,292,116,342],fill=(47,124,246,255))
    d.line([78,318,88,328,106,306],fill=(255,255,255,255),width=5)
    apps=[("zixgram.png","2ixgram"),("zix-music.png","Music"),("zix-keyboard.png","מקלדת"),("zix-hub.png","Hub"),
          ("next-os.png","NEXT OS"),("zix-vm.png","VM"),("zix-control.png","שליטה"),("zixgram.png","טלגרם")]
    for i,(n,label) in enumerate(apps):
        col,row=i%4,i//4; x=52+col*88; y=412+row*118
        im.paste(icon(n,66),(x,y),icon(n,66)); d=ImageDraw.Draw(im)
        lat=all(ord(c)<128 for c in label)
        d.text((x+33,y+72),label,font=F_LATR(16) if lat else F_MED(17),fill=(235,238,248),anchor="ma",
               **({} if lat else dict(direction="rtl",language="he")))
    d.rounded_rectangle([36,PH-138,PW-36,PH-44],radius=34,fill=(255,255,255,34),outline=(255,255,255,60),width=1)
    for i,n in enumerate(["zixgram.png","zix-music.png","next-os.png","zix-hub.png"]):
        ic=icon(n,64); im.paste(ic,(58+i*88,PH-124),ic)
    return im

def row(d, y, title, sub, toggle=None, chevron=True, icon_c=BLUE, glyph="•"):
    d.ellipse([PW-92,y+8,PW-48,y+52],fill=icon_c+(255,))
    cx,cy=PW-70,y+30
    if glyph=="wifi":
        for r in (6,11,16): d.arc([cx-r,cy+4-r,cx+r,cy+4+r],215,325,fill=(255,255,255,255),width=3)
        d.ellipse([cx-2,cy+8,cx+2,cy+12],fill=(255,255,255,255))
    elif glyph=="bt":
        d.line([cx-6,cy-13,cx+8,cy-4,cx-6,cy+5,cx+8,cy+13],fill=(255,255,255,255),width=3)
        d.line([cx-6,cy-13,cx-6,cy+13],fill=(255,255,255,255),width=3)
    elif glyph=="sun":
        d.ellipse([cx-7,cy-7,cx+7,cy+7],fill=(255,255,255,255))
        for a in range(0,360,45):
            import math as _m; dx,dy=_m.cos(_m.radians(a)),_m.sin(_m.radians(a))
            d.line([cx+dx*11,cy+dy*11,cx+dx*15,cy+dy*15],fill=(255,255,255,255),width=3)
    elif glyph=="note":
        d.ellipse([cx-10,cy+4,cx+2,cy+14],fill=(255,255,255,255))
        d.line([cx+1,cy+8,cx+1,cy-13],fill=(255,255,255,255),width=3)
        d.line([cx+1,cy-13,cx+11,cy-9],fill=(255,255,255,255),width=3)
    else:
        d.text((cx,cy-13),glyph,font=F_LAT(24),fill=(255,255,255),anchor="ma")
    text_r(d._image if hasattr(d,'_image') else None,0,0,"",F_REG(1),(0,0,0)) if False else None
    lat=all(ord(c)<128 for c in title)
    d.text((PW-108,y+6),title,font=F_LATR(24) if lat else F_MED(25),fill=(22,22,22),anchor="ra",
           **({} if lat else dict(direction="rtl",language="he")))
    if sub: d.text((PW-108,y+40),sub,font=F_REG(19),fill=(138,138,138),anchor="ra",direction="rtl",language="he")
    if toggle is not None:
        x0=44; col=BLUE if toggle else (213,213,213)
        d.rounded_rectangle([x0,y+16,x0+76,y+50],radius=17,fill=col+(255,))
        kx=x0+40 if toggle else x0+5
        d.ellipse([kx,y+20,kx+30,y+46],fill=(255,255,255,255))
    elif chevron:
        d.line([64,y+20,52,y+32,64,y+44],fill=(94,94,94,255),width=3)

def screen_settings():
    im=phone_base(); d=ImageDraw.Draw(im); status(d)
    d.ellipse([PW-104,86,PW-48,142],fill=(234,234,234,255))
    d.line([PW-84,100,PW-68,114,PW-84,128],fill=(22,22,22,255),width=4)
    text_r(im,PW-48,162,"הגדרות",F_BLACK(46),(22,22,22))
    d.rounded_rectangle([42,238,PW-42,306],radius=22,fill=(234,234,234,255))
    text_r(im,PW-76,256,"חיפוש בהגדרות",F_REG(23),(138,138,138))
    # profile card
    d.rounded_rectangle([42,330,PW-42,452],radius=26,fill=(255,255,255,255))
    d.ellipse([PW-150,356,PW-72,434],fill=(234,234,234,255))
    im.paste(icon("next-os.png",62),(PW-142,364),icon("next-os.png",62)); d=ImageDraw.Draw(im)
    text_r(im,PW-168,362,"התחבר עם פרופיל",F_BOLD(26),(22,22,22))
    text_r(im,PW-168,400,"חשבון Zix ופאנל מנהל",F_REG(20),(138,138,138))
    d.rounded_rectangle([42,476,PW-42,828],radius=26,fill=(255,255,255,255))
    rows=[("Wi-Fi","מחובר לרשת הבית",None,(47,124,246),"wifi"),
          ("Bluetooth","מופעל",None,(47,124,246),"bt"),
          ("תצוגה","בהירות ומצב כהה",None,(255,149,0),"sun"),
          ("צליל","עוצמה וצלצול",None,(255,45,85),"note"),
          ("הגדרות נוספות","ניווט פס ומחוות",None,(109,124,255),"Z")]
    for i,(t,s,tg,c,g) in enumerate(rows):
        y=492+i*66; row(d,y,t,s,tg,icon_c=c,glyph=g)
        if i<len(rows)-1: d.line([66,y+64,PW-66,y+64],fill=(218,218,218,255),width=1)
    return im

def screen_wifi():
    im=phone_base(); d=ImageDraw.Draw(im); status(d)
    d.ellipse([PW-104,86,PW-48,142],fill=(234,234,234,255))
    d.line([PW-84,100,PW-68,114,PW-84,128],fill=(22,22,22,255),width=4)
    text_r(im,PW-48,162,"Wi-Fi",F_LAT(44),(22,22,22),rtl=False)
    d.rounded_rectangle([42,238,PW-42,330],radius=26,fill=(255,255,255,255))
    row(d,254,"Wi-Fi","מופעל",toggle=True,glyph="wifi")
    text_r(im,PW-58,356,"רשתות זמינות",F_MED(21),(138,138,138))
    d.rounded_rectangle([42,392,PW-42,828],radius=26,fill=(255,255,255,255))
    nets=[("HomeNet-5G","מחובר - מאובטחת",4,True),("Zix-Home","מאובטחת",3,False),
          ("Neighbor_2.4","מאובטחת",2,False),("CoffeeShop","פתוחה",2,False),("Pixel_4821","מאובטחת",1,False)]
    for i,(n,s,sig,conn) in enumerate(nets):
        y=410+i*82
        d.text((PW-66,y+2),n,font=F_LATR(24),fill=(22,22,22),anchor="ra")
        d.text((PW-66,y+38),s,font=F_REG(19),fill=(47,124,246) if conn else (138,138,138),
               anchor="ra",direction="rtl",language="he")
        for r in range(sig):
            rr=8+r*7
            d.arc([76-rr,y+34-rr,76+rr,y+34+rr],215,325,fill=(22,22,22,255),width=3)
        d.ellipse([73,y+44,79,y+50],fill=(22,22,22,255))
        if conn: d.line([108,y+30,116,y+38,132,y+18],fill=(47,124,246,255),width=4)
        if i<len(nets)-1: d.line([66,y+78,PW-66,y+78],fill=(218,218,218,255),width=1)
    return im

HOME, SETTINGS, WIFI = screen_home(), screen_settings(), screen_wifi()

def shadow_phone(im, phone, x, y, scale=1.0, alpha=255):
    p=phone.resize((int(PW*scale),int(PH*scale)),Image.LANCZOS) if scale!=1 else phone
    sh=Image.new("RGBA",p.size,(0,0,0,0))
    ImageDraw.Draw(sh).rounded_rectangle([0,0,p.width-1,p.height-1],radius=int(56*scale),fill=(0,0,0,150))
    sh=sh.filter(ImageFilter.GaussianBlur(28))
    paste_alpha(im,sh,x,y+26,int(alpha*0.8))
    paste_alpha(im,p,x,y,alpha)

def headline(im, y, title, sub, t):
    a=int(255*ease(clamp01(t*1.6))); dy=int(26*(1-ease(clamp01(t*1.6))))
    text_c(im,W//2,y+dy,title,F_BLACK(50 if len(title)>18 else 58),TXT,a)
    if sub: text_c(im,W//2,y+86+dy,sub,F_REG(30),MUT,int(a*0.95))

def scene_intro(t):
    im=BG.copy(); e=ease(t)
    s=0.82+0.18*e; ic=NEXT_ICON.resize((int(300*s),int(300*s)),Image.LANCZOS)
    paste_alpha(im,ic,(W-ic.width)//2,300-int(30*e),int(255*clamp01(t*2)))
    text_c(im,W//2,650,"NEXT OS",F_LAT(88),TXT,int(255*clamp01((t-0.15)*2)),rtl=False)
    text_c(im,W//2,762,"מערכת הפעלה שלמה בטלפון שלך",F_MED(38),ACC2,int(255*clamp01((t-0.3)*2)))
    return im

def scene_phone(t, phone, title, sub, tilt=0):
    im=BG.copy(); e=ease(clamp01(t*1.25))
    headline(im,86,title,sub,t)
    scale=0.86; x=(W-int(PW*scale))//2; y=int(268+(1-e)*90)
    shadow_phone(im,phone,x,y,scale,int(255*clamp01(t*1.8)))
    return im

def scene_end(t):
    im=BG.copy(); e=ease(t)
    s=0.9+0.1*e; ic=NEXT_ICON.resize((int(260*s),int(260*s)),Image.LANCZOS)
    paste_alpha(im,ic,(W-ic.width)//2,250,int(255*clamp01(t*2)))
    text_c(im,W//2,548,"NEXT OS",F_LAT(80),TXT,int(255*clamp01((t-0.1)*2)),rtl=False)
    text_c(im,W//2,652,"3.7-beta · Zix Noam",F_LATR(31),MUT,int(255*clamp01((t-0.25)*2)),rtl=False)
    ba=clamp01((t-0.4)*2.2)
    if ba>0:
        bw,bh=380,92; x=(W-bw)//2; y=742+int(18*(1-ease(ba)))
        btn=Image.new("RGBA",(bw,bh),(0,0,0,0)); bd=ImageDraw.Draw(btn)
        for i in range(bw):
            k=i/bw; c=(int(109-28*k),int(124+16*k),255,255)
            bd.line([i,0,i,bh],fill=c)
        mask=Image.new("L",(bw,bh),0); ImageDraw.Draw(mask).rounded_rectangle([0,0,bw-1,bh-1],radius=46,fill=255)
        btn.putalpha(mask)
        paste_alpha(im,btn,x,y,int(255*ba))
        text_c(im,W//2,y+22,"הורדה עכשיו",F_BOLD(38),(255,255,255),int(255*ba))
    text_c(im,W//2,892,"חינם - עדכונים מתוך האפליקציה",F_REG(27),MUT,int(255*clamp01((t-0.55)*2)))
    return im

SCENES=[(2.4,scene_intro),
        (2.6,lambda t: scene_phone(t,HOME,"מסך בית חדש לגמרי","סגנון נקי, מהיר ומסודר")),
        (2.6,lambda t: scene_phone(t,SETTINGS,"הגדרות בעברית","הכול בתוך הלאנצ'ר, בלי לקפוץ החוצה")),
        (2.6,lambda t: scene_phone(t,WIFI,"אינטרנט ובלוטות׳ אמיתיים","מתג סריקה וחיבור אמיתי")),
        (2.6,scene_end)]
TOTAL=sum(d for d,_ in SCENES); FADE=0.45

def frame_at(time):
    acc=0
    for i,(dur,fn) in enumerate(SCENES):
        if time < acc+dur or i==len(SCENES)-1:
            local=(time-acc)/dur
            im=fn(clamp01(local))
            remain=acc+dur-time
            if remain<FADE and i<len(SCENES)-1:
                nxt=SCENES[i+1][1](0.0)
                im=Image.blend(im,nxt,ease_io(1-remain/FADE))
            return im
        acc+=dur
    return SCENES[-1][1](1.0)

def main():
    n=int(TOTAL*FPS)
    cmd=["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),
         "-i","-","-an","-c:v","libx264","-pix_fmt","yuv420p","-crf","20","-preset","medium",
         "-movflags","+faststart",OUT]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    for i in range(n):
        im=frame_at(i/FPS)
        if i==int(1.8*FPS): im.save(POSTER,quality=88)
        p.stdin.write(im.tobytes())
        if i%48==0: print(f"frame {i}/{n}",flush=True)
    p.stdin.close(); p.wait()
    print("done",OUT,os.path.getsize(OUT))

if __name__=="__main__": main()
