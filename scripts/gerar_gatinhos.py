"""
Gera os gatinhos em pixel art (PNG e GIF) usados no README.

Rode uma vez (precisa do Pillow):  pip install pillow
    python scripts/gerar_gatinhos.py

Estilo: contorno escuro grosso, cores chapadas e cabeca grande.

Letras do desenho:
  K contorno   E olho   W pelo   T sombra do pelo   P rosa
  R roupa de morango   D sombra da roupa   Y sementinha   G g folha
  . transparente
"""
from pathlib import Path
from PIL import Image

ASSETS = Path(__file__).resolve().parent.parent / "assets"
ESCALA = 4  # cada pixel da arte vira um quadrado 4x4

# ---------------------------------------------------------------- gato andando (virado para a esquerda)
CORPO = """
..........................KKK.
.........................KWWWK
..K......K..............KWWWK.
.KPK....KPK............KWWTK..
.KPPKKKKPPK...........KWWTK...
.KWWWWWWWWK..........KWWTK....
KWWWWWWWWWWK....KKKKKKWWK.....
KWWWEWWWEWWWKKKKWWWWWWWWK.....
KWWWEWWWEWWWWWWWWWWWWWWWK.....
KWPWWWWWWWPWWWWWWWWWWWWWWK....
.KWWWWKWWWWWWWWWWWWWWWWWWK....
..KKWWWWWWWTWWWWWWWWWWWWWWK...
"""

PERNAS_1 = """
...KTTTTTTTKWWWWWWWWWWWWWWK...
..KWWTTKKKKKTTWWWWWWWWTTTTWK..
.KWWTKK...KWTTKKKKKKKKTTKWWK..
KWWTK....KWWTK.......KTTKKWWK.
KWTK....KWWTK.........KTK.KWWK
KKK.....KWTK...........KK..KKK
........KKK...................
"""

PERNAS_2 = """
...KTTTTTTTKWWWWWWWWWWWWWWK...
...KWWTKKKKKTTWWWWWWWWTTTWK...
....KWWK..KWTTKKKKKKKTTWWK....
....KWTK..KWTK......KTTWK.....
....KWTK..KWTK.....KWTWK......
....KKKK..KKKK.....KKKK.......
"""

PERNAS_3 = """
...KTTTTTTTKWWWWWWWWWWWWWWK...
..KWWTTKKKKKTTWWWWWWWWTTTWK...
..KWWTK...KWTTKKKKKKKTTTWWK...
.KWWTK....KWTK......KTTKKWWK..
.KWTK.....KWTK.......KTK.KWWK.
.KKK......KKKK........KK..KKK.
"""

# ---------------------------------------------------------------- gato sentado (de frente)
SENTADO = """
.KK.............KK....
KPPK...........KPPK...
KPWWKKKKKKKKKKKWWPK...
KWWWWWWWWWWWWWWWWWK...
KWWWWWWWWWWWWWWWWWK...
KWWWEEWWWWWWWEEWWWK...
KWWWEEWWWWWWWEEWWWK...
KWWWWWWWWPWWWWWWWWK...
KWPPWWWWWKWWWWWPPWK...
.KWWWWWWKWKWWWWWWK....
..KKWWWWWWWWWWWKK.....
...KKKWWWWWWWKKK...KK.
...KWWWWWWWWWWWK..KWWK
..KWWWWWWWWWWWWWK.KWWK
..KWWWWWWWWWWWWWK.KWWK
.KWWWWWWWWWWWWWWWKKWK.
.KWWWWWWWWWWWWWWWKWWK.
.KWWTWWWWWWWWWTWWWWK..
.KWWTWWWWWWWWWTWWWK...
.KWWWKWWWWWWWKWWWK....
.KTTTKWWWKWWWKTTTK....
.KKKKKKKKKKKKKKKKK....
"""

# ---------------------------------------------------------------- gato com roupa de morango
MORANGO = """
........KKK.............
......KKGGGKK...........
.KK..KGgGKGgGK..KK......
KPWK.KKKKKKKKK.KWPK.....
KPWKKRRRRRRRRRKKWPK.....
KWRRRRYRRRRRYRRRRWK.....
KRRRRKKKKKKKKKRRRRK.....
KRRRKWWWWWWWWWKRRRK.....
KRYKWWWWWWWWWWWKRYK.....
KRRKWWEEWWWEEWWKRRK.....
KRRKWWEEWWWEEWWKRRK.....
KRRKWPPWWPWWPPWKRRK.....
KRRKWWWWWKWWWWWKRRK.....
.KRRKWWWKWKWWWKRRK......
..KRRKKWWWWWKKRRK...KK..
..KKRRKKKKKKKRRKK..KWWK.
.KRRYRRRRYRRRRYRRK.KWWK.
.KRRRRRRRRRRRRRDRK.KWWK.
KRRRYRRRRYRRRRRDDKKWWK..
KRYRRRRRYRRRRYRDDKWWK...
KRRRRRRRRRRRRRRDDKWK....
KWWWKRRRRRRRRKWWWKK.....
KWWWKKKKKKKKKKWWWK......
KKKKK........KKKKK......
"""

# ---------------------------------------------------------------- gato dormindo
DORMINDO = """
.KK....KK.................
KPWK..KPWK................
KWWWKKWWWKKKKKKKKKKK......
KWWWWWWWWWWWWWWWWWWWKK....
KWEEWWWEEWWWWWWWWWWWWWK...
KWWWWWWWWWWWWWWWWWWWWWWK..
KWPWWKWWPWWWWWWWWWWWWWWK..
.KWWWWWWWWWWWWWWWWWWWWWK..
KWWWKKKKWWWWWWWWWWWWWWWWK.
KTTWKWWTKWWWWWWWWWWWWTTWK.
KKKKKKKKKTTTTTTTTTTTTTTK..
........KKKKKKKKKKKKKKK...
"""

# ---------------------------------------------------------------- andando e dormindo com roupa de morango
CABECA_MORANGO = """
......KKK.......................
....KKGGGKK..................KKK
.KK.KGgKgGK.KK..............KWWWK
KPWKKKKKKKKKWPK............KWWWK.
KPWRRRYRRRRRWPK...........KWWTK..
KRRRRRRRRRYRRRK..........KWWTK...
KRYRKKKKKKKRRRRK........KWWTK....
KRRKWWWWWWWKRRRKKKKKKKKKKWWK.....
KRKWWEWWWEWWKRRRRYRRRRRYRRRK.....
KRKWWEWWWEWWKRYRRRRRRYRRRRRRK....
KRKWPWWWWWPWKRRRRRYRRRRRRRYRK....
KRKWWWWPWWWWKRRYRRRRRRRYRRRRK....
KRRKWWWWWWWKRRRRRRRYRRRRRRRDK....
.KRRKKKKKKKRRRRYRRRRRRRRYRDDK....
"""

DORMINDO_MORANGO = """
.....KKK......................
...KKGGGKK....................
KK.KGgKgGK.KK.................
KPWKKKKKKKKWPK....KKKKKKKK....
KRRRRYRRRRRRRK..KKRRRRYRRRKK..
KRRKKKKKKKKRRRKKRRYRRRRRRRRRK.
KRKWWWWWWWWKRRRRRRRRRRRYRRRRK.
KRKWWWWWWWWKRRYRRRRYRRRRRRRRDK
KRKWKKWWKKWKRRRRRRRRRRYRRRRDDK
KRKPWWWWWWPKRRRRYRRRRRRRRRDDDK
KRRKWWKKWWKRRRRRRRRRRYRRRDDDDK
KWWWKKKKKKWWWRRRRRRRRRRRDDDWWK
KKKKK..KKKKKKKKKKKKKKKKKKKKKKK
"""


def pernas_morango(pernas):
    """Reaproveita as patas do gato andando: em cima vira roupa, embaixo fica a patinha."""
    linhas = pernas.strip("\n").split("\n")[1:]
    saida = []
    for i, l in enumerate(linhas):
        l = l.ljust(32, ".")
        saida.append(l.replace("W", "R").replace("T", "D") if i <= 1 else l.replace("T", "W"))
    return "\n".join(saida)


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
COMUM = dict(K="#2a1d1d", P="#f6a5a0", R="#e84a4a", D="#c73b3b", Y="#ffc04d", G="#4f9a5a", g="#2f6e40")
PALETAS = {
    "branco":  dict(COMUM, W="#fdf6ea", T="#e3d7c6", E="#2a1d1d"),
    "laranja": dict(COMUM, W="#f7b267", T="#e08e3c", E="#2a1d1d"),
    "cinza":   dict(COMUM, W="#c3c8cf", T="#9aa1ab", E="#2a1d1d"),
    "creme":   dict(COMUM, W="#f3dfbf", T="#dcc29a", E="#2a1d1d"),
    "preto":   dict(COMUM, W="#45455a", T="#33334a", E="#ffd75e"),
}
EXTRAS = dict(L="#c9ccd6", T="#1f2a44", C="#8be9fd", Y="#c77dff", y="#9d4edd")


# ---------------------------------------------------------------- transformacoes
def grade(texto):
    linhas = texto.strip("\n").split("\n")
    w = max(len(l) for l in linhas)
    return [list(l.ljust(w, ".")) for l in linhas]


def texto(g):
    return "\n".join("".join(l) for l in g)


def piscando(arte):
    """Fecha os olhos: a linha de cima do olho vira pelo e a de baixo vira tracinho."""
    g = grade(arte)
    for y in range(len(g)):
        for x in range(len(g[0])):
            if g[y][x] == "E":
                abaixo = y + 1 < len(g) and g[y + 1][x] == "E"
                g[y][x] = "W" if abaixo else "K"
    return texto(g)


POSES = {
    "andando-1": CORPO + PERNAS_1,
    "andando-2": CORPO + PERNAS_2,
    "andando-3": CORPO + PERNAS_3,
    "sentado": SENTADO,
    "piscando": piscando(SENTADO),
    "morango": MORANGO,
    "morango-piscando": piscando(MORANGO),
    "dormindo": piscando(DORMINDO),
    "morango-andando-1": CABECA_MORANGO.strip("\n") + "\n" + pernas_morango(PERNAS_1),
    "morango-andando-2": CABECA_MORANGO.strip("\n") + "\n" + pernas_morango(PERNAS_2),
    "morango-andando-3": CABECA_MORANGO.strip("\n") + "\n" + pernas_morango(PERNAS_3),
    "morango-dormindo": DORMINDO_MORANGO,
}
# o gato andando foi desenhado virado para a esquerda; salvamos virado para a direita
VIRAR = {"andando-1", "andando-2", "andando-3",
         "morango-andando-1", "morango-andando-2", "morango-andando-3"}


# ---------------------------------------------------------------- imagens
def hex2rgba(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def desenhar(arte, cores, contorno=False, espelhar=False, cor_contorno=None):
    linhas = arte.strip("\n").split("\n")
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
                if (x, y) not in cheio and any(
                        (x + dx, y + dy) in cheio for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    px[x, y] = hex2rgba(cor_contorno or cores.get("O", "#2a1d1d"))
    return img.resize((img.width * ESCALA, img.height * ESCALA), Image.NEAREST)


def salvar_gif(quadros, caminho, duracao):
    convertidos = []
    for q in quadros:
        p = q.convert("RGB").convert("P", palette=Image.ADAPTIVE, colors=31)
        mascara = q.getchannel("A").point(lambda a: 255 if a < 128 else 0)
        p.paste(31, mask=mascara)
        convertidos.append(p)
    convertidos[0].save(caminho, save_all=True, append_images=convertidos[1:],
                        duration=duracao, loop=0, transparency=31, disposal=2)


def main():
    ASSETS.mkdir(exist_ok=True)
    for velho in ASSETS.glob("gato-*"):
        velho.unlink()
    for nome, cores in PALETAS.items():
        for pose, arte in POSES.items():
            desenhar(arte, cores, espelhar=pose in VIRAR).save(ASSETS / f"gato-{nome}-{pose}.png")

    # GIFs animados para o README
    c = PALETAS["branco"]
    ciclo = ["morango-andando-1", "morango-andando-3", "morango-andando-2", "morango-andando-3"]
    salvar_gif([desenhar(POSES[p], c, espelhar=True) for p in ciclo], ASSETS / "gato-andando.gif", 150)
    salvar_gif([desenhar(POSES["morango"], c), desenhar(POSES["morango-piscando"], c)],
               ASSETS / "gato-piscando.gif", [2400, 180])
    print("Gatinhos gerados em", ASSETS)


if __name__ == "__main__":
    main()
