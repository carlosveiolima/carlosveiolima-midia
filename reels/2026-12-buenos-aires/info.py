from PIL import Image, ImageDraw, ImageFont
F='/usr/share/fonts/opentype/inter/'
def f(w,s): return ImageFont.truetype(F+{'xb':'Inter-ExtraBold.otf','b':'Inter-Bold.otf','m':'Inter-Medium.otf','sb':'Inter-SemiBold.otf'}[w],s)
BG=(14,32,26); GOLD=(212,165,55); WH=(245,240,228); GR=(150,165,155); BAR=(36,70,56)
rows=[("STRANGE BREWING","pint 400 ml","10 a 11 mil pesos",38,42),
      ("PIER 54","Avellaneda · mega pint","8 a 10 mil pesos",30,38),
      ("RABIETA","Palermo · pint","8 mil pesos",30,30),
      ("BODEGA DE EXPERIENCIAS","Palermo · pint","8 mil pesos",30,30),
      ("SANTO REMÉDIO","San Telmo · copo 300–350 ml","7 a 9 mil pesos",25,35)]
def make(H,out):
    W=1080; im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
    top=100 if H==1440 else 170; x0=80
    d.text((x0,top),"CAÇA CHECK-IN · BUENOS AIRES",font=f('b',28),fill=GOLD)
    y=top+52
    for line in ["EM BUENOS AIRES, O CHOPE","SAI MAIS CARO QUE A COMIDA"]:
        d.text((x0,y),line,font=f('xb',57),fill=WH); y+=76
    y+=18
    d.text((x0,y),"Quanto eu paguei na torneira, em reais:",font=f('m',32),fill=GR); y+=66
    sx0,sx1=x0,W-80; vmax=45
    for name,sub,pes,lo,hi in rows:
        d.text((x0,y),name,font=f('xb',40),fill=WH)
        lab=f"R${lo}" if lo==hi else f"R${lo}–{hi}"
        tw=d.textlength(lab,font=f('xb',40)); d.text((sx1-tw,y),lab,font=f('xb',40),fill=GOLD)
        y+=50; d.text((x0,y),f"{sub} · {pes}",font=f('m',28),fill=GR); y+=42
        d.rounded_rectangle((sx0,y,sx1,y+22),11,fill=BAR)
        a=sx0+(sx1-sx0)*lo/vmax; b=sx0+(sx1-sx0)*hi/vmax
        if hi==lo: a-=6;b+=6
        d.rounded_rectangle((a,y,b,y+22),11,fill=GOLD)
        y+=46
    y+=4; d.line((x0,y,W-80,y),fill=BAR,width=3); y+=26
    d.text((x0,y),"Pra comparar: Quilmes lata 473 ml",font=f('b',32),fill=WH); y+=48
    for lab,val in (("no restaurante · 6 mil pesos","≈ R$22"),("na lojinha 24h · 3 mil pesos","≈ R$11")):
        d.text((x0,y),lab,font=f('m',30),fill=GR); tw=d.textlength(val,font=f('xb',32)); d.text((W-80-tw,y),val,font=f('xb',32),fill=GOLD); y+=44
    y+=14
    d.text((x0,y),"No Pier 54, 3 pints custaram mais que a comida.",font=f('sb',32),fill=WH); y+=44
    d.text((x0,H-(90 if H==1440 else 330)),"@carlosveiolima",font=f('b',30),fill=GOLD)
    im.save(out,quality=94); print(out,y)
make(1440,'precos_feed_v2.jpg')
