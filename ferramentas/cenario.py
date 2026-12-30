"""Desenha img/cenario.png, o fundo em pixel art da abertura. Uso: python ferramentas/cenario.py"""
from math import pi, sin
from pathlib import Path
from random import Random

from PIL import Image

LARGURA, ALTURA, CHAO = 960, 290, 34
sorteio = Random(7)
imagem = Image.new("RGBA", (LARGURA, ALTURA))
pixel = imagem.load()


def cor(codigo):
    return tuple(int(codigo[i:i + 2], 16) for i in (1, 3, 5)) + (255,)


def ponto(x, y, c):
    if 0 <= y < ALTURA:
        pixel[x % LARGURA, y] = c


def relevo(base, ondas):
    """Altura de cada coluna. Ondas inteiras, para o fundo repetir sem emenda."""
    return [round(base - sum(a * sin(2 * pi * n * x / LARGURA + f) for n, a, f in ondas)) for x in range(LARGURA)]


def morro(alturas, luz, meio, sombra):
    for x, topo in enumerate(alturas):
        # Quanto mais íngreme, mais longe a luz (na subida) ou a sombra (na descida) alcança.
        inclinacao = (alturas[x - 9] - alturas[(x + 9) % LARGURA]) / 18
        alcance = round(abs(inclinacao) * 46)
        lado = luz if inclinacao > 0 else sombra
        for y in range(topo, ALTURA):
            fundo = y - topo
            xadrez = (x + y) % 2 == 0
            c = lado if fundo < alcance or (fundo < alcance * 1.6 and xadrez) else meio
            ponto(x, y, luz if fundo < 2 else c)


def bola(cx, cy, r, tons):
    luz, meio, sombra = tons
    for y in range(-r, r + 1):
        for x in range(-r, r + 1):
            if x * x + y * y > r * r + sorteio.randint(-r, r // 2):
                continue
            lado = x + y * 1.4
            c = luz if lado < -r * .55 else sombra if lado > r * .6 else meio
            ponto(cx + x, cy + y, c)


def arvore(x, chao, tamanho, tons):
    tronco, escuro = cor("#6b4630"), cor("#4a2f25")
    for y in range(tamanho * 2):
        for i in range(max(2, tamanho // 4)):
            ponto(x + i + (y // 7) % 2, chao - y, tronco if i == 0 else escuro)
    alto = chao - tamanho * 2
    for dx, dy, r in ((.7, .2, .7), (-.75, .1, .7), (0, -.55, .85), (.15, .1, .7)):
        bola(x + round(dx * tamanho), alto + round(dy * tamanho), round(r * tamanho), tons)
    for _ in range(tamanho):
        ponto(x + sorteio.randint(-tamanho, tamanho), chao + sorteio.randint(0, 2), tons[1])


def nuvem(x, y, l):
    """Nuvem de base reta, com a luz vindo de cima à esquerda."""
    luz, meio = cor("#ffffff"), cor("#d9f0f4")
    for fracao, r in ((.18, .13), (.38, .22), (.62, .18), (.82, .11)):
        raio = round(r * l)
        for i in range(-raio, raio + 1):
            topo = round((raio * raio - i * i) ** .5)
            for j in range(topo + 1):
                claro = j > topo * .35 - i * .25
                ponto(x + round(fracao * l) + i, y - j, luz if claro else meio)


def casa(x, chao, l, a):
    parede, sombra, telha, porta = map(cor, ("#fff6e0", "#e2d3b4", "#c65a34", "#2c5f8a"))
    for i in range(l):
        for j in range(a):
            ponto(x + i, chao - j, sombra if i > l * .7 else parede)
    for j in range(5):
        for i in range(-2 + j, l + 2 - j):
            ponto(x + i, chao - a - j, telha)
    for j in range(a // 2 + 1):
        for i in range(3):
            ponto(x + l // 3 + i, chao - j, porta)


IPE = tuple(map(cor, ("#ffe66b", "#f9c51f", "#d98f12")))
MATA = tuple(map(cor, ("#5fae63", "#3b8a55", "#24654a")))

for x, y, l in ((70, 74, 46), (330, 40, 80), (545, 84, 40), (690, 58, 96), (880, 34, 56)):
    nuvem(x, y, l)
morro(relevo(138, ((2, 20, .4), (5, 11, 1.9), (11, 4, .3))), *map(cor, ("#a9d9dd", "#8ac6d2", "#79b7c8")))
morro(relevo(172, ((3, 15, 2.2), (7, 8, .5), (13, 3, 1))), *map(cor, ("#6db5b5", "#4f9ea6", "#418c98")))
perto = relevo(210, ((2, 10, 3.4), (5, 6, .9), (9, 3, 2)))
morro(perto, *map(cor, ("#57a876", "#3c8f69", "#2f7b60")))
for x, l, a in ((300, 15, 10), (322, 11, 8), (346, 18, 11), (770, 14, 9), (792, 17, 11)):
    casa(x, perto[x] + 9, l, a)
for x, t, tons in ((60, 8, MATA), (84, 9, IPE), (180, 9, MATA), (282, 7, MATA), (372, 9, IPE), (470, 8, MATA),
                   (490, 9, MATA), (610, 9, IPE), (640, 7, MATA), (752, 7, IPE), (822, 8, MATA), (910, 9, MATA)):
    arvore(x, perto[x] + 7, t, tons)
campo = relevo(ALTURA - CHAO - 8, ((3, 4, 0), (8, 2, 1)))
morro(campo, *map(cor, ("#8ccc5e", "#69b04f", "#549b4b")))
for x, t, tons in ((30, 19, IPE), (235, 14, MATA), (430, 21, IPE), (560, 14, MATA), (705, 20, IPE), (875, 15, MATA)):
    arvore(x, campo[x] + 6, t, tons)

topo = ALTURA - CHAO
for x in range(LARGURA):
    franja = sorteio.randint(0, 3)
    for y in range(topo, ALTURA):
        c = "#9bd766" if y < topo + 2 else "#5d9f45" if y < topo + 5 + franja else "#e3b36c"
        if y >= ALTURA - 9:
            c = "#c98f4f"
        ponto(x, y, cor(c))
for _ in range(330):
    x, y = sorteio.randrange(LARGURA), sorteio.randint(topo + 10, ALTURA - 2)
    for i in range(sorteio.randint(1, 4)):
        ponto(x + i, y, cor("#f3cd8b" if y < ALTURA - 9 else "#a87240"))

imagem.quantize(64, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(
    Path(__file__).parent.parent / "img" / "cenario.png", optimize=True)
