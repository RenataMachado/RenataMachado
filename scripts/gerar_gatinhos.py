"""
Gera os gatinhos em pixel art (PNG e GIF) usados no README.

Rode uma vez (precisa do Pillow):  pip install pillow
    python scripts/gerar_gatinhos.py

Cada sprite e desenhado so com o preenchimento; o contorno e criado
automaticamente em volta de todo pixel preenchido.
"""
from pathlib import Path
from PIL import Image

ASSETS = Path(__file__).resolve().parent.parent / "assets"
ESCALA = 4  # cada pixel da arte vira um quadrado 4x4

# ---------------------------------------------------------------- sprites
# B = pelo, S = listra/mancha, W = branco, P = rosa, E = olho, K = linha interna
ANDANDO_A = """
..............B...B.
..............BP.PB.
B............BBBBBBB
B............BBEBEBB
B............BBWPWBB
.B............BWWWB.
..BBSBBSBBSBBBBBBB..
..BBSBBSBBSBBBBBB...
..BBBBBBBBBBBBBBB...
..WWBBBBBBBBBWWBB...
..B..B.....B..B.....
..W..W.....W..W.....
"""

ANDANDO_B = """
..............B...B.
..............BP.PB.
.B...........BBBBBBB
B............BBEBEBB
B............BBWPWBB
.B............BWWWB.
..BBSBBSBBSBBBBBBB..
..BBSBBSBBSBBBBBB...
..BBBBBBBBBBBBBBB...
..WWBBBBBBBBBWWBB...
...BB.......BB......
...WW.......WW......
"""

SENTADO = """
B.......B....
BB.....BB....
BPBBBBBPB....
BBBBBBBBB....
BBEBBBEBB....
BBBWPWBBB....
.BBWWWBB.....
..BBBBB......
.BBWWWBB.....
.BSWWWSBB....
BBSWWWSBB..B.
BBBWWWBBB..B.
BBBWWWBBBBBB.
.WWBBBWW.....
"""

SENTADO_PISCA = SENTADO.replace("BBEBBBEBB", "BKKBBBKKB")

DORMINDO = """
.............B...B
.............BP.PB
....SBBSBBSBBBBBBB
..BBBBBBBBBBBBKBKB
.BBBBBBBBBBBBBWPWB
BBBBBBBBBBBBBBBWBB
BBBBBBBBBBBBBBBBB.
SSSBBBBBBBBWWWWW..
"""

NOTEBOOK = """
.LLLLLLLLLL.
.LTTTTTTTTL.
.LTCTTTTTTL.
.LTTTCCTTTL.
.LTCTTTTTTL.
.LTTTTTTTTL.
.LLLLLLLLLL.
LLLLLLLLLLLL
"""

NOVELO = """
..YYYY..
.YyYYyY.
YYyYYyYY
YyYYYYyY
YYyYYyYY
.YyYYyY.
..YYYY..
"""

# ---------------------------------------------------------------- cores
PALETAS = {
    "laranja": dict(B="#f4a259", S="#d9772b", W="#fff4e6", P="#f7a8b8", E="#2b2024", K="#8a4a1f", O="#3b2a2a"),
    "cinza":   dict(B="#a7adb5", S="#6f767f", W="#f5f5f7", P="#f7a8b8", E="#1f2328", K="#4b525b", O="#2a2d33"),
    "branco":  dict(B="#fdf8ef", S="#f4a259", W="#ffffff", P="#f7a8b8", E="#2b2024", K="#9a8a80", O="#4a3b3b"),
    "preto":   dict(B="#3a3a4a", S="#2a2a36", W="#ececf2", P="#f7a8b8", E="#f6d55c", K="#8a8aa6", O="#9a9ab8"),
    "creme":   dict(B="#f1dcb8", S="#8a6a55", W="#fffaf0", P="#f7a8b8", E="#3d6fd1", K="#8a6a55", O="#4a3a30"),
}
EXTRAS = dict(L="#c9ccd6", T="#1f2a44", C="#8be9fd", Y="#c77dff", y="#9d4edd")


def hex2rgba(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def desenhar(arte, cores, contorno=True, espelhar=False):
    linhas = [l for l in arte.strip("\n").split("\n")]
    largura = max(len(l) for l in linhas)
    linhas = [l.ljust(largura, ".") for l in linhas]
    if espelhar:
        linhas = [l[::-1] for l in linhas]
    pad = 1 if contorno else 0
    img = Image.new("RGBA", (largura + 2 * pad, len(linhas) + 2 * pad), (0, 0, 0, 0))
    px = img.load()
    for y, linha in enumerate(linhas):
        for x, c in enumerate(linha):
            if c != ".":
                px[x + pad, y + pad] = hex2rgba(cores[c])
    if contorno:
        w, h = img.size
        cheio = {(x, y) for x in range(w) for y in range(h) if px[x, y][3]}
        for x in range(w):
            for y in range(h):
                if (x, y) in cheio:
                    continue
                if any((x + dx, y + dy) in cheio for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    px[x, y] = hex2rgba(cores["O"])
    return img.resize((img.width * ESCALA, img.height * ESCALA), Image.NEAREST)


def salvar_gif(quadros, caminho, duracao):
    # GIF precisa de paleta; a cor 0 fica transparente
    convertidos = []
    for q in quadros:
        fundo = Image.new("RGBA", q.size, (0, 0, 0, 0))
        fundo.alpha_composite(q)
        p = fundo.convert("RGB").convert("P", palette=Image.ADAPTIVE, colors=31)
        # remapeia: pixels transparentes recebem o indice 31
        mascara = fundo.getchannel("A").point(lambda a: 255 if a < 128 else 0)
        p.paste(31, mask=mascara)
        convertidos.append(p)
    convertidos[0].save(caminho, save_all=True, append_images=convertidos[1:],
                        duration=duracao, loop=0, transparency=31, disposal=2)


def main():
    ASSETS.mkdir(exist_ok=True)
    for nome, cores in PALETAS.items():
        desenhar(ANDANDO_A, cores).save(ASSETS / f"gato-{nome}-andando-1.png")
        desenhar(ANDANDO_B, cores).save(ASSETS / f"gato-{nome}-andando-2.png")
        desenhar(SENTADO, cores).save(ASSETS / f"gato-{nome}-sentado.png")
        desenhar(SENTADO_PISCA, cores).save(ASSETS / f"gato-{nome}-piscando.png")
        desenhar(DORMINDO, cores).save(ASSETS / f"gato-{nome}-dormindo.png")

    desenhar(NOTEBOOK, {**EXTRAS, "O": "#2a2d33"}).save(ASSETS / "notebook.png")
    desenhar(NOVELO, {**EXTRAS, "O": "#3c1a5b"}).save(ASSETS / "novelo.png")

    # GIFs animados para a secao "Sobre mim"
    cores = PALETAS["cinza"]
    salvar_gif([desenhar(ANDANDO_A, cores), desenhar(ANDANDO_B, cores)],
               ASSETS / "gato-andando.gif", 220)
    sentado, pisca = desenhar(SENTADO, cores), desenhar(SENTADO_PISCA, cores)
    salvar_gif([sentado, sentado, sentado, sentado, pisca], ASSETS / "gato-piscando.gif", 400)
    print("Gatinhos gerados em", ASSETS)


if __name__ == "__main__":
    main()
