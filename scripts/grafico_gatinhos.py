"""
Gera dois SVGs animados com gatinhos em pixel art, a partir dos seus dados
do GitHub:

  assets/grafico-gatinhos.svg   contribuicoes dos ultimos 31 dias
  assets/estatisticas.svg       numeros do perfil e linguagens mais usadas

Usa so a biblioteca padrao do Python (nada para instalar).

Uso:
    GITHUB_TOKEN=xxx python scripts/grafico_gatinhos.py RenataMachado
    python scripts/grafico_gatinhos.py --demo        # dados de exemplo
"""
import base64
import datetime as dt
import json
import math
import os
import random
import sys
import urllib.request
from functools import lru_cache
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ASSETS = RAIZ / "assets"
DIAS = 31
ESC = 0.5  # os PNGs estao em 4x; 0.5 mostra cada pixel da arte com 2 px

FUNDO = "#fff6ec"
BORDA = "#ecdcc8"
GRADE = "#f1e3d1"
TEXTO = "#3b2a2a"
TEXTO_FRACO = "#8a7565"
DESTAQUE = "#e8577a"
FONTE = "Segoe UI, Ubuntu, Helvetica, Arial, sans-serif"

QUERY = """
query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
      totalCount
      nodes {
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""


# ------------------------------------------------------------------ dados
def buscar_dados(usuario, token):
    corpo = json.dumps({"query": QUERY, "variables": {"login": usuario}}).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=corpo,
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "grafico-gatinhos"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        dados = json.load(resp)
    if "errors" in dados:
        raise SystemExit(f"Erro da API do GitHub: {dados['errors']}")
    u = dados["data"]["user"]
    cc = u["contributionsCollection"]
    cal = cc["contributionCalendar"]
    hoje = dt.date.today().isoformat()
    dias = [d for w in cal["weeks"] for d in w["contributionDays"] if d["date"] <= hoje][-DIAS:]

    linguagens = {}
    for repo in u["repositories"]["nodes"]:
        for e in repo["languages"]["edges"]:
            nome = e["node"]["name"]
            atual = linguagens.get(nome, [0, e["node"]["color"] or "#8b949e"])
            atual[0] += e["size"]
            linguagens[nome] = atual

    return {
        "total": cal["totalContributions"],
        "dias": [(d["date"], d["contributionCount"]) for d in dias],
        "commits": cc["totalCommitContributions"],
        "prs": cc["totalPullRequestContributions"],
        "issues": cc["totalIssueContributions"],
        "repos": u["repositories"]["totalCount"],
        "estrelas": sum(r["stargazerCount"] for r in u["repositories"]["nodes"]),
        "seguidores": u["followers"]["totalCount"],
        "linguagens": linguagens,
    }


def dados_demo():
    random.seed(7)
    hoje = dt.date.today()
    dias = []
    for i in range(DIAS):
        data = hoje - dt.timedelta(days=DIAS - 1 - i)
        v = random.choice([0, 0, 1, 2, 3, 5, 8])
        if i in (17, 18):
            v += 9
        if i == 26:
            v = 22
        dias.append((data.isoformat(), v))
    return {
        "total": 168, "dias": dias, "commits": 131, "prs": 6, "issues": 3,
        "repos": 12, "estrelas": 4, "seguidores": 10,
        "linguagens": {"Python": [52000, "#3572A5"], "JavaScript": [9000, "#f1e05a"],
                       "HTML": [6000, "#e34c26"], "CSS": [3000, "#563d7c"],
                       "Jupyter Notebook": [2500, "#DA5B0B"], "C++": [1200, "#f34b7d"]},
    }


# ------------------------------------------------------------------ util
@lru_cache(maxsize=None)
def png_b64(nome):
    return "data:image/png;base64," + base64.b64encode((ASSETS / nome).read_bytes()).decode()


@lru_cache(maxsize=None)
def tamanho(nome):
    """Tamanho na tela (ja aplicando ESC)."""
    b = (ASSETS / nome).read_bytes()
    return int.from_bytes(b[16:20], "big") * ESC, int.from_bytes(b[20:24], "big") * ESC


_USADAS = {}  # imagens usadas no SVG atual: cada uma entra uma vez so, em <defs>


def imagem(nome, x, y, extra=""):
    w, h = tamanho(nome)
    ident = "i-" + nome.replace(".png", "")
    _USADAS[ident] = (f'<image id="{ident}" href="{png_b64(nome)}" width="{w:.2f}" height="{h:.2f}" '
                      f'style="image-rendering:pixelated"/>')
    return f'<use href="#{ident}" xlink:href="#{ident}" x="{x:.1f}" y="{y:.1f}" {extra}/>'


def texto(x, y, conteudo, tam=12, cor=TEXTO_FRACO, peso=400, ancora="start", extra=""):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FONTE}" font-size="{tam}" font-weight="{peso}" '
            f'fill="{cor}" text-anchor="{ancora}" {extra}>{conteudo}</text>')


def alternar(nomes, x, y, dur, tempos=None):
    """Mostra varias imagens em sequencia (animacao quadro a quadro)."""
    n = len(nomes)
    tempos = tempos or [i / n for i in range(n)]
    partes = []
    for i, nome in enumerate(nomes):
        vals = ";".join("1" if j == i else "0" for j in range(n))
        partes.append(
            f'<g opacity="{1 if i == 0 else 0}">{imagem(nome, x, y)}'
            f'<animate attributeName="opacity" values="{vals}" keyTimes="{";".join(f"{t:.3f}" for t in tempos)}" '
            f'dur="{dur}s" calcMode="discrete" repeatCount="indefinite"/></g>'
        )
    return "".join(partes)


def curva_monotona(pts):
    """Curva suave que nao passa abaixo de zero (Fritsch-Carlson)."""
    n = len(pts)
    dx = [pts[i + 1][0] - pts[i][0] for i in range(n - 1)]
    m = [(pts[i + 1][1] - pts[i][1]) / dx[i] for i in range(n - 1)]
    t = [m[0]] + [0.0] * (n - 2) + [m[-1]]
    for i in range(1, n - 1):
        t[i] = 0.0 if m[i - 1] * m[i] <= 0 else (m[i - 1] + m[i]) / 2
    for i in range(n - 1):
        if m[i] == 0:
            t[i] = t[i + 1] = 0.0
        else:
            a, b = t[i] / m[i], t[i + 1] / m[i]
            if a * a + b * b > 9:
                k = 3 / math.sqrt(a * a + b * b)
                t[i], t[i + 1] = k * a * m[i], k * b * m[i]
    d = [f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"]
    for i in range(n - 1):
        (x0, y0), (x1, y1), h = pts[i], pts[i + 1], dx[i] / 3
        d.append(f"C{x0 + h:.1f},{y0 + t[i] * h:.1f} {x1 - h:.1f},{y1 - t[i + 1] * h:.1f} {x1:.1f},{y1:.1f}")
    return " ".join(d)


def moldura(largura, altura, conteudo, titulo):
    defs = "".join(_USADAS.values())
    _USADAS.clear()
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{largura}" height="{altura}" viewBox="0 0 {largura} {altura}">
<title>{titulo}</title>
<defs>{defs}</defs>
<rect x="0.5" y="0.5" width="{largura - 1}" height="{altura - 1}" rx="14" fill="{FUNDO}" stroke="{BORDA}"/>
{conteudo}
</svg>
"""


# ------------------------------------------------------------------ gatinhos
def gato_andando(cor, dur, atraso):
    quadros = [f"gato-{cor}-morango-andando-{i}.png" for i in (1, 3, 2, 3)]
    w, h = tamanho(quadros[0])
    x, y = -w / 2, -h + 1

    def lado(espelho):
        flip = ' transform="scale(-1,1)"' if espelho else ""
        return f'<g{flip}>{alternar(quadros, x, y, 0.64)}</g>'

    anim = f'dur="{dur}s" begin="-{atraso}s" calcMode="discrete" repeatCount="indefinite"'
    return (
        f'<g><animateMotion dur="{dur}s" begin="-{atraso}s" repeatCount="indefinite" '
        f'keyPoints="0;1;0" keyTimes="0;0.5;1" calcMode="linear">'
        f'<mpath href="#trilha" xlink:href="#trilha"/></animateMotion>'
        f'<g>{lado(False)}<animate attributeName="opacity" values="1;0" keyTimes="0;0.5" {anim}/></g>'
        f'<g opacity="0">{lado(True)}<animate attributeName="opacity" values="0;1" keyTimes="0;0.5" {anim}/></g>'
        f'</g>'
    )


def gato_sentado(cor, cx, base, espelho=False, pose="sentado"):
    piscar = "piscando" if pose == "sentado" else f"{pose}-piscando"
    a, b = f"gato-{cor}-{pose}.png", f"gato-{cor}-{piscar}.png"
    w, h = tamanho(a)
    corpo = alternar([a, b], -w / 2, -h, 3.2, [0, 0.93])
    flip = " scale(-1,1)" if espelho else ""
    return f'<g transform="translate({cx:.1f} {base:.1f}){flip}">{corpo}</g>'


def gato_dormindo(cor, cx, base):
    nome = f"gato-{cor}-morango-dormindo.png"
    w, h = tamanho(nome)
    zs = []
    for i, (dx, tam) in enumerate([(0, 10), (8, 13), (18, 16)]):
        t = f'begin="{i * 0.6}s" dur="3s" repeatCount="indefinite"'
        zs.append(
            f'<text x="{cx + w / 2 - 6 + dx:.1f}" y="{base - h + 2:.1f}" font-family="{FONTE}" font-size="{tam}" '
            f'font-weight="700" fill="#7aa7e0" opacity="0">z'
            f'<animate attributeName="opacity" values="0;1;0" {t}/>'
            f'<animateTransform attributeName="transform" type="translate" values="0 0;5 -16" {t}/></text>'
        )
    zs = "".join(zs)
    respira = (f'<animateTransform attributeName="transform" type="matrix" '
               f'values="1 0 0 1 0 0;1 0 0 1.05 0 {-0.05 * base:.2f};1 0 0 1 0 0" dur="2.8s" repeatCount="indefinite"/>')
    return f'<g>{respira}{imagem(nome, cx - w / 2, base - h)}</g>{zs}'



# ------------------------------------------------------------------ florestinha (pixel art em <rect>)
ARVORE = """
.....GGGGG.....
...GGhhGGGGG...
..GGhhGGGGgGG..
.GGhGGGGGGGGGG.
.GGGGGGgGGGGgG.
GGhGGGGGGGGGGGG
GGGGGGgGGGGGgGG
GgGGGGGGGGGGGGG
.GGGGGgGGGGgGG.
.GGGgGGGGGGGGG.
..GGGGGGGgGGG..
....GGGTGGG....
......TT.......
......TT.......
......TT.......
.....TTTT......
"""

PINHEIRO = """
......G......
.....GhG.....
....GhGGG....
.....GGG.....
....GhGGG....
...GhGGgGG...
....GGGGG....
...GhGGGgG...
..GhGgGGGGG..
...GGGGGgG...
..GhGGGgGGG..
.GhGgGGGGGgG.
GGGGGGGGgGGGG
......T......
......T......
.....TTT.....
"""

COGUMELO = """
..RRR..
.RWRRR.
RRRRWRR
..WWW..
..WWW..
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

TUFO = """
G...G
.G.G.
GGGGG
"""

NUVEM = """
....WWWW......
..WWWWWWWW.WW.
.WWWWWWWWWWWWW
WWWWWWWWWWWWWW
.WWWWWWWWWWWW.
"""

BORBOLETA_ABERTA = """
PP.PP
PPKPP
.PKP.
"""

BORBOLETA_FECHADA = """
.PKP.
.PKP.
..K..
"""


def pixel_art(arte, cores, x, y, p, contorno=None):
    """Desenha pixel art com <rect>, juntando pixels vizinhos da mesma cor."""
    linhas = arte.strip("\n").split("\n")
    w = max(len(l) for l in linhas)
    g = [list(l.ljust(w, ".")) for l in linhas]
    if contorno:
        g = [["."] + l + ["."] for l in g]
        g = [["."] * (w + 2)] + g + [["."] * (w + 2)]
        h2, w2 = len(g), w + 2
        for yy in range(h2):
            for xx in range(w2):
                if g[yy][xx] == "." and any(
                        0 <= yy + dy < h2 and 0 <= xx + dx < w2 and g[yy + dy][xx + dx] not in ".@"
                        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    g[yy][xx] = "@"
        cores = dict(cores, **{"@": contorno})
        x, y = x - p, y - p
    rects = []
    for r, linha in enumerate(g):
        c = 0
        while c < len(linha):
            ch = linha[c]
            if ch == ".":
                c += 1
                continue
            fim = c
            while fim + 1 < len(linha) and linha[fim + 1] == ch:
                fim += 1
            rects.append(f'<rect x="{x + c * p:.0f}" y="{y + r * p:.0f}" width="{(fim - c + 1) * p}" '
                         f'height="{p}" fill="{cores[ch]}"/>')
            c = fim + 1
    return "".join(rects)


def tamanho_arte(arte, p):
    linhas = arte.strip("\n").split("\n")
    return max(len(l) for l in linhas) * p, len(linhas) * p


VERDES = [
    dict(G="#8fc98a", h="#b4e0a8", g="#78b574", T="#b08a6a"),   # fundo, mais claro
    dict(G="#5fae63", h="#86c97f", g="#4a9450", T="#8a5a3c"),   # frente
]


def ceu_e_arvores(L, A, X0, X1, Y1):
    partes = [
        f'<defs><linearGradient id="ceu" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="#dff1ff"/><stop offset="0.75" stop-color="#fff6ec"/></linearGradient>'
        f'<clipPath id="cartao"><rect x="0.5" y="0.5" width="{L - 1}" height="{A - 1}" rx="14"/></clipPath></defs>',
        f'<g clip-path="url(#cartao)">',
        f'<rect width="{L}" height="{A}" fill="url(#ceu)"/>',
    ]
    # nuvens passando devagar
    for k, (y, dur, atraso, p) in enumerate([(52, 90, 0, 4), (128, 120, 50, 3), (78, 105, 80, 3)]):
        w, _ = tamanho_arte(NUVEM, p)
        partes.append(
            f'<g opacity="0.95"><animateTransform attributeName="transform" type="translate" '
            f'from="{-w - 10} 0" to="{L + 10} 0" dur="{dur}s" begin="-{atraso}s" repeatCount="indefinite"/>'
            + pixel_art(NUVEM, {"W": "#ffffff"}, 0, y, p, contorno="#d6e7f5") + "</g>"
        )
    # colinas ao fundo
    partes.append(f'<path d="M0,{Y1 - 40} C150,{Y1 - 95} 260,{Y1 - 70} 380,{Y1 - 55} S640,{Y1 - 110} 880,{Y1 - 50} '
                  f'L880,{Y1} L0,{Y1} Z" fill="#cfe8c4"/>')
    # duas fileiras de arvores: atras (claras) e na frente
    rnd = random.Random(42)
    for fileira, (qtd, p, base_extra, contorno) in enumerate([(9, 3, -8, None), (7, 4, 0, "#2f4a2a")]):
        cores = VERDES[fileira]
        xs = sorted(rnd.uniform(-10, L - 30) for _ in range(qtd))
        for x in xs:
            arte = rnd.choice([ARVORE, PINHEIRO])
            esc = p + rnd.choice([0, 0, 1]) if fileira else p
            w, h = tamanho_arte(arte, esc)
            partes.append(f'<g opacity="{0.75 if fileira else 0.9}">'
                          + pixel_art(arte, cores, x, Y1 + base_extra - h, esc, contorno) + "</g>")
    partes.append("</g>")
    return "".join(partes)


def chao(L, A, Y1, livres):
    """Gramado. 'livres' sao posicoes x longe das datas, onde cabem flores e cogumelos."""
    partes = [f'<g clip-path="url(#cartao)">',
              f'<rect x="0" y="{Y1 + 1}" width="{L}" height="{A - Y1}" fill="#a9d98f"/>',
              f'<rect x="0" y="{Y1 + 1}" width="{L}" height="4" fill="#8cc777"/>']
    rnd = random.Random(7)
    cores = {"G": "#6fb35e", "R": "#e84a4a", "W": "#fff6ec", "Y": "#ffd75e", "P": "#f6a5a0", "C": "#f28c3c"}
    for x in range(8, L, 26):
        partes.append(pixel_art(TUFO, cores, x + rnd.randint(-6, 6), Y1 + rnd.choice([8, 38]), 2))
    for x in livres:
        arte = rnd.choice([FLOR, FLOR, FLOR_ROSA, COGUMELO])
        w, h = tamanho_arte(arte, 3)
        partes.append(pixel_art(arte, cores, x - w / 2 + rnd.randint(-8, 8), Y1 + rnd.choice([14, 24]), 3,
                                contorno="#2a1d1d" if arte is COGUMELO else None))
    partes.append("</g>")
    return "".join(partes)


def borboletas(L, Y0, Y1):
    partes = []
    cores_b = ["#f6a5a0", "#c77dff", "#ffd75e"]
    for k in range(3):
        cores = {"P": cores_b[k], "K": "#2a1d1d"}
        y = Y0 + 40 + k * 55
        caminho = (f"M-20,{y} C{L * 0.2:.0f},{y - 60} {L * 0.35:.0f},{y + 60} {L * 0.5:.0f},{y} "
                   f"S{L * 0.8:.0f},{y - 50} {L + 20},{y + 10}")
        asas = (f'<g>{pixel_art(BORBOLETA_ABERTA, cores, -7, -5, 3)}'
                f'<animate attributeName="opacity" values="1;0" dur="0.35s" calcMode="discrete" repeatCount="indefinite"/></g>'
                f'<g opacity="0">{pixel_art(BORBOLETA_FECHADA, cores, -7, -5, 3)}'
                f'<animate attributeName="opacity" values="0;1" dur="0.35s" calcMode="discrete" repeatCount="indefinite"/></g>')
        partes.append(f'<g><animateMotion path="{caminho}" dur="{28 + k * 9}s" begin="-{k * 11}s" '
                      f'repeatCount="indefinite"/>{asas}</g>')
    return "".join(partes)


# ------------------------------------------------------------------ grafico de contribuicoes
def svg_grafico(usuario, d):
    L, A = 880, 480
    X0, X1, Y0, Y1 = 70, 850, 205, 428
    dias = d["dias"]
    valores = [v for _, v in dias]
    n = len(valores)
    teto = int(math.ceil(max(max(valores), 4) / 4.0) * 4)

    def px(i):
        return X0 + i * (X1 - X0) / (n - 1)

    def py(v):
        return Y1 - v * (Y1 - Y0) / teto

    pts = [(px(i), py(v)) for i, v in enumerate(valores)]
    trilha = curva_monotona(pts)

    partes = [
        ceu_e_arvores(L, A, X0, X1, Y1),
        texto(24, 34, usuario, 16, TEXTO, 700),
        texto(L - 24, 34, f"últimos {n} dias · atualizado em {dt.date.today():%d/%m/%Y}", 12, ancora="end"),
    ]

    # cabecalho: gatinhos sentados em blocos com o total do ano
    digitos = str(d["total"])
    blocos = [("#e84a4a", "#ffffff"), ("#a9d98f", "#2a3b22"), ("#4f9a5a", "#ffffff")]  # (fundo, numero)
    gatos = ["branco", "laranja", "cinza", "creme", "preto"]
    lado, espaco = 50, 12
    x0 = (L - (len(digitos) * lado + (len(digitos) - 1) * espaco)) / 2
    for i, dig in enumerate(digitos):
        x, y = x0 + i * (lado + espaco), 106
        pulo = (f'<animateTransform attributeName="transform" type="translate" values="0 0;0 -6;0 0;0 0" '
                f'keyTimes="0;0.12;0.25;1" dur="2.6s" begin="{i * 0.3}s" repeatCount="indefinite"/>')
        partes.append(f'<g>{pulo}{gato_sentado(gatos[i % 5], x + lado / 2, y + 3, espelho=i % 2 == 1, pose="morango")}</g>')
        partes.append(f'<rect x="{x}" y="{y}" width="{lado}" height="{lado}" rx="9" fill="{blocos[i % 3][0]}" stroke="#2a1d1d" stroke-width="2"/>')
        partes.append(texto(x + lado / 2, y + 35, dig, 27, blocos[i % 3][1], 700, "middle"))
    partes.append(texto(L / 2, 180, "contribuições no último ano", 13, ancora="middle"))

    # grade e eixos
    for k in range(5):
        v = teto * k / 4
        partes.append(f'<line x1="{X0}" y1="{py(v):.1f}" x2="{X1}" y2="{py(v):.1f}" stroke="{GRADE}"/>')
        partes.append(texto(X0 - 10, py(v) + 4, int(v), 11, ancora="end"))
    for i, (data, _) in enumerate(dias):
        if i % 3 == 0 or i == n - 1:
            dia = dt.date.fromisoformat(data)
    partes.append(texto(0, 0, "contribuições", 11, ancora="middle",
                        extra=f'transform="translate(22 {(Y0 + Y1) / 2}) rotate(-90)"'))

    partes.append(f'<defs><linearGradient id="preench" x1="0" y1="0" x2="0" y2="1">'
                  f'<stop offset="0" stop-color="{DESTAQUE}" stop-opacity="0.35"/>'
                  f'<stop offset="1" stop-color="{DESTAQUE}" stop-opacity="0"/></linearGradient></defs>')
    partes.append(f'<path d="{trilha} L{X1},{Y1} L{X0},{Y1} Z" fill="url(#preench)"/>')
    partes.append(f'<path id="trilha" d="{trilha}" fill="none" stroke="{DESTAQUE}" stroke-width="2.5" stroke-linecap="round"/>')
    partes.append("".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="{FUNDO}" stroke="{DESTAQUE}" stroke-width="2"/>'
                          for x, y in pts))

    # gramado com flores e cogumelos, e as datas por cima
    marcas = [i for i in range(n) if i % 3 == 0 or i == n - 1]
    livres = [(px(a) + px(b)) / 2 for a, b in zip(marcas, marcas[1:]) if b - a >= 2]
    partes.append(chao(L, A, Y1, livres))
    for i in marcas:
        dia = dt.date.fromisoformat(dias[i][0])
        partes.append(texto(px(i), Y1 + 30, f"{dia.day:02d}/{dia.month:02d}", 11, "#2f5a2a", 600, "middle"))

    # gatinhos parados: um dormindo no dia mais calmo e um sentado no recorde
    i_pico = max(range(n), key=lambda i: (valores[i], i))
    longe = [i for i in range(2, n - 2) if abs(i - i_pico) > 6] or [2]
    i_sono = min(longe, key=lambda i: (valores[i], -abs(i - i_pico)))
    partes.append(gato_dormindo("creme", pts[i_sono][0], pts[i_sono][1] + 2))
    if valores[i_pico] > 0:
        x, y = pts[i_pico]
        partes.append(gato_sentado("branco", x, y + 1, pose="morango"))
        partes.append(texto(x, y - 60, f"recorde: {valores[i_pico]}", 12, "#e84a4a", 600, "middle"))

    partes.append(gato_andando("branco", 30, 0))
    partes.append(gato_andando("laranja", 38, 12))
    partes.append(gato_andando("cinza", 34, 23))
    partes.append(borboletas(L, Y0, Y1))

    return moldura(L, A, "\n".join(partes), f"Gráfico de contribuições de {usuario} com gatinhos")


# ------------------------------------------------------------------ cartao de estatisticas
def svg_estatisticas(usuario, d):
    L, A = 880, 272
    partes = [texto(28, 40, f"Estatísticas de {usuario}", 17, DESTAQUE, 700)]

    itens = [
        ("Contribuições no último ano", d["total"], "#c77dff"),
        ("Commits no último ano", d["commits"], "#7aa7e0"),
        ("Pull requests", d["prs"], "#7cc68a"),
        ("Issues", d["issues"], "#f4a259"),
        ("Repositórios públicos", d["repos"], "#f28cb1"),
        ("Estrelas recebidas", d["estrelas"], "#f2c94c"),
    ]
    for k, (rotulo, valor, cor) in enumerate(itens):
        y = 74 + k * 27
        atraso = 0.15 * k
        partes.append(
            f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{atraso}s" dur="0.5s" fill="freeze"/>'
            f'<rect x="28" y="{y - 10}" width="10" height="10" rx="2" fill="{cor}"/>'
            + texto(48, y, rotulo, 13, TEXTO)
            + texto(330, y, valor, 13, TEXTO, 700, "end") + "</g>"
        )

    # linguagens
    lx, lw = 380, 340
    partes.append(texto(lx, 40, "Linguagens mais usadas", 14, TEXTO, 600))
    langs = sorted(d["linguagens"].items(), key=lambda t: -t[1][0])[:6]
    soma = sum(v[0] for _, v in langs)
    if soma:
        partes.append(f'<clipPath id="barra"><rect x="{lx}" y="58" width="{lw}" height="10" rx="5"/></clipPath>')
        x = lx
        barras = []
        for nome, (tam, cor) in langs:
            w = lw * tam / soma
            barras.append(f'<rect x="{x:.1f}" y="58" width="{w:.1f}" height="10" fill="{cor}"/>')
            x += w
        partes.append(f'<g clip-path="url(#barra)">{"".join(barras)}'
                      f'<animate attributeName="opacity" from="0" to="1" dur="0.8s"/></g>')
        for k, (nome, (tam, cor)) in enumerate(langs):
            cx = lx + (k % 2) * 175
            cy = 96 + (k // 2) * 28
            partes.append(f'<circle cx="{cx + 5}" cy="{cy - 4}" r="5" fill="{cor}"/>')
            partes.append(texto(cx + 16, cy, nome, 12, TEXTO))
            partes.append(texto(cx + 160, cy, f"{100 * tam / soma:.1f}%", 12, ancora="end"))
    else:
        partes.append(texto(lx, 80, "Ainda sem código público por aqui. Os gatinhos estão esperando!", 12))

    # gatinhos decorando o cartao
    # cantinho de floresta no rodape
    cena = [f'<defs><clipPath id="cartao"><rect x="0.5" y="0.5" width="{L - 1}" height="{A - 1}" rx="14"/></clipPath></defs>',
            '<g clip-path="url(#cartao)">']
    for x, arte, esc, cores in [(560, PINHEIRO, 3, VERDES[0]), (640, ARVORE, 3, VERDES[0]), (700, PINHEIRO, 4, VERDES[1]),
                                (835, ARVORE, 4, VERDES[1]), (470, ARVORE, 3, VERDES[0])]:
        w, h = tamanho_arte(arte, esc)
        cena.append(f'<g opacity="0.85">{pixel_art(arte, cores, x, 244 - h, esc, "#2f4a2a" if esc == 4 else None)}</g>')
    cena.append(f'<rect x="0" y="244" width="{L}" height="30" fill="#a9d98f"/>')
    cena.append(f'<rect x="0" y="244" width="{L}" height="3" fill="#8cc777"/>')
    flores = {"G": "#6fb35e", "Y": "#ffd75e", "P": "#f6a5a0", "C": "#f28c3c", "R": "#e84a4a", "W": "#fff6ec"}
    for x, arte in [(40, FLOR), (130, FLOR_ROSA), (250, FLOR), (540, COGUMELO), (620, FLOR_ROSA), (760, FLOR)]:
        cena.append(pixel_art(arte, flores, x, 251, 3, "#2a1d1d" if arte is COGUMELO else None))
    cena.append("</g>")
    partes.insert(0, "".join(cena))
    partes.append(gato_sentado("branco", 790, 245, espelho=True, pose="morango"))
    partes.append(gato_dormindo("creme", 420, 246))
    return moldura(L, A, "\n".join(partes), f"Estatísticas de {usuario} no GitHub")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    usuario = args[0] if args else os.environ.get("GITHUB_USER", "RenataMachado")
    if "--demo" in sys.argv:
        dados = dados_demo()
    else:
        token = os.environ.get("GITHUB_TOKEN")
        if not token:
            raise SystemExit("Defina GITHUB_TOKEN ou use --demo")
        dados = buscar_dados(usuario, token)
    (ASSETS / "grafico-gatinhos.svg").write_text(svg_grafico(usuario, dados), encoding="utf-8")
    (ASSETS / "estatisticas.svg").write_text(svg_estatisticas(usuario, dados), encoding="utf-8")
    print(f"SVGs gerados ({len(dados['dias'])} dias, total no ano: {dados['total']})")


if __name__ == "__main__":
    main()
