"""
Gera assets/banner.png: gatinhos de morango programando numa florestinha.

    python scripts/gerar_banner.py      (precisa do Pillow)
"""
import random
from PIL import Image, ImageDraw

import gerar_gatinhos as gg

gg.ESCALA = 1  # desenha na resolucao original e amplia so no final
W, H, ESCALA_FINAL = 200, 64, 6
CONTORNO = "#2a1d1d"
CHAO = 47

LAPTOP_COSTAS = """
.LLLLLLLLLLLL.
.LLLLLLLLLLLL.
.LLLLLPLPLLLL.
.LLLLLPPPLLLL.
.LLLLLPPPLLLL.
.LLLLLLLLLLLL.
.LLLLLLLLLLLL.
DDDDDDDDDDDDDD
"""

MORANGUINHO = """
.GgG.
RRRRR
RYRYR
RRRRR
.RYR.
..R..
"""

COGUMELO = """
.RRRR.
RWRRWR
RRRRRR
..WW..
..WW..
"""

FLOR = """
.Y.
YCY
.Y.
.G.
"""

FLOR_ROSA = """
.P.
PCP
.P.
.G.
"""


def colar(base, spr, x_centro, y_base):
    base.alpha_composite(spr, (int(x_centro - spr.width / 2), int(y_base - spr.height)))


def arvore_redonda(d, cx, base, r, cores, contorno=True):
    tronco_h = max(4, r // 2)
    d.rectangle([cx - 1, base - tronco_h - r, cx + 1, base], fill=cores["T"],
                outline=CONTORNO if contorno else None)
    d.ellipse([cx - r, base - tronco_h - 2 * r, cx + r, base - tronco_h], fill=cores["G"],
              outline=CONTORNO if contorno else None)
    # brilho e sombrinhas
    d.ellipse([cx - r + 2, base - tronco_h - 2 * r + 2, cx - r // 3, base - tronco_h - r - 1], fill=cores["h"])
    for dx, dy in ((r // 3, -r), (-r // 4, -r // 2), (r // 2, -r // 2 - 2)):
        d.point((cx + dx, base - tronco_h - r + dy + r // 2), fill=cores["g"])


def pinheiro(d, cx, base, alt, cores, contorno=True):
    larg = alt // 2
    d.rectangle([cx - 1, base - 3, cx + 1, base], fill=cores["T"], outline=CONTORNO if contorno else None)
    topo = base - alt
    andares = 3
    for k in range(andares):
        y0 = topo + k * (alt - 3) // (andares + 1)
        y1 = y0 + (alt - 3) // 2
        meia = larg * (k + 2) // (andares + 2)
        d.polygon([(cx, y0), (cx - meia, y1), (cx + meia, y1)], fill=cores["G"],
                  outline=CONTORNO if contorno else None)
        d.line([cx - 1, y0 + 2, cx - meia // 2, y1 - 1], fill=cores["h"])


def main():
    rnd = random.Random(5)
    img = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(img)

    # ceu em faixas, do azulzinho ao creme
    faixas = ["#d6eeff", "#dff1ff", "#e8f4fb", "#f1f5f1", "#f8f4ea"]
    for i, cor in enumerate(faixas):
        d.rectangle([0, i * 8, W, i * 8 + 8], fill=cor)
    d.rectangle([0, 40, W, H], fill=faixas[-1])

    # sol e nuvens
    d.ellipse([168, 5, 180, 17], fill="#ffe08a", outline="#f2c94c")
    for x, y, w in ((22, 9, 18), (96, 6, 22), (140, 15, 14)):
        d.ellipse([x, y, x + w, y + 6], fill="#ffffff", outline="#cfe3f3")
        d.ellipse([x + w // 4, y - 3, x + w // 4 + w // 2, y + 4], fill="#ffffff", outline="#cfe3f3")
        d.rectangle([x + 2, y + 2, x + w - 2, y + 5], fill="#ffffff")

    # colinas
    d.ellipse([-30, 30, 90, 70], fill="#cfe8c4")
    d.ellipse([60, 34, 170, 70], fill="#c3e2b6")
    d.ellipse([140, 28, 250, 70], fill="#cfe8c4")

    # arvores do fundo, mais claras e sem contorno
    fundo = dict(G="#9fd294", h="#bfe5b3", g="#86c07c", T="#b08a6a")
    for x in range(4, W, 15):
        x += rnd.randint(-3, 3)
        if rnd.random() < 0.5:
            arvore_redonda(d, x, CHAO, rnd.randint(5, 7), fundo, contorno=False)
        else:
            pinheiro(d, x, CHAO, rnd.randint(14, 18), fundo, contorno=False)

    # gramado
    d.rectangle([0, CHAO, W, H], fill="#a9d98f")
    d.line([0, CHAO, W, CHAO], fill="#8cc777")
    d.line([0, CHAO + 1, W, CHAO + 1], fill="#8cc777")
    for x in range(2, W, 7):
        y = CHAO + rnd.choice([4, 9, 13])
        d.point((x + rnd.randint(0, 3), y), fill="#6fb35e")
        d.point((x + rnd.randint(0, 3) + 2, y - 1), fill="#6fb35e")

    # arvores da frente
    frente = dict(G="#5fae63", h="#86c97f", g="#4a9450", T="#8a5a3c")
    arvore_redonda(d, 16, CHAO + 3, 13, frente)
    pinheiro(d, 40, CHAO + 2, 30, frente)
    pinheiro(d, 160, CHAO + 2, 26, frente)
    arvore_redonda(d, 186, CHAO + 4, 14, frente)

    # toalha de piquenique xadrez
    toalha = Image.new("RGBA", (70, 10))
    td = ImageDraw.Draw(toalha)
    for yy in range(10):
        for xx in range(70):
            claro = (xx // 3 + yy // 2) % 2
            td.point((xx, yy), fill="#f6f1ea" if claro else "#e84a4a")
    mascara = Image.new("L", (70, 10), 0)
    ImageDraw.Draw(mascara).polygon([(6, 0), (64, 0), (69, 9), (0, 9)], fill=255)
    tela_toalha = Image.new("RGBA", (70, 10))
    tela_toalha.paste(toalha, (0, 0), mascara)
    img.alpha_composite(tela_toalha, (60, 51))
    d.line([66, 51, 124, 51], fill="#c73b3b")

    # enfeites no chao
    cores = {"G": "#4f9a5a", "g": "#2f6e40", "R": "#e84a4a", "Y": "#ffd75e", "W": "#fff6ec",
             "P": "#f6a5a0", "C": "#f28c3c"}
    for x, y, arte, contorno in [(30, 62, COGUMELO, True), (140, 60, COGUMELO, True), (52, 59, MORANGUINHO, True),
                                 (134, 63, MORANGUINHO, True), (8, 62, FLOR, False), (100, 63, FLOR_ROSA, False),
                                 (172, 62, FLOR, False), (196, 60, FLOR_ROSA, False), (126, 56, FLOR, False)]:
        colar(img, gg.desenhar(arte, cores, contorno=contorno, cor_contorno=CONTORNO), x, y)

    # gatinhos de morango programando e um dormindo
    laptop = gg.desenhar(LAPTOP_COSTAS, {"L": "#c9ccd6", "P": "#f7a8b8", "D": "#8b8fa0"},
                         contorno=True, cor_contorno=CONTORNO)
    p, poses = gg.PALETAS, gg.POSES
    colar(img, gg.desenhar(poses["morango"], p["branco"]), 80, 58)
    colar(img, laptop, 78, 62)
    colar(img, gg.desenhar(poses["morango"], p["laranja"], espelhar=True), 108, 58)
    colar(img, laptop, 106, 62)
    colar(img, gg.desenhar(poses["morango-dormindo"], p["cinza"]), 176, 61)

    final = img.resize((W * ESCALA_FINAL, H * ESCALA_FINAL), Image.NEAREST)
    final.save(gg.ASSETS / "banner.png")
    print("banner.png gerado")


if __name__ == "__main__":
    main()
