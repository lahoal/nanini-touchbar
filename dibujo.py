"""Genera los sprites de Nanini (pixel art propio) y arma Nanini.swift con ellos embebidos.

Gato: grilla de 52x30 px a escala 2 (52x30 pt en la Touch Bar), tiras de 96 cuadros (idle de 12 s a 125 ms).
Panel de media: grilla de 36x20 px a escala 3 (54x30 pt), tiras de 12 cuadros a 90 ms, igual que en nyan-touchbar.
Uso: python3 generar.py   (escribe Nanini.swift y previews/; necesita Pillow)
"""
import base64, io, json, math, os, re
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
GW, GH, S, N = 52, 30, 2, 96        # gato (primer plano: 52x30 desde v1.1)
CX = 20                             # centro del gato en la grilla
W, H, PS, PN = 36, 20, 3, 12        # panel (W es el ancho del panel en su grilla)
PW = W
NAVY, BLK, WHT, YEL = (0, 51, 102), (0, 0, 0), (255, 255, 255), (255, 230, 0)
RAIN = [(255, 0, 0), (255, 153, 0), (255, 255, 0), (51, 255, 0), (0, 153, 255), (102, 51, 255)]
MATRIX = [(0, 255, 65), (0, 170, 45), (0, 255, 65), (0, 170, 45), (0, 255, 65), (0, 170, 45)]
FADED = [tuple((c + 140) // 2 for c in col) for col in RAIN]
BLANCO, AMAR, ROJO = (255, 255, 255), (255, 230, 0), (220, 30, 40)
C = {'o': (38, 40, 66),
     'w': (252, 252, 252),
     'c': (236, 231, 224),
     's': (206, 209, 222),
     'd': (164, 168, 190),
     'p': (246, 192, 182),
     'P': (240, 168, 172),
     'n': (196, 116, 128),
     'L': (222, 187, 89),
     'R': (222, 187, 89),
     'k': (24, 20, 26),
     'h': (255, 255, 255)}
ANIME = {'o': (72, 62, 112), 'r': (250, 182, 196), 'l': (176, 160, 196)}
FONDOS = {'cielo': ((0, 51, 102), (255, 255, 255)), 'negro': ((0, 0, 0), (90, 90, 110)), 'matrix': ((0, 12, 0), (0, 200, 50)), 'destenida': ((20, 35, 60), (150, 150, 150))}
ESTRELLAS = [(2, 3), (46, 2), (50, 15), (3, 25), (35, 10), (50, 26), (14, 1), (45, 21)]
CONFETI = [(255, 60, 60), (255, 230, 0), (0, 200, 255), (120, 255, 80), (255, 120, 255)]


# ------------------------------------------------------------------ el gato
def linea_idle():
    """96 cuadros (12 s): mira, parpadea, mira a la izquierda, a la derecha, mueve una oreja y te hace un parpadeo lento."""
    poses = []
    for t in range(96):
        p = dict(bob=1 if t % 8 >= 4 else 0, mira=0, giro=0, parpado=0, oreja_i=0, oreja_d=0, cola=t)
        if t in (10, 34, 92):
            p["parpado"] = 2
        if t in (9, 11, 33, 35, 91, 93):
            p["parpado"] = 1
        if 16 <= t < 32:  # izquierda (la suya): primero los ojos, luego la cabeza
            p["mira"] = -1
            p["giro"] = -1 if 17 <= t < 31 else 0
        if 40 <= t < 56:
            p["mira"] = 1
            p["giro"] = 1 if 41 <= t < 55 else 0
        if t in (58, 59, 61):
            p["oreja_i"] = 1
        if t in (86, 87):
            p["oreja_d"] = 1
        if 66 <= t < 76:  # parpadeo lento: «te quiero» en idioma gato
            p["parpado"] = 1 if t in (66, 67, 74, 75) else 2
        poses.append(p)
    return poses

def capa():
    return Image.new("RGBA", (GW, GH), (0, 0, 0, 0))

def mascara(im):
    return im.split()[3].point(lambda a: 255 if a else 0)

def contorno(fig, color=C["o"]):
    """Contorno exterior de 1 px alrededor de todo lo opaco (estilo sprite)."""
    m = mascara(fig)
    borde = ImageChops.subtract(m.filter(ImageFilter.MaxFilter(3)), m)
    out = Image.new("RGBA", fig.size, (0, 0, 0, 0))
    out.paste(Image.new("RGBA", fig.size, color + (255,)), mask=borde)
    out.alpha_composite(fig)
    return out

def unir(cuerpo, cabeza, borde_col=None, extra=()):
    """Contorno exterior de la silueta completa y una línea suave donde la cabeza pisa el cuerpo (barbilla, mejillas)."""
    """Una sola silueta: contorno oscuro solo por fuera; donde una capa pisa a las de atrás, línea de sombra suave.
    Así la cabeza y la pata son parte del gato y no stickers encima."""
    capas = [cuerpo, cabeza, *extra]
    fig = capas[0].copy()
    for c in capas[1:]:
        fig.alpha_composite(c)
    fig = contorno(fig, borde_col or C["o"])
    atras = mascara(capas[0])
    for c in capas[1:]:
        m = mascara(c)
        borde = ImageChops.subtract(m, m.filter(ImageFilter.MinFilter(3)))
        fig.paste(Image.new("RGBA", fig.size, C["s"] + (255,)), mask=ImageChops.multiply(borde, atras))
        atras = ImageChops.lighter(atras, m)
    return fig

def mechones(d, cx, cy, rx, ry, desde, hasta, paso=22, largo=2, ancho=9, cae=1):
    """Mechones triangulares a lo largo de una elipse (ángulos en grados, 0 = derecha, 90 = abajo); caen un poco."""
    for a in range(desde, hasta + 1, paso):
        pt = lambda ang, k: (cx + (rx + k) * math.cos(math.radians(ang)), cy + (ry + k) * math.sin(math.radians(ang)))
        (x0, y0), (x1, y1), (tx, ty) = pt(a - ancho, -1), pt(a + ancho, -1), pt(a, largo)
        d.polygon([(round(x0), round(y0)), (round(tx), round(ty + cae)), (round(x1), round(y1))], fill=C["w"])

def punto(d, x, y, col):
    if 0 <= x < GW and 0 <= y < GH:
        d.point((x, y), fill=col)

def patron(d, x0, y0, filas, cols=C):
    for dy, f in enumerate(filas):
        for dx, ch in enumerate(f):
            if ch != ".":
                punto(d, x0 + dx, y0 + dy, cols[ch])

def oscuro(c, f=0.62):
    return tuple(int(v * f) for v in c)

def ojos_anime(d, ex_i, ex_d, ey, p, w=5, h=5):
    """Ojos sin delineado: iris de color (más oscuro arriba, más claro abajo), pupila grande de 2x3 y brillo encima.
    Las pupilas miran un poco hacia el centro; `mira` las mueve a un lado."""
    linea = ANIME["o"]  # párpado cerrado: línea lila suave, no negra
    for lado, (ex, iris) in enumerate(((ex_i, C["L"]), (ex_d, C["R"]))):
        if p.get("feliz"):
            patron(d, ex, ey + (h - 1) // 2 - 1, ["." + "x" * (w - 2) + ".", "x" + "." * (w - 2) + "x"], {"x": linea})
            continue
        if p["parpado"] == 2:
            patron(d, ex, ey + (h - 1) // 2, ["x" + "." * (w - 2) + "x", "." + "x" * (w - 2) + "."], {"x": linea})
            continue
        claro = tuple(min(255, v + (255 - v) // 2) for v in iris)
        cols = {"D": oscuro(iris, 0.78), "I": iris, "C": claro}
        filas = ["." + "D" * (w - 2) + ".", "D" * w] + ["I" * w] * (h - 3) + ["." + "C" * (w - 2) + "."]
        if p["parpado"] == 1:  # medio cerrado: la piel tapa la parte de arriba
            filas = ["." * w, "." + "x" * (w - 2) + "."] + filas[2:]
            cols["x"] = linea
        patron(d, ex, ey, filas, cols)
        px0 = ex + (w - 2) // 2 + (1 if lado == 0 and w % 2 else 0) + p["mira"]  # pupila de 2 de ancho
        px0 = max(ex, min(ex + w - 2, px0))
        y0 = ey + (1 if p["parpado"] == 0 else 2)
        d.rectangle([px0, y0, px0 + 1, ey + h - 2], fill=C["k"])
        if p["parpado"] == 0:
            punto(d, px0, ey + 1, C["h"])                                   # brillo sobre la pupila
            punto(d, px0 + 2 if px0 + 2 < ex + w else px0 - 1, ey + h - 2, C["h"])  # chispa chica

def sentado(p, cx=CX, anime=1):
    """El gato sentado, en primer plano: cabeza grande, pecho con melena y las dos manitos apoyadas abajo
    (las ancas quedan fuera del cuadro). Devuelve la figura y (hx, hy): centro de la cara y parte de arriba de la cabeza."""
    b, g = p["bob"], p["giro"]
    R = 11  # radio de la cabeza (9 en el plano general de v1.0)
    hx = cx + g
    cuerpo = capa(); d = ImageDraw.Draw(cuerpo)
    fase = [0, 1, 2, 2, 1, 0, 0, 0][(p["cola"] // 2) % 8]
    cola = [(cx + 11, 29), (cx + 15, 28), (cx + 18, 26 - fase), (cx + 20, 23 - fase), (cx + 21, 20 - fase * 2)]
    for n, (x, y) in enumerate(cola):  # cola gruesa hecha de bolitas de pelo, con mechones arriba
        r = 3 if n < 3 else 2
        d.ellipse([x - r, y - r, x + r, y + r], fill=C["w"])
        d.polygon([(x - 2, y - r + 1), (x - 1 + (n % 2), y - r - 1), (x + 1, y - r + 1)], fill=C["w"])
    tx, ty = cola[-1]
    d.polygon([(tx - 1, ty - 1), (tx + 2, ty - 4), (tx + 2, ty)], fill=C["w"])  # pincel de la punta
    d.ellipse([cx - 15, 20 + b, cx + 15, 44], fill=C["w"])  # hombros (el resto del cuerpo, fuera de cuadro)
    mechones(d, cx, 32 + b / 2, 15, 12, -70, -26)            # flanco derecho
    mechones(d, cx, 32 + b / 2, 15, 12, 206, 250)            # flanco izquierdo
    d.ellipse([cx - 10, 14 + b, cx + 10, 34], fill=C["w"])   # pecho
    mechones(d, cx, 23 + b / 2, 10, 9, -30, 10, paso=20)
    mechones(d, cx, 23 + b / 2, 10, 9, 170, 210, paso=20)
    manos = capa(); dm = ImageDraw.Draw(manos)  # manitos apoyadas: capa propia para que se lea su borde sobre el pecho
    apoyadas = [cx + 2] if p.get("pata") else [cx - 9, cx + 2]  # (la de la izquierda la dibuja manito cuando se levanta)
    for x0 in apoyadas:
        dm.ellipse([x0, 22, x0 + 7, 29], fill=C["w"])  # enteras, apoyadas en el borde de abajo
    cab = capa(); d = ImageDraw.Draw(cab)
    yi = b + p["oreja_i"] + (1 if g < 0 else 0)
    yd = b + p["oreja_d"] + (1 if g > 0 else 0)
    xi, xd = hx - 8 - p["oreja_i"], hx + 8 + p["oreja_d"]
    d.polygon([(hx - 11, 11 + b), (xi, yi + 1), (hx - 3, 6 + b)], fill=C["w"])
    d.polygon([(hx + 11, 11 + b), (xd, yd + 1), (hx + 3, 6 + b)], fill=C["w"])
    d.ellipse([hx - R, 4 + b, hx + R, 20 + b], fill=C["w"])
    d.polygon([(hx - R + 1, 12 + b), (hx - R - 3, 18 + b), (hx - 6, 19 + b)], fill=C["w"])  # mejillas peludas
    d.polygon([(hx + R - 1, 12 + b), (hx + R + 3, 18 + b), (hx + 6, 19 + b)], fill=C["w"])
    brazo = manito(cx, b, *p["pata"]) if p.get("pata") else None
    fig = unir(cuerpo, cab, ANIME["o"] if anime else None, extra=[manos] + ([brazo[0]] if brazo else []))
    d = ImageDraw.Draw(fig)
    punto(d, xi, max(0, yi), C["c"]); punto(d, xd, max(0, yd), C["c"])
    d.line([(hx - 6, 7 + b), (xi + 1, yi + 3)], fill=C["p"])  # franja rosada fina dentro de la oreja
    d.line([(hx + 6, 7 + b), (xd - 1, yd + 3)], fill=C["p"])
    dedos = [(x0, 27) for x0 in apoyadas] + ([brazo[1][:2]] if brazo and not brazo[1][2] else [])
    for x0, y in dedos:  # tres deditos por mano: dos rayitas abajo
        for x in (x0 + 2, x0 + 5):
            punto(d, x, y + 1, C["s"])
    # melena del pecho: mechones en V entre la barbilla y las manos, y el volumen del lado derecho
    patron(d, cx - 2, 20 + b, ["s...s", ".s.s.", "..s.."])
    for y in range(23 + b, 30):
        if y % 4 != 0:
            punto(d, cx + 12, y, C["s"])
    for x, y in cola[2:4]:
        punto(d, x, y + 1, C["s"])
    if brazo and brazo[1][2]:  # la palma hacia afuera: tres deditos y la almohadilla rosada
        px_, py_, _ = brazo[1]
        patron(d, px_ - 3, py_ - 2, ["p.p.p", ".....", ".ppp.", ".ppp."], {"p": C["p"]})
    w = 6
    ojos_anime(d, hx - 1 - w, hx + 2, 8 + b, p, w, 6)
    for x0 in (hx - 8, hx + 6):  # rubor bajo la esquina de afuera de cada ojo
        patron(d, x0, 15 + b, ["rrr"], {"r": ANIME["r"]})
    boca = [".P.", "nkn", ".k."] if p.get("boca") else [".P.", "n.n", ".P."] if p.get("lengua") else [".P.", "n.n"]
    patron(d, hx - 1 + g, 14 + b, boca)  # nariz y boquita (con lengua afuera cuando hace calor)
    return fig, (hx, 4 + b)

def manito(cx, b, gesto, fase):
    """Pata delantera levantada, como capa de la misma silueta (sin contorno propio).
    'saludo': la pata sube por el costado y la mano se mece al lado de la mejilla, con la palma hacia ti.
    'toque': la manito de la izquierda golpea el suelo al ritmo."""
    im = capa(); d = ImageDraw.Draw(im)
    if gesto == "saludo":
        dx = [0, 1, 1, 0, -1, -1][fase % 6]
        px_, py_ = cx - 14 + dx, 13 + b  # la mano entera queda dentro del cuadro y lejos de la esquina redondeada
        x0, y0 = cx - 10, 24 + b  # el hombro, dentro del pelo del costado
        for k in range(6):
            f = k / 5
            x, y = round(x0 + (px_ - x0) * f), round(y0 + (py_ + 3 - y0) * f)
            d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=C["w"])
        d.polygon([(x0 - 2, y0 - 1), (x0 - 5, y0 + 1), (x0 - 2, y0 + 2)], fill=C["w"])  # mechón bajo el brazo
        d.ellipse([px_ - 4, py_ - 3, px_ + 3, py_ + 3], fill=C["w"])
        return im, (px_, py_, True)
    sube = [0, 1, 3, 2, 0, 0][fase % 6]
    x0 = cx - 9
    d.ellipse([x0, 22 - sube, x0 + 7, 29 - sube], fill=C["w"])
    return im, (x0, 27 - sube, False)


# ------------------------------------------------------------------ accesorios y fondo
def notas(d, t, hx, hy):
    for x, fase, col in ((42, 0, (255, 255, 255)), (47, 7, (255, 230, 0))):
        y = 20 - ((t + fase) % 22)
        patron(d, x, y, ["..X.", "..XX", "..X.X", "..X.", "XXX.", "XXX."], {"X": col})

def lentes(d, t, hx, hy, ey, ancho, alto=4):
    """ey = fila de arriba de los ojos; los cristales tapan los 4 px del ojo."""
    d.rectangle([hx - ancho - 1, ey + 1, hx + ancho + 1, ey + 1], fill=(10, 10, 10))
    for x0, x1 in ((hx - ancho, hx - 2), (hx + 2, hx + ancho)):  # ancho = distancia del centro al borde de afuera del ojo
        d.rectangle([x0, ey, x1, ey + alto - 1], fill=(15, 15, 15))
    g = (t // 2) % 4
    punto(d, hx - ancho + g, ey + 1, (0, 255, 65)); punto(d, hx + 2 + g, ey + 1, (0, 255, 65))

def zzz(d, t, x0):
    for n, (x, y) in enumerate(((x0, 10), (x0 + 4, 5), (x0 + 8, 0))):
        if n <= (t // 6) % 4 - 1 or n == 0:
            patron(d, x, y, ["XXX", "..X", ".X.", "XXX"], {"X": (255, 255, 255)})

def gorro(d, hx, hy):
    AZ, CL = (70, 110, 220), (150, 195, 255)
    for n in range(5):
        y = hy + 3 - n
        a, z = hx - 7 + n * 2, hx + 7 + n
        if y >= 0:
            d.rectangle([a, y, z, y], fill=CL if n % 2 == 0 else AZ)
    d.rectangle([hx + 12, max(0, hy - 2), hx + 13, max(0, hy - 2) + 1], fill=(255, 230, 0))

def cafe(d, t, x):
    patron(d, x, 23, ["oooooo.", "occcco.", "owwwwoo", "owwwwow", "owwwwoo", "oooooo."],
           {"o": (38, 40, 66), "w": (230, 120, 90), "c": (110, 60, 30)})
    for n in range(3):
        y = 22 - ((t // 2 + n * 2) % 7)
        punto(d, x + 2 + ((y + n) % 2), y, (200, 200, 220))

def fondo(nombre, t):
    col, est = FONDOS[nombre]
    im = Image.new("RGBA", (GW, GH), col + (255,))
    d = ImageDraw.Draw(im)
    for n, (x, y) in enumerate(ESTRELLAS):  # titilan en su lugar: el gato está quieto
        f = (t // 3 + n * 2) % 8
        if f < 5:
            punto(d, x, y, est)
        if f == 2:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                punto(d, x + dx, y + dy, est)
    return im


def boina(d, t, hx, hy):
    patron(d, hx - 6, hy - 3, ["......k......", "...rrrrrrr...", ".rrrrrrrrrrr.", "rrrrrrrrrrrrr", ".ooooooooooo."],
           {"r": (200, 30, 60), "o": (120, 10, 35), "k": (120, 10, 35)})

def lapiz(d, t, hx, hy):
    patron(d, hx + 5, hy - 4, ["....pp", "...yyp", "..yyy.", ".yyy..", "kyy...", "k....."],
           {"p": C["P"], "y": AMAR, "k": (60, 60, 60)})

def globo(d, t, hx, hy):
    patron(d, 39, 1, [".WWWWWWWWW.", "WWWWWWWWWWW", "WWWWWWWWWWW", ".WWWWWWWWW.", "..WW.......", ".W........."], {"W": BLANCO})
    for n in range(1 + (t // 3) % 3):  # «escribiendo…»
        d.rectangle([41 + n * 3, 2, 42 + n * 3, 3], fill=(0, 51, 102))

def control(d, t, hx, hy):
    luz = (255, 60, 60) if (t // 2) % 2 else (60, 160, 255)
    patron(d, hx - 6, 23, [".gggggggggg.", "ggwgggggbggg", "gwwwggggbgbg", "ggwgggggg.gg", ".ggg....ggg."],
           {"g": (90, 90, 105), "w": BLANCO, "b": luz})

def palomitas(d, t, hx, hy):
    x = 44
    for n in range(6):  # caja a rayas
        d.line([(x + n, 23), (x + n, 29)], fill=ROJO if n % 2 == 0 else BLANCO)
    patron(d, x, 20, ["..w.y.", ".wywww", "wwywyw"], {"w": BLANCO, "y": (255, 220, 120)})
    salto = [0, 1, 2, 3, 2, 1][t % 6]
    if t % 12 < 6:
        punto(d, x + 3, 19 - salto, BLANCO)

def audifonos(d, t, hx, hy):
    BAND, CUP = (70, 70, 82), (35, 35, 46)
    d.line([(hx - 10, hy + 4), (hx - 7, hy), (hx + 7, hy), (hx + 10, hy + 4)], fill=BAND)
    d.rectangle([hx - 13, hy + 5, hx - 10, hy + 10], fill=CUP); d.rectangle([hx + 10, hy + 5, hx + 13, hy + 10], fill=CUP)
    d.line([(hx + 10, hy + 10), (hx + 8, hy + 12), (hx + 4, hy + 12)], fill=BAND)  # brazo del micrófono
    punto(d, hx + 3, hy + 12, (255, 60, 60) if (t // 3) % 2 else (150, 30, 30))

def corbata(d, t, hx, hy):
    patron(d, hx - 2, hy + 17, [".kkk.", "..r..", ".rrr.", ".rrr.", ".rro.", "..o.."], {"k": (120, 10, 20), "r": ROJO, "o": (120, 10, 20)})

def bateria(d, t, hx, hy):
    patron(d, 41, 2, ["gggggggg.", "g......gg", "g......gg", "gggggggg."], {"g": (170, 170, 180)})
    if (t // 3) % 2:
        d.rectangle([42, 3, 42, 4], fill=(255, 70, 70))

def rayo(d, t, hx, hy):
    if (t // 3) % 2:
        patron(d, 43, 1, ["..XX", ".XX.", "XXXX", ".XX.", "XX..", "X..."], {"X": AMAR})

def sudor(d, t, hx, hy):
    GOTA = (150, 220, 255)
    for x, fase in ((hx - 13, 0), (hx + 13, 3)):
        y = hy + 3 + (t + fase) % 6
        punto(d, x, y, GOTA); punto(d, x, y + 1, GOTA); punto(d, x - 1, y + 1, GOTA)

def calor(d, t, hx, hy):
    for n, x in enumerate((hx - 4, hx, hx + 4)):  # ondas de calor que suben desde la cabeza
        for k in range(3):
            y = (hy - 1 - k - (t // 2 + n) % 3)
            if y >= 0:
                punto(d, x + ((y + n) % 2), y, (255, 150, 70))

def pregunta(d, t, hx, hy):
    if (t // 4) % 2:
        patron(d, 43, 1, [".XX.", "X..X", "...X", "..X.", ".X..", "....", ".X.."], {"X": BLANCO})

def sombrero_bruja(d, t, hx, hy):
    NEG, LILA = (35, 20, 50), (130, 60, 190)
    d.rectangle([hx - 10, hy + 1, hx + 10, hy + 1], fill=NEG)  # ala
    for n, (a, z) in enumerate([(-6, 6), (-5, 5), (-4, 4), (-3, 4), (-2, 4), (0, 5)]):
        if hy - n >= 0:
            d.rectangle([hx + a, hy - n, hx + z, hy - n], fill=NEG)
    d.rectangle([hx + 5, max(0, hy - 6), hx + 7, max(0, hy - 6)], fill=NEG)  # punta doblada
    d.rectangle([hx - 6, hy, hx + 6, hy], fill=LILA); d.rectangle([hx - 1, hy, hx + 1, hy], fill=AMAR)

def gorro_navidad(d, t, hx, hy):
    for n, (a, z) in enumerate([(-6, 6), (-5, 6), (-3, 7), (-1, 8), (2, 9)]):
        if hy - n >= 0:
            d.rectangle([hx + a, hy - n, hx + z, hy - n], fill=ROJO)
    d.rectangle([hx - 8, hy + 1, hx + 8, hy + 2], fill=BLANCO)  # borde de piel
    d.ellipse([hx + 9, max(0, hy - 4), hx + 12, max(0, hy - 4) + 3], fill=BLANCO)  # pompón

def gorro_fiesta(d, t, hx, hy):
    for n, (a, z) in enumerate([(-3, 3), (-3, 2), (-2, 2), (-1, 1), (-1, 0)]):
        if hy + 1 - n >= 0:
            d.rectangle([hx + a, hy + 1 - n, hx + z, hy + 1 - n], fill=CONFETI[n % 5])
    d.rectangle([hx - 1, max(0, hy - 5), hx, max(0, hy - 5) + 1], fill=AMAR)
    for n, x in enumerate((2, 7, 36, 44, 32, 4, 49)):  # confeti que cae
        punto(d, x, (t + n * 5) % GH, CONFETI[n % 5])

def chupalla(d, t, hx, hy):
    PAJA, SOMBRA, CINTA = (235, 205, 120), (185, 145, 70), ROJO
    d.rectangle([hx - 12, hy + 1, hx + 12, hy + 1], fill=PAJA); d.rectangle([hx - 11, hy + 2, hx + 11, hy + 2], fill=SOMBRA)
    d.rectangle([hx - 5, max(0, hy - 3), hx + 5, hy], fill=PAJA); d.rectangle([hx - 5, hy, hx + 5, hy], fill=CINTA)
    for x in (hx - 3, hx, hx + 3):  # tejido
        d.line([(x, max(0, hy - 2)), (x, hy - 1)], fill=SOMBRA)

def destello(d, t, hx, hy):
    """Confirmación del triple toque: chispas que salen de la cabeza y se apagan."""
    if t % 12 >= 10:
        return
    i = t % 12
    cx, cy = hx, hy + 6
    for n, (dx, dy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1), (0, -1), (-1, 0), (1, 0), (0, 1))):
        k = (5 if n < 4 else 6) + i
        x, y = cx + dx * k * 2, cy + dy * k
        col = AMAR if (n + i) % 2 else BLANCO
        if 0 <= x < GW and 0 <= y < GH:
            punto(d, x, y, col)
            if i < 5:
                for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    punto(d, x + ex, y + ey, col)

def _feliz_musica(p, t):
    return {**p, "feliz": (t // 8) % 2 == 1, "bob": 1 if t % 4 >= 2 else 0, "pata": ("toque", t)}

def _saludo(p, t):
    return {**p, "mira": 0, "giro": 0, "parpado": 0, "feliz": 8 <= t % 24 < 14, "pata": ("saludo", t // 2)}

def _dormido(p, t):
    return {**p, "parpado": 2, "mira": 0, "giro": 0, "bob": 1 if t % 16 >= 8 else 0}

def _cansado(p, t):
    return {**p, "parpado": 2 if p["parpado"] == 2 else 1}

def _al_frente(p, t):
    return {**p, "mira": 0, "giro": 0}

def _confundido(p, t):
    return {**p, "mira": [-1, 0, 1, 0][(t // 6) % 4], "giro": 0}


def px(r, x0, y0, filas, colores):
    """Dibuja un patrón de texto: cada carácter distinto de '.' es una clave de `colores`."""
    for dy, fila in enumerate(filas):
        for dx, ch in enumerate(fila):
            if ch != ".":
                r(x0 + dx, y0 + dy, x0 + dx, y0 + dy, colores[ch])


# --- Panel de media: a la derecha del gato, 36x20 px (54 pt) con un solo botón de 32x18 px (48 pt; 60 en v1.0).
# Toque = play/pausa; deslizar a la derecha = siguiente; a la izquierda = anterior.
PW, BX, BW, BY0, BY1 = 36, 2, 32, 1, H - 2
ICONOS = {
    "anterior": ["X.....X.X", "X....XX.X", "X...XXXXX", "X..XXXXXX", "X...XXXXX", "X....XX.X", "X.....X.X"],
    "play": ["..X......", "..XXX....", "..XXXXX..", "..XXXXXX.", "..XXXXX..", "..XXX....", "..X......"],
    "pausa": ["..XX.XX..", "..XX.XX..", "..XX.XX..", "..XX.XX..", "..XX.XX..", "..XX.XX..", "..XX.XX.."],
    "siguiente": ["X.X.....X", "X.XX....X", "XXXXX...X", "XXXXXX..X", "XXXXX...X", "X.XX....X", "X.X.....X"],
}
ICONO_X, ICONO_Y = BX + (BW - 9) // 2, (H - 7) // 2
# Un esquema de color por cada base del gato: el botón cambia junto con el arcoíris.
ESQUEMAS = {
    "base": dict(cielo=NAVY, estrella=WHT, silueta=(35, 75, 135), marco=(90, 150, 230), fondo=(0, 40, 85),
                 hundido=(0, 70, 140), pista=(55, 95, 160), icono=WHT, acento=YEL, estela=RAIN),
    "matrix": dict(cielo=(0, 12, 0), estrella=(0, 200, 50), silueta=(0, 70, 20), marco=(0, 200, 50), fondo=(0, 30, 5),
                   hundido=(0, 60, 15), pista=(0, 110, 30), icono=(0, 255, 65), acento=WHT, estela=MATRIX),
    "destenida": dict(cielo=(20, 35, 60), estrella=(150, 150, 150), silueta=(55, 65, 85), marco=(130, 140, 160),
                      fondo=(30, 40, 60), hundido=(50, 60, 85), pista=(85, 95, 115), icono=(210, 210, 210),
                      acento=(230, 215, 140), estela=FADED),
}


def cielo(i, fondo, estrella):
    """Fondo del panel: el mismo cielo que la base del gato, con estrellas a la misma velocidad."""
    im = Image.new("RGBA", (PW, H), fondo + (255,))
    d = ImageDraw.Draw(im)
    r = lambda x0, y0, x1, y1, c: d.rectangle([x0, y0, x1, y1], fill=c)
    k = i % 6
    for sx, sy in [(4, 2), (21, 17), (33, 1), (12, 10), (27, 6), (35, 12)]:
        x = (sx - k * 3) % PW
        if k % 2:
            r(x - 1, sy, x + 1, sy, estrella); r(x, sy - 1, x, sy + 1, estrella)
        else:
            r(x, sy, x, sy, estrella)
    return im


def capa_boton():
    """Lienzo transparente del tamaño del panel, para capas que solo pintan el botón."""
    im = Image.new("RGBA", (PW, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    return im, (lambda x0, y0, x1, y1, c: d.rectangle([x0, y0, x1, y1], fill=c))


def marco(r, color, fondo, dy=0):
    """El botón, con esquinas recortadas; dy=1 lo hunde un píxel."""
    x0, x1, y0, y1 = BX, BX + BW - 1, BY0 + dy, BY1
    r(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fondo)
    r(x0 + 2, y0, x1 - 2, y0, color); r(x0 + 2, y1, x1 - 2, y1, color)
    r(x0, y0 + 2, x0, y1 - 2, color); r(x1, y0 + 2, x1, y1 - 2, color)
    for cx, cy in ((x0 + 1, y0 + 1), (x1 - 1, y0 + 1), (x0 + 1, y1 - 1), (x1 - 1, y1 - 1)):
        r(cx, cy, cx, cy, color)


def pistas(r, color):
    """‹ › tenues en los bordes: el botón se puede deslizar."""
    px(r, BX + 3, ICONO_Y + 2, [".X", "X.", ".X"], {"X": color})
    px(r, BX + BW - 5, ICONO_Y + 2, ["X.", ".X", "X."], {"X": color})


def panel(c, centro=None):
    """Capa transparente sobre el cielo. centro=None: sin reproductor, una silueta tenue. 'play' o 'pausa': botón encendido."""
    def capa(i):
        im, r = capa_boton()
        if centro:
            marco(r, c["marco"], c["fondo"])
            pistas(r, c["pista"])
        px(r, ICONO_X, ICONO_Y, ICONOS[centro or "play"], {"X": c["icono"] if centro else c["silueta"]})
        return im
    return capa


# Las animaciones de toque y deslizar duran 8 cuadros: el plugin muestra los cuadros 4 a 11 de la tira.
def toque(c, de, a):
    """Toque en play/pausa: se hunde con el ícono viejo, cambia al nuevo y vuelve a su lugar."""
    def capa(i):
        im, r = capa_boton()
        k = max(i, 4)
        hundido = k < 8
        marco(r, c["acento"] if k < 10 else c["marco"], c["hundido"] if hundido else c["fondo"], 1 if hundido else 0)
        pistas(r, c["pista"])
        color = c["acento"] if k < 8 else c["icono"]
        px(r, ICONO_X, ICONO_Y + (1 if hundido else 0), ICONOS[de if k < 6 else a], {"X": color})
        return im
    return capa


def desliza(c, sentido):
    """Deslizar: el ícono de siguiente/anterior sale disparado hacia ese lado dejando una estela de arcoíris."""
    ico = "siguiente" if sentido > 0 else "anterior"
    def capa(i):
        im, r = capa_boton()
        k = max(i, 4)
        if k >= 10:
            return im  # vuelve a verse el botón normal de abajo
        marco(r, c["acento"], c["hundido"])
        x = ICONO_X + sentido * (k - 4) * 4
        largo = 2 + (k - 4) * 3
        a, b = (x - largo, x - 1) if sentido > 0 else (x + 9, x + 8 + largo)  # estela detrás del ícono
        a, b = max(a, BX + 1), min(b, BX + BW - 2)
        for n, y in enumerate((ICONO_Y + 1, ICONO_Y + 3, ICONO_Y + 5)):
            if a <= b:
                r(a, y, b, y, c["estela"][(n * 2 + k) % 6])
        for dy, fila in enumerate(ICONOS[ico]):
            for dx, ch in enumerate(fila):
                if ch == "X" and BX + 1 <= x + dx <= BX + BW - 2:
                    r(x + dx, ICONO_Y + dy, x + dx, ICONO_Y + dy, c["acento"])
        return im
    return capa
