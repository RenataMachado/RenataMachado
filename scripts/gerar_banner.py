"""
Gera assets/banner.png: uma cena em pixel art com gatinhos programando.

    python scripts/gerar_banner.py      (precisa do Pillow)
"""
import random
from PIL import Image, ImageDraw

import gerar_gatinhos as gg

gg.ESCALA = 1  # desenha na resolucao original e amplia so no final
W, H, ESCALA_FINAL = 200, 64, 6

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


def colar(base, spr, x_centro, y_base):
    base.alpha_composite(spr, (int(x_centro - spr.width / 2), int(y_base - spr.height)))


def main():
    random.seed(3)
    img = Image.new("RGBA", (W, H), "#fbe3c9")
    d = ImageDraw.Draw(img)

    # parede listrada e chao de madeira
    for x in range(0, W, 8):
        d.rectangle([x, 0, x + 3, 50], fill="#f6d3b0")
    d.rectangle([0, 50, W, H], fill="#e3b081")
    for y in (54, 59):
        d.line([0, y, W, y], fill="#d39d6c")
    for x in range(10, W, 23):
        d.line([x, 50, x, 54], fill="#d39d6c")
        d.line([x + 11, 54, x + 11, 59], fill="#d39d6c")
    d.line([0, 50, W, 50], fill="#b98258")

    # estante com livros
    d.rectangle([5, 7, 39, 50], fill="#8a5a3c")
    d.rectangle([7, 9, 37, 49], fill="#6b4329")
    cores_livro = ["#cdb4db", "#a0c4ff", "#ffc8dd", "#caffbf", "#ffd6a5", "#9d4edd", "#4a7ab8", "#e07a5f"]
    for topo in (9, 23, 37):
        x = 8
        while x < 36:
            larg = random.choice([2, 3, 3, 4])
            alt = random.randint(8, 11)
            if x + larg > 36:
                break
            d.rectangle([x, topo + 12 - alt, x + larg - 1, topo + 11], fill=random.choice(cores_livro))
            x += larg + random.choice([0, 0, 1])
        d.rectangle([7, topo + 12, 37, topo + 13], fill="#8a5a3c")

    # janela com ceu noturno
    d.rectangle([148, 5, 188, 32], fill="#fffaf0")
    d.rectangle([150, 7, 186, 30], fill="#2b2d5c")
    for _ in range(14):
        d.point((random.randint(151, 185), random.randint(8, 29)), fill="#fff4b8")
    d.ellipse([174, 10, 181, 17], fill="#fff4b8")
    d.ellipse([176, 9, 183, 16], fill="#2b2d5c")
    d.line([168, 7, 168, 30], fill="#fffaf0")
    d.line([150, 18, 186, 18], fill="#fffaf0")
    d.rectangle([146, 32, 190, 33], fill="#e9d5bd")

    # tapete
    d.ellipse([52, 52, 132, 62], fill="#cdb4db")
    d.ellipse([58, 54, 126, 60], fill="#bfa0d1")

    # almofada
    d.rounded_rectangle([140, 47, 180, 57], radius=4, fill="#ffc8dd", outline="#d48aa7")

    # pilha de livros com novelo
    for i, cor in enumerate(["#4a7ab8", "#e07a5f", "#caffbf"]):
        d.rectangle([42 + i % 2, 51 - i * 4, 56 + i % 2, 54 - i * 4], fill=cor, outline="#5a3a28")

    novelo = gg.desenhar(gg.NOVELO, gg.EXTRAS, contorno=True, cor_contorno="#3c1a5b")
    colar(img, novelo, 49, 44)
    rosa = gg.desenhar(gg.NOVELO, {"Y": "#ff8fab", "y": "#e05780"}, contorno=True, cor_contorno="#6b2238")
    azul = gg.desenhar(gg.NOVELO, {"Y": "#7ec4ff", "y": "#3d8bd9"}, contorno=True, cor_contorno="#1d3d63")
    colar(img, rosa, 135, 62)
    colar(img, azul, 194, 62)
    d.line([135, 59, 128, 61, 118, 60], fill="#e05780")

    # gatinhos programando
    laptop = gg.desenhar(LAPTOP_COSTAS, {"L": "#c9ccd6", "P": "#f7a8b8", "D": "#8b8fa0"}, contorno=True, cor_contorno="#2a1d1d")
    p = gg.PALETAS
    poses = gg.POSES
    colar(img, gg.desenhar(poses["morango"], p["branco"]), 77, 58)
    colar(img, laptop, 74, 61)
    colar(img, gg.desenhar(poses["sentado"], p["laranja"]), 107, 57)
    colar(img, laptop, 104, 61)
    colar(img, gg.desenhar(poses["dormindo"], p["cinza"]), 160, 51)

    final = img.resize((W * ESCALA_FINAL, H * ESCALA_FINAL), Image.NEAREST)
    final.save(gg.ASSETS / "banner.png")
    print("banner.png gerado")


if __name__ == "__main__":
    main()
