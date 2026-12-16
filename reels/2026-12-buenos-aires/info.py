from PIL import Image, ImageDraw, ImageFont
F='/usr/share/fonts/opentype/inter/'
def f(w,s): return ImageFont.truetype(F+{'xb':'Inter-ExtraBold.otf','b':'Inter-Bold.otf','m':'Inter-Medium.otf','sb':'Inter-SemiBold.otf'}[w],s)
BG=(14,32,26); GOLD=(212,165,55); WH=(245,240,228); GR=(150,165,155); BAR=(36,70,56)
rows=[("PIER 54","Avellaneda · mega pint","8 a 10 mil pesos",30,38),
      ("RABIETA","Palermo · pint","8 mil pesos",30,30),
      ("SANTO REMÉDIO","San Telmo · copo 300–350 ml","7 a 9 mil pesos",25,35)]
def make(H,out):
    W=1080; im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
    top=120 if H==1440 else 170; x0=80
    d.text((x0,top),"CAÇA CHECK-IN · BUENOS AIRES",font=f('b',30),fill=GOLD)
    y=top+60
    for line in ["EM BUENOS AIRES,","O CHOPE SAI MAIS","CARO QUE A COMIDA"]:
        d.text((x0,y),line,font=f('xb',78),fill=WH); y+=92
    y+=30
    d.text((x0,y),"Quanto eu paguei na torneira, em reais:",font=f('m',34),fill=GR); y+=80
    sx0,sx1=x0,W-80; vmax=40
    for name,sub,pes,lo,hi in rows:
        d.text((x0,y),name,font=f('xb',44),fill=WH)
        lab=f"R${lo}" if lo==hi else f"R${lo}–{hi}"
        tw=d.textlength(lab,font=f('xb',44)); d.text((sx1-tw,y),lab,font=f('xb',44),fill=GOLD)
        y+=56; d.text((x0,y),f"{sub} · {pes}",font=f('m',30),fill=GR); y+=50
        d.rounded_rectangle((sx0,y,sx1,y+26),13,fill=BAR)
        a=sx0+(sx1-sx0)*lo/vmax; b=sx0+(sx1-sx0)*hi/vmax
        if hi==lo: a-=6;b+=6
        d.rounded_rectangle((a,y,b,y+26),13,fill=GOLD)
        y+=80
    y+=10; d.line((x0,y,W-80,y),fill=BAR,width=3); y+=40
    for line in ["No Pier 54, 3 pints custaram","mais que a comida."]:
        d.text((x0,y),line,font=f('sb',42),fill=WH); y+=56
    d.text((x0,H-(110 if H==1440 else 330)),"@carlosveiolima",font=f('b',32),fill=GOLD)
    im.save(out,quality=94); print(out,y)
make(1440,'precos_feed.jpg'); make(1920,'precos_story.jpg')
