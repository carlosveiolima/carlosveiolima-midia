#!/usr/bin/env python3
"""Gerador do carrossel "Guia · <cidade>" (@carlosveiolima), modelo de Madrid (out/26).

Uso:
  python3 gerar_guia.py spec.json

Sequência (máx. 10 slides, o Metricool só publica 10):
  capa · o mapa · ranking 1 a 4 · ranking 5 a N · a virada · ranking restante · as 5 melhores · a leitura
  (os blocos de ranking são definidos em spec["blocos"], ex.: [[1,4],[5,7],[8,10]]; a virada entra depois do 2º bloco)

spec.json:
{
  "saida": "guia_buenos_aires",
  "cidade": "Buenos Aires",
  "mapa": "mapas/buenos_aires.json",        # polígonos em [lng, lat] (barrios/partidos)
  "janela_mapa": [-34.552, -34.676, -58.478, -58.342],   # lat_n, lat_s, lng_o, lng_l
  "rotulos": [["Palermo", -34.582, -58.43], ...],         # nomes no mapa
  "agua": [["Río de la Plata", -34.575, -58.375]],        # rótulos de água (itálico)
  "capa": {"olho": "Guia · Buenos Aires", "headline": "... *dourado* ...", "apoio": "..."},
  "mapa_titulo": "Palermo e *Colegiales*: ...",
  "bares": [{"pos":1,"nome":"Strange Brewing","bairro":"Colegiales","n":7,"media":"3,90",
             "melhor":"Detente, Instante! (Strange Brewing) 4,2","lat":-34.57,"lng":-58.45}, ...],
  "blocos": [[1,4],[5,7],[8,10]],
  "virada": {"titulo": "... *dourado* ...", "nota": "4,2", "cerveja": "...", "cervejaria": "... · País",
             "bar": "...", "texto": "...", "fecho": "..."},
  "melhores": [{"cerveja":"...","cervejaria":"... · País","onde":"...","nota":"4,2"}, ...],   # 5 itens
  "leitura": {"titulo": "...", "texto": "...", "pergunta": "...", "cta": "..."},
  "leitura_tiktok": {"cta": "..."}   # opcional: versão do último card para o TikTok
}
Na headline, palavras entre *asteriscos* saem em dourado.
Identidade: 1080x1440, verde #14251A, creme #F5F0E4, dourado #B8935A, Archivo + Playfair.
NUNCA publicar as piores notas: o ranking é de bares por média, e "melhor:" é sempre a melhor cerveja do bar.
"""
import json, os, re, sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1440
M = 100
GREEN = (20, 37, 26)
GREEN2 = (30, 52, 38)
CREAM = (245, 240, 228)
GOLD = (184, 147, 90)
GOLD_L = (214, 178, 112)
MUTED_D = (188, 196, 180)
MUTED_L = (92, 104, 94)
INK = (24, 30, 26)
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "as10", "assets", "fonts")
BASE = os.path.dirname(os.path.abspath(__file__))
erros = []


def font(nome, size, weight=None, width=None):
    f = ImageFont.truetype(os.path.join(FD, nome), size)
    try:
        ax = []
        for a in f.get_variation_axes():
            n = a["name"].decode() if isinstance(a["name"], bytes) else a["name"]
            ax.append(weight if n == "Weight" and weight else width if n == "Width" and width else a["default"])
        f.set_variation_by_axes(ax)
    except Exception:
        pass
    return f


def cond(s):   # manchete condensada
    return font("Archivo.ttf", s, 800, 62)


def bold(s, w=100):
    return font("Archivo.ttf", s, 750, w)


def semi(s):
    return font("Archivo.ttf", s, 600, 100)


def ital(s):
    return font("ArchivoItalic.ttf", s, 500, 100)


def pf(s, w=500):
    return font("Playfair.ttf", s, w)


def wrap(d, txt, f, maxw):
    out, cur = [], ""
    for w in txt.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw or not cur:
            cur = t
        else:
            out.append(cur)
            cur = w
    if cur:
        out.append(cur)
    return out


def toks(txt):
    r = []
    for m in re.findall(r"\*[^*]+\*|\S+", txt):
        g = m.startswith("*")
        for p in m.strip("*").split():
            r.append((p, g))
    return r


def headline(d, xy, txt, maxw, maxh, cor, ouro=GOLD_L, s0=120, smin=56, lhf=1.04):
    x0, y0 = xy
    tk = toks(txt)
    for s in range(s0, smin - 1, -2):
        f = cond(s)
        lines, cur, lw = [], [], 0
        sp = d.textlength(" ", font=f)
        for t, g in tk:
            tw = d.textlength(t, font=f)
            if cur and lw + sp + tw > maxw:
                lines.append(cur); cur, lw = [], 0
            lw += (sp if cur else 0) + tw
            cur.append((t, g))
        lines.append(cur)
        lh = int(s * lhf)
        if len(lines) * lh <= maxh:
            break
    y = y0
    for ln in lines:
        x = x0
        for t, g in ln:
            d.text((x, y), t, font=f, fill=ouro if g else cor)
            x += d.textlength(t + " ", font=f)
        y += lh
    return y


def fundo(escuro):
    if not escuro:
        return Image.new("RGB", (W, H), CREAM)
    im = Image.new("RGB", (W, H), GREEN)
    glow = Image.new("L", (W, H), 0)
    gd = ImageDraw.Draw(glow)
    gd.ellipse([W * 0.35, -H * 0.25, W * 1.35, H * 0.55], fill=70)
    glow = glow.filter(ImageFilter.GaussianBlur(180))
    luz = Image.new("RGB", (W, H), (58, 84, 64))
    return Image.composite(luz, im, glow)


def olho(d, txt, cor=GOLD, y=96):
    f = bold(32)
    d.text((M, y), txt.upper(), font=f, fill=cor)
    d.rectangle([M, y + 52, M + 84, y + 57], fill=cor)


def rodape(d, escuro):
    d.text((M, H - 78), "@carlosveiolima", font=bold(30), fill=CREAM if escuro else INK, anchor="ls")


def checa(im, nome):
    import numpy as np
    a = np.asarray(im).astype(int)
    bg = a[8, 8]
    diff = (abs(a - bg).sum(2) > 60)
    diff[:, :] &= True
    ys, xs = np.where(diff)
    if len(xs):
        l, t, r, b = xs.min(), ys.min(), W - 1 - xs.max(), H - 1 - ys.max()
        if min(l, r, t, b) < 60:
            erros.append(f"{nome}: margem {l},{t},{r},{b}")


# ---------------- slides ----------------
def capa(cfg):
    im = fundo(True)
    d = ImageDraw.Draw(im)
    olho(d, cfg["olho"], GOLD_L, y=200)
    y = headline(d, (M, 330), cfg["headline"], W - 2 * M, 560, CREAM, s0=132)
    y += 40
    d.line([(M, y), (W - M, y)], fill=(225, 220, 205), width=3)
    y += 50
    for l in wrap(d, cfg["apoio"], pf(46, 400), W - 2 * M):
        d.text((M, y), l, font=pf(46, 400), fill=CREAM)
        y += 62
    f = bold(30)
    d.text((M, H - 78), "@carlosveiolima", font=f, fill=MUTED_D, anchor="ls")
    d.text((W - M - 34, H - 78), "ARRASTA", font=f, fill=GOLD_L, anchor="rs")
    d.polygon([(W - M - 20, H - 100), (W - M, H - 89), (W - M - 20, H - 78)], fill=GOLD_L)
    return im


def mapa(spec):
    im = fundo(True)
    d = ImageDraw.Draw(im)
    olho(d, "O mapa", GOLD_L, y=70)
    yt = headline(d, (M, 150), spec["mapa_titulo"], W - 2 * M, 200, CREAM, s0=84, smin=56)
    # área do mapa
    top = max(yt + 30, 330)
    mx0, my0, mx1, my1 = 64, top, W - 64, H - 170
    latn, lats, lngo, lngl = spec["janela_mapa"]
    kx = math.cos(math.radians((latn + lats) / 2))
    wdeg = (lngl - lngo) * kx
    hdeg = latn - lats
    esc = min((mx1 - mx0) / wdeg, (my1 - my0) / hdeg)
    cx = (mx0 + mx1) / 2 - ((lngo + lngl) / 2 - lngo) * kx * esc
    cy = (my0 + my1) / 2 - (latn - (latn + lats) / 2) * esc

    def P(lat, lng):
        return (cx + (lng - lngo) * kx * esc, cy + (latn - lat) * esc)

    geo = json.load(open(os.path.join(BASE, spec["mapa"]) if not os.path.isabs(spec["mapa"]) else spec["mapa"]))
    camada = Image.new("RGBA", (W, H), (11, 21, 15, 255))   # água / fora do mapa
    cd = ImageDraw.Draw(camada)
    # terra: partidos mais escuros, barrios um pouco mais claros
    for ft in geo["features"]:
        fill = (40, 66, 50, 255) if ft["tipo"] == "barrio" else (30, 50, 38, 255)
        for r in ft["rings"]:
            pts = [P(lat, lng) for lng, lat in r]
            cd.polygon(pts, fill=fill)
    for ft in geo["features"]:
        col = (88, 118, 96, 255) if ft["tipo"] == "barrio" else (62, 86, 70, 255)
        for r in ft["rings"]:
            pts = [P(lat, lng) for lng, lat in r]
            cd.line(pts + [pts[0]], fill=col, width=2)
    # brilho dourado sob os bares do topo
    glow = Image.new("L", (W, H), 0)
    gd = ImageDraw.Draw(glow)
    for b in spec["bares"]:
        if b["pos"] <= 4:
            x, y = P(b["lat"], b["lng"])
            gd.ellipse([x - 120, y - 120, x + 120, y + 120], fill=90)
    glow = glow.filter(ImageFilter.GaussianBlur(70))
    ouro = Image.new("RGBA", (W, H), GOLD + (255,))
    camada = Image.composite(ouro, camada, glow.point(lambda v: int(v * 0.55)))
    # recorta o mapa na área
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rectangle([mx0, my0, mx1, my1], fill=255)
    base = im.convert("RGBA")
    base.paste(camada, (0, 0), Image.composite(camada.split()[3], Image.new("L", (W, H), 0), mask))
    im = base.convert("RGB")
    d = ImageDraw.Draw(im)
    # rótulos
    for nome, lat, lng in spec.get("rotulos", []):
        x, y = P(lat, lng)
        f = bold(30)
        d.text((x, y), nome, font=f, fill=CREAM, anchor="mm", stroke_width=4, stroke_fill=GREEN)
    for nome, lat, lng in spec.get("agua", []):
        x, y = P(lat, lng)
        d.text((x, y), nome, font=ital(30), fill=(120, 150, 130), anchor="mm")
    # pinos com repulsão
    R = 30
    pos = {b["pos"]: list(P(b["lat"], b["lng"])) for b in spec["bares"]}
    orig = {k: tuple(v) for k, v in pos.items()}
    for _ in range(200):
        for a in pos:
            for b in pos:
                if a >= b:
                    continue
                dx, dy = pos[b][0] - pos[a][0], pos[b][1] - pos[a][1]
                dist = math.hypot(dx, dy) or 0.01
                if dist < 2 * R + 6:
                    push = (2 * R + 6 - dist) / 2
                    ux, uy = dx / dist, dy / dist
                    pos[a][0] -= ux * push; pos[a][1] -= uy * push
                    pos[b][0] += ux * push; pos[b][1] += uy * push
    for k, (x, y) in pos.items():
        ox, oy = orig[k]
        if math.hypot(x - ox, y - oy) > 6:
            d.line([(ox, oy), (x, y)], fill=CREAM, width=3)
            d.ellipse([ox - 6, oy - 6, ox + 6, oy + 6], fill=CREAM)
    for b in sorted(spec["bares"], key=lambda b: -b["pos"]):
        x, y = pos[b["pos"]]
        p = b["pos"]
        fill = GOLD_L if p <= 4 else CREAM if p <= 7 else (170, 182, 172)
        d.ellipse([x - R - 3, y - R - 3, x + R + 3, y + R + 3], fill=GREEN)
        d.ellipse([x - R, y - R, x + R, y + R], fill=fill)
        d.text((x, y + 2), str(p), font=pf(34, 600), fill=GREEN, anchor="mm")
    # escala 1 km
    km = esc / 111.32
    sx, sy = mx0 + 50, my1 - 30
    d.line([(sx, sy), (sx + km, sy)], fill=CREAM, width=5)
    d.text((sx, sy - 14), "1 km", font=bold(30), fill=CREAM, anchor="ls")
    d.text((mx1 - 16, my0 + 16), spec.get("credito_mapa", "Limites: GCBA e IGN"), font=semi(20), fill=(150, 165, 155), anchor="ra")
    # legenda
    ly = H - 120
    lx = W - M
    itens = [("8 a 10", (170, 182, 172)), ("5 a 7", CREAM), ("1 a 4", GOLD_L)]
    for lab, cor in itens:
        tw = d.textlength(lab, font=bold(30))
        d.text((lx, ly), lab, font=bold(30), fill=CREAM, anchor="rm")
        lx -= tw + 14
        d.ellipse([lx - 26, ly - 13, lx, ly + 13], fill=cor)
        lx -= 48
    rodape(d, True)
    return im


def ranking(bares, rot, escuro):
    im = fundo(escuro)
    d = ImageDraw.Draw(im)
    tx = CREAM if escuro else INK
    sub = GOLD_L if escuro else GOLD
    olho(d, rot, GOLD_L if escuro else GOLD)
    n = len(bares)
    y0, y1 = 200, H - 150
    rh = (y1 - y0) / max(n, 4) if n >= 4 else (y1 - y0) / 3.2
    xnum, xtxt, xr = M, M + 150, W - M
    for i, b in enumerate(bares):
        y = y0 + i * rh + 20
        d.text((xnum, y + 4), f"{b['pos']:02d}", font=pf(92, 500), fill=GOLD if not escuro else GOLD_L)
        # coluna direita
        d.text((xr, y + 12), "MÉDIA", font=bold(24), fill=tx, anchor="ra")
        d.text((xr, y + 52), b["media"], font=pf(86, 500), fill=GOLD if not escuro else GOLD_L, anchor="ra")
        colw = xr - xtxt - 200
        nf = bold(54)
        s = 54
        while d.textlength(b["nome"], font=nf) > colw + 60 and s > 38:
            s -= 2; nf = bold(s)
        d.text((xtxt, y), b["nome"], font=nf, fill=tx)
        yy = y + s + 16
        d.text((xtxt, yy), f"{b['bairro']} · {b['n']} cervejas", font=semi(36), fill=sub)
        yy += 52
        for l in wrap(d, "melhor: " + b["melhor"], ital(32), colw):
            d.text((xtxt, yy), l, font=ital(32), fill=tx)
            yy += 40
        if i < n - 1:
            ly = y0 + (i + 1) * rh
            d.line([(M, ly), (W - M, ly)], fill=(GOLD if not escuro else (120, 110, 80)), width=2)
    rodape(d, escuro)
    return im


def virada(v):
    im = fundo(False)
    d = ImageDraw.Draw(im)
    olho(d, "A virada", GOLD)
    y = headline(d, (M, 200), v["titulo"], W - 2 * M, 260, INK, ouro=GOLD, s0=100)
    y += 30
    d.text((M - 6, y - 20), v["nota"], font=pf(210, 500), fill=GOLD)
    nx = M + d.textlength(v["nota"], font=pf(210, 500)) + 30
    cw = W - M - nx
    yy = y + 30
    for l in wrap(d, v["cerveja"], bold(38), cw):
        d.text((nx, yy), l, font=bold(38), fill=INK); yy += 46
    d.text((nx, yy + 4), v["cervejaria"], font=semi(34), fill=GOLD); yy += 50
    d.text((nx, yy + 4), v["bar"], font=ital(32), fill=INK)
    y += 290
    for l in wrap(d, v["texto"], pf(44, 400), W - 2 * M):
        d.text((M, y), l, font=pf(44, 400), fill=INK); y += 58
    y = max(y + 60, H - 330)
    for l in wrap(d, v["fecho"], bold(42), W - 2 * M):
        d.text((M, y), l, font=bold(42), fill=INK); y += 52
    rodape(d, False)
    return im


def melhores(itens, cidade):
    im = fundo(False)
    d = ImageDraw.Draw(im)
    olho(d, f"{cidade} · As 5 melhores", GOLD)
    headline(d, (M, 180), "O que eu bebi de melhor", W - 2 * M, 110, INK, s0=84)
    y0, y1 = 320, H - 140
    rh = (y1 - y0) / 5
    for i, b in enumerate(itens):
        y = y0 + i * rh + 6
        cw = W - 2 * M - 170
        nf, s = bold(46), 46
        while d.textlength(b["cerveja"], font=nf) > cw and s > 32:
            s -= 2; nf = bold(s)
        d.text((M, y), b["cerveja"], font=nf, fill=INK)
        d.text((M, y + s + 12), b["cervejaria"], font=semi(34), fill=GOLD)
        d.text((M, y + s + 58), "onde: " + b["onde"], font=ital(32), fill=INK)
        d.text((W - M, y + 40), b["nota"], font=pf(78, 500), fill=GOLD, anchor="ra")
        if i < 4:
            ly = y0 + (i + 1) * rh - 8
            d.line([(M, ly), (W - M, ly)], fill=GOLD, width=2)
    rodape(d, False)
    return im


def numeros(nums, cidade, titulo):
    im = fundo(False)
    d = ImageDraw.Draw(im)
    olho(d, f"{cidade} · Em números", GOLD)
    headline(d, (M, 180), titulo, W - 2 * M, 200, INK, ouro=GOLD, s0=84)
    y0, y1 = 420, H - 150
    rh = (y1 - y0) / len(nums)
    for i, (v, lab) in enumerate(nums):
        y = y0 + i * rh
        d.text((M - 4, y + rh / 2), v, font=pf(150, 500), fill=GOLD, anchor="lm")
        ls = wrap(d, lab, bold(46), W - 2 * M - 330)
        ly = y + rh / 2 + 16 - (len(ls) - 1) * 28
        for j, l in enumerate(ls):
            d.text((M + 320, ly + j * 56), l, font=bold(46), fill=INK, anchor="lm")
        if i < len(nums) - 1:
            d.line([(M, y + rh), (W - M, y + rh)], fill=GOLD, width=2)
    rodape(d, False)
    return im


def leitura(L, cta):
    im = fundo(True)
    d = ImageDraw.Draw(im)
    olho(d, "A leitura", GOLD_L)
    y = headline(d, (M, 200), L["titulo"], W - 2 * M, 250, CREAM, s0=96)
    y += 36
    for l in wrap(d, L["texto"], pf(44, 400), W - 2 * M):
        d.text((M, y), l, font=pf(44, 400), fill=CREAM); y += 58
    y += 40
    d.line([(M, y), (W - M, y)], fill=(225, 220, 205), width=2)
    y += 50
    y = headline(d, (M, y), "*" + L["pergunta"].replace(" ", "* *") + "*", W - 2 * M, min(260, H - 300 - y), GOLD_L, s0=80, smin=44)
    y += 30
    for l in wrap(d, cta, bold(38), W - 2 * M):
        d.text((M, y), l, font=bold(38), fill=CREAM); y += 48
    rodape(d, True)
    return im


def main():
    spec = json.load(open(sys.argv[1]))
    out = spec["saida"]
    os.makedirs(os.path.join(out, "upload"), exist_ok=True)
    slides = [("capa", capa(spec["capa"])), ("mapa", mapa(spec))]
    bl = spec["blocos"]
    bares = {b["pos"]: b for b in spec["bares"]}
    escuro = False
    for i, (a, z) in enumerate(bl):
        slides.append((f"ranking_{a:02d}-{z:02d}", ranking([bares[p] for p in range(a, z + 1)], f"O ranking · {a} a {z}", escuro)))
        escuro = not escuro
        if i == 1:
            slides.append(("virada", virada(spec["virada"])))
            escuro = True
    if spec.get("numeros"):
        slides.append(("numeros", numeros(spec["numeros"], spec["cidade"], spec.get("numeros_titulo", "A viagem em números"))))
    else:
        slides.append(("melhores", melhores(spec["melhores"], spec["cidade"])))
    L = spec["leitura"]
    slides.append(("leitura", leitura(L, L["cta"])))
    if len(slides) > 10:
        sys.exit("mais de 10 slides")
    files = []
    for i, (nome, im) in enumerate(slides, 1):
        fn = f"slide_{i:02d}_{nome}"
        checa(im, fn)
        im.save(os.path.join(out, fn + ".png"))
        im.save(os.path.join(out, "upload", fn + ".jpg"), quality=93)
        files.append(fn)
    if spec.get("leitura_tiktok"):
        im = leitura(L, spec["leitura_tiktok"]["cta"])
        fn = f"slide_{len(slides):02d}_leitura_tiktok"
        im.save(os.path.join(out, fn + ".png"))
        im.save(os.path.join(out, "upload", fn + ".jpg"), quality=93)
    # folha de contato
    th = [Image.open(os.path.join(out, f + ".png")).resize((270, 360)) for f in files]
    cols = 5
    sheet = Image.new("RGB", (cols * 280 + 10, ((len(th) + cols - 1) // cols) * 370 + 10), (255, 255, 255))
    for i, t in enumerate(th):
        sheet.paste(t, (10 + (i % cols) * 280, 10 + (i // cols) * 370))
    sheet.save(os.path.join(out, "_folha_contato.png"))
    print(f"{len(files)} slides em {out}")
    if erros:
        print("ATENÇÃO margens:", *erros, sep="\n  ")
        sys.exit(2)


if __name__ == "__main__":
    main()
