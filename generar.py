"""Arma Nanini.swift: sprites (de dibujo.py) y reglas de combinación embebidos en la plantilla Nanini.swift.in.

Capas del gato (52x30 pt, tiras de 96 cuadros): fondo_*, gato_<pose>, accesorios. Los accesorios de la cabeza se
generan una vez por familia de pose (accesorio@familia) para que sigan a la cabeza cuando respira o la gira.
Panel de media (54x30 pt) y transitorias (destello, ráfaga): tiras de 12 cuadros, como en nyan-touchbar.
Uso: python3 generar.py   (escribe Nanini.swift y previews/; necesita Pillow)
"""
import base64, io, json, os, re
from PIL import Image, ImageChops, ImageDraw, ImageFont

import dibujo as D

HERE = os.path.dirname(os.path.abspath(__file__))
GW, GH, S, N = D.GW, D.GH, D.S, D.N            # gato: 52x30 px, x2, 96 cuadros
PW, PH, PS, PN = D.PW, D.H, D.PS, D.PN         # panel: 36x20 px, x3, 12 cuadros
ANCHO = GW + PW * PS // S                      # widget completo en la grilla del gato: 52 + 54 = 106
RADIO = 8                                      # pt: esquinas redondeadas del widget (igual que cornerRadius en el plugin)

# ------------------------------------------------------------------ reglas (se copian tal cual al plugin)
# Pose del gato: la primera regla con un estado activo gana. El saludo va primero: si lo despiertas, te saluda.
POSES = [(["saludo"], "saludo"), (["noche", "inactivo"], "dormido"), (["musica"], "musica"),
         (["bateria_baja"], "cansado"), (["caliente"], "lengua"), (["sin_red"], "confundido"),
         (["juegos", "video", "videollamada"], "frente"), ([], "idle")]
# Cómo se mueve la cabeza en cada pose: los accesorios anclados se dibujan para esa familia.
FAMILIAS = {"dormido": "dormido", "musica": "musica", "saludo": "quieto", "frente": "quieto", "confundido": "quieto"}
POSE_FN = {"idle": lambda p, t: p, "cansado": D._cansado, "dormido": D._dormido, "musica": D._feliz_musica,
           "saludo": D._saludo, "frente": D._al_frente, "confundido": D._confundido,
           "lengua": lambda p, t: {**p, "lengua": True}}
FAMILIA_FN = {"idle": lambda p, t: p, "dormido": D._dormido, "musica": D._feliz_musica, "quieto": D._al_frente}
# Por zona del dibujo, la primera regla con un estado activo gana; así dos accesorios nunca se pisan.
ZONAS = [
    [(["terminal"], "fondo_matrix"), (["bateria_baja"], "fondo_destenida"), ([], "fondo_cielo")],
    [(["microfono", "videollamada"], "audifonos"), (["halloween"], "sombrero_bruja"), (["navidad"], "gorro_navidad"),
     (["fiestas_patrias"], "chupalla"), (["ano_nuevo"], "gorro_fiesta"), (["diseno"], "boina"),
     (["escritura"], "lapiz"), (["noche"], "gorro_noche")],                                        # cabeza
    [(["terminal"], "lentes")],                                                                    # ojos
    [(["videollamada"], "corbata")],                                                               # cuello
    [(["juegos"], "control"), (["video"], "palomitas"), (["manana"], "cafe")],                     # manos y lados
    [(["sin_red"], "pregunta"), (["cargando"], "rayo"), (["bateria_baja"], "bateria"),
     (["noche", "inactivo"], "zzz"), (["musica"], "notas"), (["chat"], "globo")],                  # arriba a la derecha
    [(["cpu"], "sudor")], [(["caliente"], "calor")],
]
ACCESORIOS = {  # nombre → función (d, t, hx, hy)
    "audifonos": D.audifonos, "sombrero_bruja": D.sombrero_bruja, "gorro_navidad": D.gorro_navidad,
    "chupalla": D.chupalla, "gorro_fiesta": D.gorro_fiesta, "boina": D.boina, "lapiz": D.lapiz,
    "gorro_noche": lambda d, t, hx, hy: D.gorro(d, hx, hy), "lentes": lambda d, t, hx, hy: D.lentes(d, t, hx, hy, hy + 4, 7, 6),
    "corbata": D.corbata, "control": D.control, "sudor": D.sudor, "calor": D.calor,
    "palomitas": D.palomitas, "cafe": lambda d, t, hx, hy: D.cafe(d, t, 44), "pregunta": D.pregunta, "rayo": D.rayo,
    "bateria": D.bateria, "zzz": lambda d, t, hx, hy: D.zzz(d, t, 39), "notas": D.notas, "globo": D.globo,
}
ANCLADOS = {"audifonos", "sombrero_bruja", "gorro_navidad", "chupalla", "gorro_fiesta", "boina", "lapiz",
            "gorro_noche", "lentes", "corbata", "control", "sudor", "calor"}


def elegir(reglas, e):
    return next((c for est, c in reglas if not est or set(est) & e), None)


def capas_para(e):
    """Lo mismo que capasPara() del plugin: fondo, pose y accesorios para un conjunto de estados."""
    pose = elegir(POSES, e)
    fam = FAMILIAS.get(pose, "idle")
    c = [elegir(ZONAS[0], e), "gato_" + pose]
    for z in ZONAS[1:]:
        a = elegir(z, e)
        if a:
            c.append(f"{a}@{fam}" if a in ANCLADOS else a)
    return c


# ------------------------------------------------------------------ capas
IDLE = D.linea_idle()
assert len(IDLE) == N


def ancla(p):
    return D.CX + p["giro"], 4 + p["bob"]  # igual que sentado(): hx = cx + giro, hy = 4 + bob


def capa_gato(pose):
    def f(t):
        fig, _ = D.sentado(POSE_FN[pose](IDLE[t], t))
        return fig
    return f


def capa_accesorio(nombre, fam):
    def f(t):
        im = D.capa(); d = ImageDraw.Draw(im)
        p = FAMILIA_FN[fam](IDLE[t], t)
        ACCESORIOS[nombre](d, t, *ancla(p))
        return im
    return f


def destello(i):
    im = D.capa(); D.destello(ImageDraw.Draw(im), i, D.CX, 4)
    return im


def rafaga(i):
    """Cambio de mood: destellos que cruzan el panel y llegan a la cabeza del gato."""
    im = Image.new("RGBA", (ANCHO, GH), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cols = [(255, 255, 255), (255, 230, 0), (250, 182, 196), (150, 195, 255)]  # blanco, amarillo, rubor, celeste
    for n in range(26):
        y0, v = (n * 7) % GH, 8 + (n * 3) % 6
        x = ANCHO - 1 - (i - n % 4) * v
        y = round(y0 + (10 - y0) * min(1, max(0, (ANCHO - x) / (ANCHO - D.CX))))
        if D.CX <= x < ANCHO and i >= n % 4:
            d.rectangle([x, y, x + 1, y], fill=cols[n % 4])
    if i in (8, 9):
        d.rectangle([D.CX - 13, 1, D.CX + 13, 22], outline=(255, 255, 255))
    return im


CAPAS = {}  # nombre → (función por cuadro, cuadros, escala)
for bg in ("cielo", "matrix", "destenida"):
    CAPAS[f"fondo_{bg}"] = (lambda t, bg=bg: D.fondo(bg, t), N, S)
for pose in POSE_FN:
    CAPAS[f"gato_{pose}"] = (capa_gato(pose), N, S)
for nombre in ACCESORIOS:
    for fam in (FAMILIA_FN if nombre in ANCLADOS else ["idle"]):
        CAPAS[f"{nombre}@{fam}" if nombre in ANCLADOS else nombre] = (capa_accesorio(nombre, fam), N, S)
CAPAS["destello"] = (destello, PN, S)
CAPAS["rafaga"] = (rafaga, PN, S)
for e, c in D.ESQUEMAS.items():
    CAPAS.update({
        f"cielo_{e}": (lambda i, c=c: D.cielo(i, c["cielo"], c["estrella"]), PN, PS),
        f"panel_apagado_{e}": (D.panel(c), PN, PS), f"panel_play_{e}": (D.panel(c, "play"), PN, PS),
        f"panel_pausa_{e}": (D.panel(c, "pausa"), PN, PS),
        f"toque_a_pausa_{e}": (D.toque(c, "play", "pausa"), PN, PS), f"toque_a_play_{e}": (D.toque(c, "pausa", "play"), PN, PS),
        f"desliza_siguiente_{e}": (D.desliza(c, 1), PN, PS), f"desliza_anterior_{e}": (D.desliza(c, -1), PN, PS),
    })


def tira(fn, n, s):
    a = fn(0)
    out = Image.new("RGBA", (a.width * s * n, a.height * s), (0, 0, 0, 0))
    for i in range(n):
        out.paste((a if i == 0 else fn(i)).resize((a.width * s, a.height * s), Image.NEAREST), (i * a.width * s, 0))
    return out


def png(im):
    buf = io.BytesIO(); im.save(buf, "PNG", optimize=True); return buf.getvalue()


# ------------------------------------------------------------------ vistas para el README
VISTAS = {  # archivo → estados
    "normal": set(), "greeting": {"saludo"}, "music": {"musica"}, "terminal": {"terminal"}, "design": {"diseno"},
    "writing": {"escritura"}, "chat": {"chat"}, "games": {"juegos"}, "video": {"video"}, "microphone": {"microfono"},
    "video-call": {"videollamada"}, "low-battery": {"bateria_baja"}, "charging": {"cargando"}, "late-night": {"noche"},
    "morning": {"manana"}, "idle": {"inactivo"}, "high-cpu": {"cpu"}, "hot": {"caliente"}, "offline": {"sin_red"},
    "halloween": {"halloween"}, "christmas": {"navidad"}, "new-year": {"ano_nuevo"}, "fiestas-patrias": {"fiestas_patrias"},
    "terminal-music": {"terminal", "musica"},
}


def widget(estados, t, extra=()):
    """El widget completo como en la Touch Bar (106x30 pt), en píxeles reales (212x60), con las esquinas redondeadas."""
    c = capas_para(estados)
    gato = Image.new("RGBA", (GW * S, GH * S))
    for nombre in c + [x for x in extra if not x.startswith(("rafaga", "toque_", "desliza_"))]:
        fn, n, s = CAPAS[nombre]
        gato.alpha_composite(fn(t % n).resize((GW * S, GH * S), Image.NEAREST))
    esquema = {"fondo_matrix": "matrix", "fondo_destenida": "destenida"}.get(c[0], "base")
    pan = Image.new("RGBA", (PW * PS, PH * PS))
    for nombre in [f"cielo_{esquema}", f"panel_{'pausa' if 'musica' in estados else 'apagado'}_{esquema}"]:
        fn, n, s = CAPAS[nombre]
        pan.alpha_composite(fn(t % n).resize((PW * PS, PH * PS), Image.NEAREST))
    out = Image.new("RGBA", (gato.width + pan.width, GH * S))
    out.paste(gato, (0, 0)); out.paste(pan, (gato.width, 0))
    if "rafaga" in extra:
        out.alpha_composite(rafaga(t % PN).resize(out.size, Image.NEAREST))
    out.putalpha(ImageChops.multiply(out.split()[3], ESQUINAS))
    return out


def esquinas(w, h, r, k=8):
    """Máscara con esquinas redondeadas y borde suavizado (se dibuja k veces más grande y se achica)."""
    m = Image.new("L", (w * k, h * k), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w * k - 1, h * k - 1], r * k, fill=255)
    return m.resize((w, h), Image.LANCZOS)


ESQUINAS = esquinas(ANCHO * S, GH * S, RADIO * S)


def lista_swift(reglas, campo="capa"):
    return "[" + ", ".join("([" + ", ".join(f'"{x}"' for x in est) + f'], "{c}")' for est, c in reglas) + "]"


def validar_apps(cfg, plantilla):
    """Cada categoría de apps.json debe ser un estado que la plantilla reconozca, con bundle IDs bien formados."""
    conocidos = {x for est, _ in POSES for x in est} | {x for z in ZONAS for est, _ in z for x in est}
    for seccion in ("apps", "titulos"):
        for cat, lista in cfg[seccion].items():
            assert cat in conocidos, f"{seccion}.{cat} no es un estado conocido"
            assert len(lista) == len(set(lista)), f"{seccion}.{cat} tiene repetidos"
    for i in [x for lista in cfg["apps"].values() for x in lista] + cfg["navegadores"]:
        assert re.fullmatch(r"[\w.-]+\*?", i) and "." in i, f"bundle ID raro: {i}"


if __name__ == "__main__":
    # toda capa que una regla puede pedir existe
    for e in [set(est) for z in ZONAS for est, _ in z] + [set(est) for est, _ in POSES]:
        for c in capas_para(e):
            assert c in CAPAS, c
    tiras = {n: tira(fn, cuadros, s) for n, (fn, cuadros, s) in CAPAS.items()}
    for n, t in tiras.items():
        _, cuadros, s = CAPAS[n]
        ancho = {"rafaga": ANCHO * S}.get(n, PW * PS if s == PS else GW * S)
        assert t.size == (ancho * cuadros, 60), (n, t.size)
    # vistas: GIF por mood y una lámina con todos
    os.makedirs(os.path.join(HERE, "previews"), exist_ok=True)
    E = 2  # 424x120: se lee bien en GitHub
    fuente = ImageFont.truetype("/System/Library/Fonts/SFNS.ttf", 20) if os.path.exists("/System/Library/Fonts/SFNS.ttf") else None
    A, B = (GW * S + PW * PS) * E, GH * S * E
    lam = Image.new("RGB", (A * 2 + 40, (B + 40) * ((len(VISTAS) + 1) // 2)), (24, 24, 24))
    d = ImageDraw.Draw(lam)
    for k, (nombre, estados) in enumerate(VISTAS.items()):
        total = N if nombre == "normal" else 48
        ms = 62 if "cpu" in estados else 250 if "inactivo" in estados else 125
        fr = [Image.alpha_composite(Image.new("RGBA", (ANCHO * S, GH * S), (0, 0, 0, 255)), widget(estados, t))
              .convert("RGB").resize((A, B), Image.NEAREST) for t in range(total)]
        fr[0].save(os.path.join(HERE, "previews", nombre + ".gif"), save_all=True, append_images=fr[1:], duration=ms, loop=0)
        x, y = (k % 2) * (A + 40), (k // 2) * (B + 40)
        lam.paste(fr[4], (x, y)); d.text((x, y + B + 6), nombre, fill=(230, 230, 230), font=fuente)
    lam.save(os.path.join(HERE, "previews", "all-variants.png"))
    # Nanini.swift = plantilla + reglas + sprites
    plantilla = open(os.path.join(HERE, "Nanini.swift.in")).read()
    apps = open(os.path.join(HERE, "apps.json")).read().strip()
    validar_apps(json.loads(apps), plantilla)
    datos = ",\n".join(f'    "{n}": "{base64.b64encode(png(t)).decode()}"' for n, t in tiras.items())
    reemplazos = {
        "/*SPRITES*/": datos, "/*APPS*/": apps, "/*POSES*/": lista_swift(POSES),
        "/*FAMILIAS*/": "[" + ", ".join(f'"{a}": "{b}"' for a, b in FAMILIAS.items()) + "]",
        "/*ANCLADOS*/": "[" + ", ".join(f'"{a}"' for a in sorted(ANCLADOS)) + "]",
        "/*ZONAS*/": "[\n" + ",\n".join("    " + lista_swift(z) for z in ZONAS) + ",\n]",
    }
    for k, v in reemplazos.items():
        assert k in plantilla, k
        plantilla = plantilla.replace(k, v)
    open(os.path.join(HERE, "Nanini.swift"), "w").write(plantilla)
    print("ok:", len(tiras), "capas,", len(VISTAS), "vistas,", os.path.getsize(os.path.join(HERE, "Nanini.swift")) // 1024, "KB")
