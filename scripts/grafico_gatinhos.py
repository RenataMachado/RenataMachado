"""
Gera assets/grafico-gatinhos.svg: um grafico animado das suas contribuicoes
no GitHub, com gatinhos em pixel art andando pela linha.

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
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ASSETS = RAIZ / "assets"
SAIDA = ASSETS / "grafico-gatinhos.svg"
DIAS = 31

LARGURA, ALTURA = 880, 470
GRAF_X0, GRAF_X1 = 70, 850       # area do grafico
GRAF_Y0, GRAF_Y1 = 190, 420

FUNDO = "#0d1117"
GRADE = "#21262d"
TEXTO = "#c9d1d9"
TEXTO_FRACO = "#8b949e"
LINHA = "#c77dff"
FONTE = "Segoe UI, Ubuntu, Helvetica, Arial, sans-serif"

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""


# ------------------------------------------------------------------ dados
def buscar_contribuicoes(usuario, token):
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
    cal = dados["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    hoje = dt.date.today().isoformat()
    dias = [d for w in cal["weeks"] for d in w["contributionDays"] if d["date"] <= hoje]
    dias = dias[-DIAS:]
    return cal["totalContributions"], [(d["date"], d["contributionCount"]) for d in dias]


def dados_demo():
    random.seed(7)
    hoje = dt.date.today()
    dias = []
    for i in range(DIAS):
        data = hoje - dt.timedelta(days=DIAS - 1 - i)
        base = random.choice([0, 0, 1, 2, 3, 5, 8])
        if i in (17, 18):
            base += 9
        if i == 26:
            base = 22
        dias.append((data.isoformat(), base))
    return 168, dias


# ------------------------------------------------------------------ util
def png_b64(nome):
    return "data:image/png;base64," + base64.b64encode((ASSETS / nome).read_bytes()).decode()


def tamanho_png(nome):
    b = (ASSETS / nome).read_bytes()
    return int.from_bytes(b[16:20], "big"), int.from_bytes(b[20:24], "big")


def curva_monotona(pts):
    """Curva suave que nao passa abaixo de zero (Fritsch-Carlson)."""
    n = len(pts)
    if n < 2:
        return f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    dx = [pts[i + 1][0] - pts[i][0] for i in range(n - 1)]
    dy = [pts[i + 1][1] - pts[i][1] for i in range(n - 1)]
    m = [dy[i] / dx[i] for i in range(n - 1)]
    t = [m[0]] + [0.0] * (n - 2) + [m[-1]]
    for i in range(1, n - 1):
        t[i] = 0.0 if m[i - 1] * m[i] <= 0 else (m[i - 1] + m[i]) / 2
    for i in range(n - 1):
        if m[i] == 0:
            t[i] = t[i + 1] = 0.0
        else:
            a, b = t[i] / m[i], t[i + 1] / m[i]
            s = a * a + b * b
            if s > 9:
                k = 3 / math.sqrt(s)
                t[i], t[i + 1] = k * a * m[i], k * b * m[i]
    d = [f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"]
    for i in range(n - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        h = dx[i] / 3
        d.append(f"C{x0 + h:.1f},{y0 + t[i] * h:.1f} {x1 - h:.1f},{y1 - t[i + 1] * h:.1f} {x1:.1f},{y1:.1f}")
    return " ".join(d)


def imagem(nome, x, y, escala, extra=""):
    w, h = tamanho_png(nome)
    return (f'<image href="{png_b64(nome)}" x="{x:.1f}" y="{y:.1f}" width="{w * escala:.1f}" '
            f'height="{h * escala:.1f}" style="image-rendering:pixelated" {extra}/>')


# ------------------------------------------------------------------ partes do svg
def cabecalho(total):
    """Gatinhos sentados em blocos, segurando o total de contribuicoes do ano."""
    digitos = str(total)
    cores_bloco = ["#bde0fe", "#cdb4db", "#ffd6a5", "#caffbf", "#ffc8dd", "#a0c4ff"]
    gatos = ["cinza", "laranja", "branco", "creme", "preto"]
    bloco, espaco = 46, 14
    largura = len(digitos) * bloco + (len(digitos) - 1) * espaco
    x0 = (LARGURA - largura) / 2
    partes = []
    for i, d in enumerate(digitos):
        x = x0 + i * (bloco + espaco)
        y = 92
        gato = f"gato-{gatos[i % len(gatos)]}-sentado.png"
        w, h = tamanho_png(gato)
        esc = 0.9
        gx = x + bloco / 2 - w * esc / 2
        gy = y - h * esc + 6
        atraso = i * 0.25
        partes.append(
            f'<g><animateTransform attributeName="transform" type="translate" '
            f'values="0 0;0 -5;0 0;0 0" keyTimes="0;0.15;0.3;1" dur="2.4s" begin="{atraso}s" '
            f'repeatCount="indefinite"/>{imagem(gato, gx, gy, esc)}</g>'
            f'<rect x="{x}" y="{y}" width="{bloco}" height="{bloco}" rx="8" fill="{cores_bloco[i % 6]}"/>'
            f'<text x="{x + bloco / 2}" y="{y + 33}" text-anchor="middle" font-family="{FONTE}" '
            f'font-size="26" font-weight="700" fill="#1f2328">{d}</text>'
        )
    partes.append(
        f'<text x="{LARGURA / 2}" y="165" text-anchor="middle" font-family="{FONTE}" font-size="14" '
        f'fill="{TEXTO_FRACO}">contribuições no último ano</text>'
    )
    return "".join(partes)


def gato_andando(cor, dur, atraso, escala):
    a, b = f"gato-{cor}-andando-1.png", f"gato-{cor}-andando-2.png"
    w, h = tamanho_png(a)
    x, y = -w * escala / 2, -h * escala + 3 * escala

    def quadros(espelho):
        flip = ' transform="scale(-1,1)"' if espelho else ""
        return (f'<g{flip}>'
                f'<g>{imagem(a, x, y, escala)}<animate attributeName="opacity" values="1;0" '
                f'dur="0.5s" calcMode="discrete" repeatCount="indefinite"/></g>'
                f'<g opacity="0">{imagem(b, x, y, escala)}<animate attributeName="opacity" values="0;1" '
                f'dur="0.5s" calcMode="discrete" repeatCount="indefinite"/></g></g>')

    return (
        f'<g><animateMotion dur="{dur}s" begin="-{atraso}s" repeatCount="indefinite" '
        f'keyPoints="0;1;0" keyTimes="0;0.5;1" calcMode="linear">'
        f'<mpath href="#trilha" xlink:href="#trilha"/></animateMotion>'
        f'<g>{quadros(False)}<animate attributeName="opacity" values="1;0" keyTimes="0;0.5" '
        f'dur="{dur}s" begin="-{atraso}s" calcMode="discrete" repeatCount="indefinite"/></g>'
        f'<g opacity="0">{quadros(True)}<animate attributeName="opacity" values="0;1" keyTimes="0;0.5" '
        f'dur="{dur}s" begin="-{atraso}s" calcMode="discrete" repeatCount="indefinite"/></g>'
        f'</g>'
    )


def gato_sentado_piscando(cor, px, py, escala):
    a, b = f"gato-{cor}-sentado.png", f"gato-{cor}-piscando.png"
    w, h = tamanho_png(a)
    x, y = px - w * escala / 2, py - h * escala + 3 * escala
    return (
        f'<g>{imagem(a, x, y, escala)}<animate attributeName="opacity" values="1;0;1" '
        f'keyTimes="0;0.9;0.95" dur="3s" calcMode="discrete" repeatCount="indefinite"/></g>'
        f'<g opacity="0">{imagem(b, x, y, escala)}<animate attributeName="opacity" values="0;1;0" '
        f'keyTimes="0;0.9;0.95" dur="3s" calcMode="discrete" repeatCount="indefinite"/></g>'
    )


def gato_dormindo(cor, px, py, escala):
    nome = f"gato-{cor}-dormindo.png"
    w, h = tamanho_png(nome)
    x, y = px - w * escala / 2, py - h * escala + 3 * escala
    zs = []
    for i, (dx, tam) in enumerate([(0, 11), (10, 14), (22, 17)]):
        zs.append(
            f'<text x="{px + w * escala / 2 - 10 + dx}" y="{y + 4}" font-family="{FONTE}" font-size="{tam}" '
            f'font-weight="700" fill="#a0c4ff" opacity="0">z'
            f'<animate attributeName="opacity" values="0;1;0" dur="3s" begin="{i * 0.6}s" repeatCount="indefinite"/>'
            f'<animateTransform attributeName="transform" type="translate" values="0 0;4 -18" dur="3s" '
            f'begin="{i * 0.6}s" repeatCount="indefinite"/></text>'
        )
    # respiracao: o gato "infla" de leve
    cx, base = px, py + 3 * escala
    return (
        f'<g><animateTransform attributeName="transform" type="matrix" '
        f'values="1 0 0 1 0 0;1 0 0 1.06 0 {-0.06 * base:.2f};1 0 0 1 0 0" dur="2.6s" repeatCount="indefinite"/>'
        f'{imagem(nome, x, y, escala)}</g>' + "".join(zs)
    )


# ------------------------------------------------------------------ montagem
def montar_svg(usuario, total, dias):
    valores = [v for _, v in dias]
    maximo = max(max(valores), 4)
    teto = int(math.ceil(maximo / 4.0) * 4)
    n = len(dias)

    def px(i):
        return GRAF_X0 + i * (GRAF_X1 - GRAF_X0) / (n - 1)

    def py(v):
        return GRAF_Y1 - v * (GRAF_Y1 - GRAF_Y0) / teto

    pts = [(px(i), py(v)) for i, v in enumerate(valores)]
    trilha = curva_monotona(pts)
    area = f"{trilha} L{GRAF_X1},{GRAF_Y1} L{GRAF_X0},{GRAF_Y1} Z"

    grade = []
    for k in range(5):
        v = teto * k / 4
        y = py(v)
        grade.append(f'<line x1="{GRAF_X0}" y1="{y:.1f}" x2="{GRAF_X1}" y2="{y:.1f}" stroke="{GRADE}" stroke-width="1"/>')
        grade.append(f'<text x="{GRAF_X0 - 10}" y="{y + 4:.1f}" text-anchor="end" font-family="{FONTE}" '
                     f'font-size="11" fill="{TEXTO_FRACO}">{int(v)}</text>')
    for i, (data, _) in enumerate(dias):
        if i % 3 == 0 or i == n - 1:
            d = dt.date.fromisoformat(data)
            grade.append(f'<text x="{px(i):.1f}" y="{GRAF_Y1 + 20}" text-anchor="middle" font-family="{FONTE}" '
                         f'font-size="11" fill="{TEXTO_FRACO}">{d.day:02d}/{d.month:02d}</text>')

    # onde ficam os gatos parados
    i_pico = max(range(n), key=lambda i: (valores[i], i))
    candidatos = [i for i in range(n) if abs(i - i_pico) > 5] or [0]
    i_sono = min(candidatos, key=lambda i: (valores[i], -abs(i - i_pico)))

    pontos = "".join(
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="{FUNDO}" stroke="{LINHA}" stroke-width="2"/>'
        for x, y in pts
    )

    destaque_pico = ""
    if valores[i_pico] > 0:
        x, y = pts[i_pico]
        destaque_pico = (
            gato_sentado_piscando("laranja", x, y - 4, 0.7)
            + f'<text x="{x}" y="{y - 58}" text-anchor="middle" font-family="{FONTE}" font-size="12" '
              f'font-weight="600" fill="#ffd6a5">recorde: {valores[i_pico]}</text>'
        )

    sx, sy = pts[i_sono]
    gatos = (
        gato_andando("cinza", 26, 0, 0.75)
        + gato_andando("branco", 34, 11, 0.75)
        + gato_andando("preto", 30, 21, 0.75)
    )

    titulo = (
        f'<text x="24" y="34" font-family="{FONTE}" font-size="16" font-weight="700" fill="{TEXTO}">'
        f'{usuario}</text>'
        f'<text x="{LARGURA - 24}" y="34" text-anchor="end" font-family="{FONTE}" font-size="12" '
        f'fill="{TEXTO_FRACO}">últimos {n} dias · atualizado em {dt.date.today():%d/%m/%Y}</text>'
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{LARGURA}" height="{ALTURA}" viewBox="0 0 {LARGURA} {ALTURA}">
<title>Gráfico de contribuições de {usuario} com gatinhos</title>
<defs>
<linearGradient id="preench" x1="0" y1="0" x2="0" y2="1">
<stop offset="0" stop-color="{LINHA}" stop-opacity="0.35"/><stop offset="1" stop-color="{LINHA}" stop-opacity="0"/>
</linearGradient>
</defs>
<rect width="{LARGURA}" height="{ALTURA}" rx="14" fill="{FUNDO}" stroke="#30363d"/>
{titulo}
{cabecalho(total)}
{''.join(grade)}
<path d="{area}" fill="url(#preench)"/>
<path id="trilha" d="{trilha}" fill="none" stroke="{LINHA}" stroke-width="2.5" stroke-linecap="round"/>
{pontos}
{gato_dormindo("creme", sx, sy - 2, 0.7)}
{destaque_pico}
{gatos}
<text x="{(GRAF_X0 + GRAF_X1) / 2}" y="{ALTURA - 12}" text-anchor="middle" font-family="{FONTE}" font-size="11" fill="{TEXTO_FRACO}">dias</text>
<text transform="translate(22 {(GRAF_Y0 + GRAF_Y1) / 2}) rotate(-90)" text-anchor="middle" font-family="{FONTE}" font-size="11" fill="{TEXTO_FRACO}">contribuições</text>
</svg>
"""


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    usuario = args[0] if args else os.environ.get("GITHUB_USER", "RenataMachado")
    if "--demo" in sys.argv:
        total, dias = dados_demo()
    else:
        token = os.environ.get("GITHUB_TOKEN")
        if not token:
            raise SystemExit("Defina GITHUB_TOKEN ou use --demo")
        total, dias = buscar_contribuicoes(usuario, token)
    SAIDA.write_text(montar_svg(usuario, total, dias), encoding="utf-8")
    print(f"{SAIDA} gerado ({len(dias)} dias, total no ano: {total})")


if __name__ == "__main__":
    main()
