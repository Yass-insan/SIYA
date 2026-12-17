import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=1080,1920
F="/usr/share/fonts/truetype/higgsfield/Montserrat-ExtraBold.ttf"
FM="/usr/share/fonts/truetype/higgsfield/Metropolis-ExtraBold.ttf"
BLUE=(35,64,255); INK=(17,17,17); IVORY=(250,246,236); WHITE=(255,255,255); GREY=(120,120,130)
OUT=sys.argv[1]; LOGO=sys.argv[2]
os.makedirs(OUT,exist_ok=True)
def font(s,f=F): return ImageFont.truetype(f,s)
def canvas(): return Image.new("RGBA",(W,H),(0,0,0,0))
def shadow_card(img, box, r=36, fill=WHITE, sh=40):
    x0,y0,x1,y1=box
    s=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(s)
    d.rounded_rectangle((x0,y0+14,x1,y1+14),r,fill=(0,0,0,70))
    s=s.filter(ImageFilter.GaussianBlur(sh/2))
    img.alpha_composite(s)
    ImageDraw.Draw(img).rounded_rectangle(box,r,fill=fill)

def title(name, parts, dark=True, y=230, size=74):
    """parts: list of lines, each line list of (text, highlight)"""
    img=canvas()
    txt=INK if dark else WHITE
    fnt=font(size)
    # shadow layer
    sh=canvas(); sd=ImageDraw.Draw(sh)
    lay=canvas(); d=ImageDraw.Draw(lay)
    lh=int(size*1.32)
    for li,line in enumerate(parts):
        widths=[]
        for t,h in line:
            w=d.textlength(t,font=fnt); widths.append(w+(36 if h else 0))
        gap=d.textlength(" ",font=fnt)
        total=sum(widths)+gap*(len(line)-1)
        x=(W-total)/2; yy=y+li*lh
        for (t,h),w in zip(line,widths):
            if h:
                d.rounded_rectangle((x,yy-6,x+w,yy+size+18),22,fill=BLUE)
                sd.rounded_rectangle((x,yy-6,x+w,yy+size+18),22,fill=(0,0,0,90))
                d.text((x+18,yy),t,font=fnt,fill=WHITE)
            else:
                d.text((x,yy),t,font=fnt,fill=txt)
                sd.text((x,yy),t,font=fnt,fill=(255,255,255,200) if dark else (0,0,0,170))
            x+=w+gap
    sh=sh.filter(ImageFilter.GaussianBlur(10))
    img.alpha_composite(sh); img.alpha_composite(sh) if not dark else None
    img.alpha_composite(lay)
    img.save(f"{OUT}/{name}.png")

def badge():
    img=canvas()
    logo=Image.open(LOGO).convert("RGBA")
    # logo is white on transparent; recolor to INK for white pill? keep white on blue pill
    lw=170; logo=logo.resize((lw,int(logo.height*lw/logo.width)),Image.LANCZOS)
    bb=logo.getbbox(); logo=logo.crop(bb)
    pw,ph=logo.width+44,logo.height+30
    shadow_card(img,(48,70,48+pw,70+ph),r=20,fill=BLUE,sh=16)
    img.alpha_composite(logo,(48+22,70+15))
    img.save(f"{OUT}/badge.png")

def check(d,cx,cy,r,col):
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=col)
    d.line((cx-r*0.45,cy,cx-r*0.1,cy+r*0.38,cx+r*0.5,cy-r*0.35),fill=WHITE,width=max(4,int(r*0.22)),joint="curve")
def cross(d,cx,cy,r,col=(225,45,45)):
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=col); k=r*0.4
    d.line((cx-k,cy-k,cx+k,cy+k),fill=WHITE,width=8); d.line((cx-k,cy+k,cx+k,cy-k),fill=WHITE,width=8)
def star(d,cx,cy,r,col):
    import math
    pts=[]
    for i in range(10):
        a=-math.pi/2+i*math.pi/5; rr=r if i%2==0 else r*0.45
        pts.append((cx+rr*math.cos(a),cy+rr*math.sin(a)))
    d.polygon(pts,fill=col)

def card_search():
    img=canvas(); x0,y0,x1,y1=150,520,930,830
    shadow_card(img,(x0,y0,x1,y1))
    d=ImageDraw.Draw(img)
    d.rounded_rectangle((x0+36,y0+36,x1-36,y0+126),45,fill=(241,242,246))
    d.ellipse((x0+64,y0+62,x0+100,y0+98),outline=GREY,width=6); d.line((x0+96,y0+94,x0+112,y0+110),fill=GREY,width=7)
    d.text((x0+130,y0+62),"boucherie halal près de moi",font=font(34),fill=INK)
    cross(d,x0+80,y0+215,34)
    d.text((x0+135,y0+175),"Aucun résultat",font=font(40),fill=(225,45,45))
    d.text((x0+135,y0+225),"pour « Boucherie Karim »",font=font(30),fill=GREY)
    img.save(f"{OUT}/card_search.png")

def card_phone():
    img=canvas()
    logo=Image.open(LOGO).convert("RGBA"); logo=logo.crop(logo.getbbox())
    x0,y0,x1,y1=600,470,1010,1230
    shadow_card(img,(x0,y0,x1,y1),r=60,fill=INK)
    d=ImageDraw.Draw(img)
    d.rounded_rectangle((x0+16,y0+16,x1-16,y1-16),48,fill=BLUE)
    d.rounded_rectangle(((x0+x1)/2-55,y0+34,(x0+x1)/2+55,y0+64),15,fill=INK)
    lw=300; lg=logo.resize((lw,int(logo.height*lw/logo.width)),Image.LANCZOS)
    img.alpha_composite(lg,(int((x0+x1)/2-lw/2),y0+250))
    f=font(34)
    for i,t in enumerate(["Ton site web","en 3 jours"]):
        tw=d.textlength(t,font=f); d.text(((x0+x1)/2-tw/2,y0+400+i*48),t,font=f,fill=WHITE)
    bx0,bx1=x0+70,x1-70
    d.rounded_rectangle((bx0,y0+560,bx1,y0+640),40,fill=IVORY)
    t="Demander un devis"; f2=font(28); tw=d.textlength(t,font=f2)
    d.text(((bx0+bx1)/2-tw/2,y0+584),t,font=f2,fill=BLUE)
    img.save(f"{OUT}/card_phone.png")

def card_days():
    img=canvas(); x0,y0,x1,y1=170,500,910,900
    shadow_card(img,(x0,y0,x1,y1))
    d=ImageDraw.Draw(img)
    rows=[("Jour 1","Maquette"),("Jour 2","Contenu et photos"),("Jour 3","Site en ligne")]
    for i,(a,b) in enumerate(rows):
        yy=y0+50+i*115
        check(d,x0+80,yy+36,36,BLUE if i<2 else (30,170,90))
        d.text((x0+140,yy+4),a,font=font(40),fill=INK)
        d.text((x0+330,yy+12),b,font=font(32),fill=GREY)
    img.save(f"{OUT}/card_days.png")

def card_google():
    img=canvas(); x0,y0,x1,y1=150,520,930,850
    shadow_card(img,(x0,y0,x1,y1))
    d=ImageDraw.Draw(img)
    d.rounded_rectangle((x0+40,y0+40,x0+150,y0+150),24,fill=BLUE)
    d.text((x0+70,y0+56),"K",font=font(70),fill=WHITE)
    d.text((x0+180,y0+42),"Boucherie Karim",font=font(44),fill=INK)
    d.text((x0+180,y0+102),"4,9",font=font(34),fill=INK)
    for i in range(5): star(d,x0+270+i*44,y0+122,19,(255,180,0))
    d.text((x0+500,y0+104),"(128 avis)",font=font(28),fill=GREY)
    d.text((x0+40,y0+190),"Ouvert",font=font(32),fill=(30,150,80))
    d.text((x0+180,y0+190),"· Site web · Commander",font=font(32),fill=GREY)
    d.rounded_rectangle((x0+40,y0+248,x0+330,y0+300),26,fill=BLUE)
    d.text((x0+74,y0+258),"Voir le site",font=font(28),fill=WHITE)
    img.save(f"{OUT}/card_google.png")

def card_notifs():
    img=canvas()
    items=[("Nouvelle commande","2 kg d'agneau · retrait 18h"),("Nouvelle commande","Colis famille · 45 €"),("Nouvel avis 5 étoiles","« Le meilleur du quartier ! »")]
    for i,(a,b) in enumerate(items):
        x0,y0=150,480+i*150; x1,y1=930,y0+128
        shadow_card(img,(x0,y0,x1,y1),r=32,sh=24)
        d=ImageDraw.Draw(img)
        d.rounded_rectangle((x0+24,y0+24,x0+104,y0+104),20,fill=BLUE)
        check(d,x0+64,y0+64,24,BLUE)
        d.text((x0+128,y0+22),a,font=font(34),fill=INK)
        d.text((x0+128,y0+70),b,font=font(28),fill=GREY)
        d.text((x1-110,y0+26),"SIYA",font=font(22),fill=BLUE)
        img.save(f"{OUT}/card_notif{i+1}.png")
        img=img.copy()

def endcard():
    img=Image.new("RGBA",(W,H),BLUE+(255,))
    d=ImageDraw.Draw(img)
    logo=Image.open(LOGO).convert("RGBA"); logo=logo.crop(logo.getbbox())
    lw=620; lg=logo.resize((lw,int(logo.height*lw/logo.width)),Image.LANCZOS)
    img.alpha_composite(lg,((W-lw)//2,560))
    def ctext(t,y,s,col=WHITE):
        f=font(s); tw=d.textlength(t,font=f); d.text(((W-tw)/2,y),t,font=f,fill=col)
    ctext("Ton site web dès",880,64)
    ctext("100 €",970,190,IVORY)
    ctext("Livré en 3 jours",1210,52)
    f=font(46); t="Lien en bio"; tw=d.textlength(t,font=f)
    d.rounded_rectangle(((W-tw)/2-50,1370,(W+tw)/2+50,1470),50,fill=IVORY)
    d.text(((W-tw)/2,1393),t,font=f,fill=BLUE)
    img.convert("RGB").save(f"{OUT}/endcard.png")

badge()
title("t1",[[("Voici",0),("Karim.",1)]])
title("t2",[[("Il a la meilleure",0)],[("boucherie",0),("halal",1)],[("du quartier.",0)]])
title("t3",[[("Mais sur Google,",0)],[("il est",0),("introuvable.",1)]],dark=False)
title("t4",[[("Ses clients vont",0)],[("chez le",0),("concurrent.",1)]],dark=False)
title("t5",[[("Un jour, Karim",0)],[("tombe sur",0),("SIYA.",1)]])
title("t6",[[("En",0),("3 jours,",1)],[("son site est en ligne.",0)]])
title("t7",[[("Les clients",0)],[("le",0),("trouvent...",1)]])
title("t8",[[("commandent",0)],[("et",0),("reviennent.",1)]])
card_search(); card_phone(); card_days(); card_google(); card_notifs(); endcard()
print(sorted(os.listdir(OUT)))
