from PIL import Image, ImageDraw, ImageFont
F='/usr/share/fonts/opentype/inter/'
def f(w,s): return ImageFont.truetype(F+{'xb':'Inter-ExtraBold.otf','b':'Inter-Bold.otf','m':'Inter-Medium.otf','sb':'Inter-SemiBold.otf'}[w],s)
BG=(14,32,26); GOLD=(212,165,55); WH=(245,240,228); GR=(150,165,155); BAR=(36,70,56)
W,H,X=1080,1440,90
def wrap(d,t,font,mw):
    out=[];cur=''
    for w in t.split():
        n=(cur+' '+w).strip()
        if d.textlength(n,font=font)<=mw: cur=n
        else: out.append(cur);cur=w
    out.append(cur);return out
def base():
    im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im)
    d.text((X,90),"CAÇA CHECK-IN · BUENOS AIRES",font=f('b',30),fill=GOLD)
    d.text((X,H-130),"@carlosveiolima",font=f('b',32),fill=GOLD)
    return im,d
bars=[("STRANGE BREWING","Fábrica à vista · barrel aged e mixed fermentation","As melhores cervejas da viagem. Caro, mas a qualidade justifica.","R$38–42","pint 400 ml · 10 a 11 mil pesos","@strangebrewin"),
("DESARMADERO","Gorriti, Palermo · umas 20 torneiras","20 torneiras argentinas e nenhuma abaixo da média.",None,"","@desarmaderobar"),
("BULLER","Recoleta · cervejaria","Tem régua de degustação, raridade em Buenos Aires. Cervejaria muito correta.",None,"","@bullerbrewingco"),
("SANTO REMÉDIO","San Telmo · farmácia de 1905","Os potinhos de remédio continuam nas prateleiras. 22 torneiras.","R$25–35","copo 300 a 350 ml · 7 a 9 mil pesos","@santoremediobeer"),
("RABIETA","Hipódromo de Palermo · perto do Aeroparque","Lugar lindo, variedade gigantesca, cervejas ok.","R$30","pint · 8 mil pesos","@rabietacerveza"),
("PIER 54","Avellaneda · 22 torneiras, só mega pint","3 pints custaram mais que a comida.","R$30–38","mega pint · 8 a 10 mil pesos","@pier54cerveceria"),
("BODEGA DE EXPERIENCIAS","Palermo, perto do Desarmadero","10 torneiras e geladeira de latas. Boa última parada.","R$30","pint · 8 mil pesos","@bodegadeexperiencias")]
# capa
im,d=base(); y=330
for ln in ["BEBI EM 7 BARES","DE CERVEJA EM","BUENOS AIRES."]:
    d.text((X,y),ln,font=f('xb',96),fill=WH); y+=118
y+=30
for ln in ["O MELHOR FOI","O MAIS CARO."]:
    tw=d.textlength(ln,font=f('xb',96)); d.rectangle((X-14,y-6,X+tw+14,y+112),fill=GOLD); d.text((X,y),ln,font=f('xb',96),fill=BG); y+=126
y+=40; d.text((X,y),"Veredito e preço do pint de cada um.",font=f('m',40),fill=GR)
d.text((W-X-d.textlength("arrasta →",font=f('b',36)),H-134),"arrasta →",font=f('b',36),fill=WH)
im.save('s00.jpg',quality=94)
for i,(n,sub,ver,pr,prs,h) in enumerate(bars,1):
    im,d=base(); y=200
    d.text((X,y),f"{i}/7",font=f('b',40),fill=GR); y+=80
    fs=96 if d.textlength(n,font=f('xb',96))<=W-2*X else 72
    for ln in wrap(d,n,f('xb',fs),W-2*X): d.text((X,y),ln,font=f('xb',fs),fill=WH); y+=int(fs*1.18)
    y+=10
    for ln in wrap(d,sub,f('m',38),W-2*X): d.text((X,y),ln,font=f('m',38),fill=GR); y+=52
    y+=50; d.rectangle((X,y,X+8,y+10),fill=GOLD)
    vy=y
    for ln in wrap(d,ver,f('sb',54),W-2*X-40): d.text((X+40,y),ln,font=f('sb',54),fill=WH); y+=72
    d.rectangle((X,vy,X+8,y-10),fill=GOLD)
    y+=60
    if pr:
        d.text((X,y),"PINT",font=f('b',34),fill=GR); y+=50
        d.text((X,y),pr,font=f('xb',120),fill=GOLD); y+=148
        d.text((X,y),prs,font=f('m',36),fill=GR); y+=60
    d.text((X,H-210),h,font=f('b',40),fill=WH)
    assert y<H-230,(n,y)
    im.save(f's{i:02d}.jpg',quality=94)
# CTA
im,d=base(); y=380
for ln in ["VAI PRA","BUENOS AIRES?"]:
    d.text((X,y),ln,font=f('xb',100),fill=WH); y+=122
y+=40
for ln,c in [("Salva esse guia.",WH),("Manda pra quem vai.",WH)]:
    d.text((X,y),ln,font=f('sb',60),fill=c); y+=84
y+=60; t="COMENTA BAIRES"; tw=d.textlength(t,font=f('xb',72))
d.rectangle((X-14,y-8,X+tw+14,y+92),fill=GOLD); d.text((X,y),t,font=f('xb',72),fill=BG); y+=120
d.text((X,y),"que te mando o texto da viagem no direct.",font=f('m',38),fill=GR)
im.save('s09.jpg',quality=94)
