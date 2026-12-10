#!/usr/bin/env python3
"""Los seis exámenes de conciencia (niños, jóvenes, novios, adultos, matrimonios, abuelos).

Las palabras y preguntas están en herramientas/examenes.txt, basadas en el examen de
la Parroquia San Sebastián Mártir (https://www.sansebastianmartir.es/confesion#examen).
Según dónde se coloque cada palabra en el juego o en las cartas:
  Nada → ninguna pregunta · Poco → 1 genérica · Regular → 2 concretas · Mucho → 3 incisivas.

Toma como plantilla las páginas de jóvenes ya construidas (2-examen-jovenes y
3-preguntas-jovenes) y escribe las doce páginas. Se ejecuta al final de construir.sh.
"""
import os, re, json

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# sufijo de la URL, nombre (los subtítulos de «Elige tu examen» están en migrar.py), público (para <title>),
# descripción, párrafos de presentación, título de la página de preguntas,
# párrafo extra en las preguntas. Las palabras y preguntas se leen de examenes.txt.
NIVELES = [
    {
        "sufijo": "-primaria",
        "nombre": "Niños",
        "para": "niños",
        "intro": [
            "El examen de conciencia es pensar con calma en lo que has hecho, para darte cuenta de en qué no te has portado bien con Dios, con los demás o contigo.",
            "Primero vas a colocar unas palabras según cuánto te pasan: <strong>mucho, regular, poco o nada</strong>. Después te haré unas preguntas sobre lo que hayas elegido.",
            "No pienses mucho, solo sé sincero. Nadie más va a ver tus respuestas.",
        ],
        "h1": "Algunas preguntas para niños como tú",
        "extra": "",
    },
    {
        "sufijo": "-jovenes",
        "nombre": "Jóvenes",
        "para": "jóvenes",
        "intro": [
            "El examen de conciencia es parar un momento y mirar tu vida con los ojos de Dios: qué ha ido bien y en qué le has fallado a Él, a los demás o a ti mismo desde tu última confesión.",
            "Primero colocarás unas palabras según cuánto han estado presentes en tu vida: <strong>mucho, regular, poco o nada</strong>. Con lo que marques te prepararemos después unas preguntas pensadas para ti.",
            "No le des muchas vueltas: lo importante es ser sincero. Tus respuestas se quedan solo en tu móvil.",
        ],
        "h1": "Algunas preguntas para jóvenes como tú",
        "extra": "",
    },
    {
        "sufijo": "-novios",
        "nombre": "Novios",
        "para": "novios",
        "intro": [
            "El examen de conciencia es mirar con calma vuestra vida y vuestro noviazgo a la luz del amor de Dios, para reconocer en qué le has fallado a Él, a los demás y a ti mismo desde tu última confesión.",
            "Primero colocarás unas palabras según cuánto han estado presentes en tu vida: <strong>mucho, regular, poco o nada</strong>. Con lo que marques te prepararemos después unas preguntas pensadas para novios.",
            "Lo importante es ser sincero. Tus respuestas se quedan solo en este dispositivo.",
        ],
        "h1": "Algunas preguntas para novios",
        "extra": "",
    },
    {
        "sufijo": "",
        "nombre": "Adultos",
        "para": "adultos",
        "intro": [
            "El examen de conciencia es mirar con calma tu vida a la luz del amor de Dios para reconocer en qué le has fallado a Él, a los demás y a ti mismo desde tu última confesión.",
            "Primero colocarás unas palabras según cuánto han estado presentes en tu vida: <strong>mucho, regular, poco o nada</strong>. Con lo que marques te prepararemos después unas preguntas concretas.",
            "No pienses demasiado: lo importante es ser sincero. Tus respuestas se quedan solo en este dispositivo.",
        ],
        "h1": "Algunas preguntas preparadas para ti",
        "extra": "",
    },
    {
        "sufijo": "-matrimonios",
        "nombre": "Matrimonios",
        "para": "matrimonios",
        "intro": [
            "El examen de conciencia es mirar con calma tu vida, tu matrimonio y tu familia a la luz del amor de Dios, para reconocer en qué le has fallado a Él, a tu esposo o esposa, a tus hijos y a los demás desde tu última confesión.",
            "Primero colocarás unas palabras según cuánto han estado presentes en tu vida: <strong>mucho, regular, poco o nada</strong>. Con lo que marques te prepararemos después unas preguntas pensadas para matrimonios.",
            "Lo importante es ser sincero. Tus respuestas se quedan solo en este dispositivo.",
        ],
        "h1": "Algunas preguntas para matrimonios",
        "extra": "",
    },
    {
        "sufijo": "-abuelos",
        "nombre": "Abuelos",
        "para": "abuelos",
        "intro": [
            "El examen de conciencia es mirar con calma, y con mucha paz, la propia vida a la luz del amor de Dios, para reconocer en qué le hemos fallado a Él, a la familia y a los demás desde la última confesión.",
            "Primero colocarás unas palabras según cuánto han estado presentes en tu vida: <strong>mucho, regular, poco o nada</strong>. Con lo que marques te prepararemos después unas preguntas pensadas para los mayores.",
            "Sin prisa y con sinceridad. Tus respuestas se quedan solo en este dispositivo.",
        ],
        "h1": "Algunas preguntas para abuelos",
        "extra": "Examínate si te ocurre alguna de estas cosas.",
    },
]

GRADOS = {"poco": 1, "regular": 2, "mucho": 3}


def leer_examenes():
    """Devuelve {nivel: [(palabra, descripción, {1: [...], 2: [...], 3: [...]})]}."""
    datos, nivel, actual = {}, None, None
    for num, linea in enumerate(open(os.path.join(RAIZ, "herramientas", "examenes.txt"), encoding="utf-8"), 1):
        linea = linea.strip()
        if not linea or linea.startswith("#"):
            continue
        if linea.startswith("= "):
            nivel = linea[2:].strip(); datos[nivel] = []
        elif linea.startswith("* "):
            palabra, _, desc = linea[2:].partition("|")
            actual = (palabra.strip(), desc.strip(), {1: [], 2: [], 3: []})
            datos[nivel].append(actual)
        else:
            grado, _, pregunta = linea.partition(":")
            assert grado in GRADOS and actual, f"examenes.txt línea {num}: {linea}"
            actual[2][GRADOS[grado]].append(pregunta.strip())
    for nivel, palabras in datos.items():
        for palabra, _, g in palabras:
            assert [len(g[1]), len(g[2]), len(g[3])] == [1, 2, 3], f"{nivel} · {palabra}: hacen falta 1, 2 y 3 preguntas"
    return datos


FUENTE = ('<p class="yc-mini">Con preguntas basadas en el examen de conciencia de la '
          '<a href="https://www.sansebastianmartir.es/confesion#examen" target="_blank" rel="noopener">'
          'Parroquia San Sebastián Mártir</a>.</p>')

SUFIJO_RE = r"(?:-[a-z]+)?"


def leer(slug):
    return open(os.path.join(RAIZ, slug, "index.html"), encoding="utf-8").read()


def escribir(slug, s):
    ruta = os.path.join(RAIZ, slug, "index.html")
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    open(ruta, "w", encoding="utf-8").write(s)


def sub1(patron, nuevo, s, flags=0):
    s2, n = re.subn(patron, lambda m: nuevo, s, count=1, flags=flags)
    assert n == 1, patron
    return s2


def rutas(s, suf):
    """Enlaces del camino y destinos: ../2-examen-xxx/ y ../3-preguntas-xxx/ del nivel."""
    s = re.sub(r"(2-examen|3-preguntas)" + SUFIJO_RE + "/", lambda m: m.group(1) + suf + "/", s)
    return s


def cabecera(s, titulo, desc, canonical):
    s = sub1(r"<title>.*?</title>", f"<title>{titulo}</title>", s)
    s = sub1(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{desc}">', s)
    s = sub1(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="https://www.yomeconfieso.es/{canonical}/">', s)
    s = sub1(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{titulo}">', s)
    s = sub1(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{desc}">', s)
    return s


def pagina_examen(plantilla, n):
    suf = n["sufijo"]
    s = rutas(plantilla, suf)
    titulo = f"Examen de conciencia para {n['para']} · yomeconfieso"
    s = cabecera(s, titulo, f"Examen de conciencia interactivo para {n['para']}.", "2-examen" + suf)
    s = sub1(r'<p class="yc-sub">[^<]*</p>', f'<p class="yc-sub">Para {n["para"]}</p>', s)
    intro = "".join(f"<p>{p}</p>" for p in n["intro"])
    s = sub1(r'(?<=<div class="yc-texto yc-lectura" id="examenIntro">).*?(?=<button type="button" class="yc-boton yc-boton-izq" id="empezarExamen">)',
             intro, s)
    s = sub1(r'(?<=<div class="juego-modal-cabecera"><span>Examen de conciencia · )[^<]*', n["nombre"], s)
    palabras = [p for p, _, _ in n["palabras"]]
    lista = ",\n".join("    " + json.dumps(p, ensure_ascii=False) for p in palabras)
    s = sub1(r"const wordList = \[.*?\];", "const wordList = [\n" + lista + "\n            ];", s, re.S)
    descripciones = {p: d for p, d, _ in n["palabras"]}
    s = sub1(r"<script>window\.PALABRAS_EXAMEN = .*?;\n(?:window\.DESCRIPCIONES_EXAMEN = .*?;\n)?",
             "<script>window.PALABRAS_EXAMEN = " + json.dumps(palabras, ensure_ascii=False) + ";\n"
             "window.DESCRIPCIONES_EXAMEN = " + json.dumps(descripciones, ensure_ascii=False) + ";\n", s, re.S)
    return s


def pagina_preguntas(plantilla, n):
    suf = n["sufijo"]
    s = rutas(plantilla, suf)
    s = cabecera(s, "Preguntas del examen · yomeconfieso",
                 f"Preguntas del examen de conciencia para {n['para']}.", "3-preguntas" + suf)
    s = sub1(r"<h1>[^<]*</h1></header>", f"<h1>{n['h1']}</h1></header>", s)
    # párrafo propio del nivel y fuente, justo después de las instrucciones
    s = re.sub(r'<p class="yc-nivel-extra">.*?</p>', "", s)
    s = re.sub(r'<p class="yc-mini">(?:Preguntas tomadas|Con preguntas basadas) del? examen.*?</p>', "", s, flags=re.S)
    extra = (f'<p class="yc-nivel-extra"><strong>{n["extra"]}</strong></p>' if n["extra"] else "") + FUENTE
    s = sub1(r"(?<=<p>Al finalizar verás un botón para continuar con tu preparación\.</p>)", extra, s)
    assert FUENTE in s
    mapa = []
    for palabra, _, grados in n["palabras"]:
        mapa.append(f"{json.dumps(palabra, ensure_ascii=False)}: {{\n  0: [],\n"
                    + ",\n".join(f"  {g}: {json.dumps(grados[g], ensure_ascii=False)}" for g in (1, 2, 3)) + "\n}")
    s = sub1(r"const preguntasMap = \{.*?\n\};\n(?:\nconst preguntasPositivas = .*?;\n)?",
             "const preguntasMap = {\n" + ",\n\n".join(mapa) + "\n};\n", s, re.S)
    # resumen: «• Muchas veces: ¿pregunta?» (las respondidas «Nunca» no se apuntan)
    resumen = ('        if (valor !== "Nunca.") {\n'
               '            textoFinal += "• " + valor.replace(/\\.$/, ":") + " " + pregunta + "\\n";\n'
               '        }')
    s = sub1(r"        (?:const apuntar = [^\n]*\n        if \(apuntar\)|if \(valor !== \"Nunca\.\"\)) \{\n            textoFinal \+= .*?\n        \}",
             resumen, s, re.S)
    return s

if __name__ == "__main__":
    examen = leer("2-examen-jovenes")
    preguntas = leer("3-preguntas-jovenes")
    datos = leer_examenes()
    assert set(datos) == {n["nombre"] for n in NIVELES}, sorted(datos)
    for n in NIVELES:
        n["palabras"] = datos[n["nombre"]]
        escribir("2-examen" + n["sufijo"], pagina_examen(examen, n))
        escribir("3-preguntas" + n["sufijo"], pagina_preguntas(preguntas, n))
        print("ok", n["nombre"], len(n["palabras"]), "palabras",
              6 * len(n["palabras"]), "preguntas")
