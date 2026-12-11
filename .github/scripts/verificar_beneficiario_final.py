#!/usr/bin/env python3
"""Comprueba que la portada (index.html) conserve el aviso permanente del beneficiario final.

El aviso es una publicación obligatoria (D. Leg. N.° 1372, art. 6.3 c), segundo párrafo;
D.S. N.° 003-2019-EF, art. 7.3): debe estar en la página de inicio, como texto real y visible,
sin clics, ventanas emergentes, carruseles, acordeones ni imágenes. Este script falla (código 1)
si un cambio de la web lo borra, lo esconde o lo deja incompleto.

Uso:  python3 .github/scripts/verificar_beneficiario_final.py [ruta/a/index.html]
"""
import os
import re
import sys
from datetime import date, timedelta
from html.parser import HTMLParser
from pathlib import Path

INDEX = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2] / "index.html"
ID = "beneficiario-final"

VACIOS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
TEXTUALES = {"p", "h1", "h2", "h3", "h4", "h5", "h6", "li", "blockquote"}

# Contenedores donde el aviso no puede estar (no se ve, o exige un clic).
CONTENEDORES_PROHIBIDOS = {
    "details": "un acordeón (<details>)", "summary": "un acordeón (<summary>)",
    "dialog": "una ventana emergente (<dialog>)", "template": "una plantilla (<template>), que no se muestra",
    "script": "un <script>", "style": "un <style>", "noscript": "un <noscript>", "head": "el <head>",
    "button": "un botón", "select": "un menú desplegable", "iframe": "un <iframe>",
}
CLASES_PROHIBIDAS = re.compile(
    r"(^|[\s_-])(reveal|modal|popup|pop-up|carousel|slider|swiper|accordion|collapse|collapsed|dropdown|tab-pane|toast)([\s_-]|$)",
    re.I,
)
OCULTO_EN_ESTILO = re.compile(
    r"display\s*:\s*none|visibility\s*:\s*hidden|opacity\s*:\s*0(?![.\d])|height\s*:\s*0(?![.\d])|font-size\s*:\s*0(?![.\d])",
    re.I,
)
# Dentro del aviso: nada que no sea texto real ni nada que pida un clic.
ELEMENTOS_PROHIBIDOS_DENTRO = {"img", "picture", "svg", "canvas", "video", "audio", "iframe", "object", "embed",
                               "input", "form", "button", "select", "textarea", "details", "dialog"}

MESES = {"enero": 1, "febrero": 2, "marzo": 3, "abril": 4, "mayo": 5, "junio": 6, "julio": 7,
         "agosto": 8, "septiembre": 9, "setiembre": 9, "octubre": 10, "noviembre": 11, "diciembre": 12}
FECHA = re.compile(r"^Información actualizada al (\d{1,2}) de (" + "|".join(MESES) + r") de (\d{4})\.$")

FRASES_OBLIGATORIAS = ["Decreto Legislativo N.° 1372", "Decreto Supremo N.° 003-2019-EF", "Consejo Directivo", "AUDECO"]
FINAL_DEL_TEXTO = "órgano que encabeza la estructura de gestión de la asociación."
MARCAS_DE_BORRADOR = re.compile(r"\[|\]|DÍA EN QUE|PENDIENTE|\bTODO\b|XXX|lorem", re.I)
DATOS_PROHIBIDOS = [
    (re.compile(r"\b\d{8}\b"), "un número de 8 dígitos (¿DNI?)"),
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"), "un correo electrónico"),
    (re.compile(r"(\+?51)?\s?\b9\d{2}[\s-]?\d{3}[\s-]?\d{3}\b"), "un número de teléfono"),
    (re.compile(r"\b(DNI|domicilio|tel[eé]fono|celular|correo|e-?mail|whatsapp)\b", re.I),
     "una palabra de datos personales (DNI, domicilio, teléfono, correo…)"),
]


def normalizar(texto):
    return re.sub(r"\s+", " ", texto.replace("\xa0", " ")).strip()


class Analizador(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.pila = []            # [etiqueta, atributos, [textos]]
        self.coincidencias = 0    # elementos con id="beneficiario-final"
        self.idx = None           # posición del aviso en la pila mientras está abierto
        self.ancestros = []       # [(etiqueta, atributos)] del aviso, de fuera hacia dentro
        self.elemento = None
        self.hijos = []           # [(etiqueta, texto)] de los elementos de texto del aviso, en orden
        self.dentro = set()       # etiquetas prohibidas halladas dentro del aviso
        self.enlaces_contacto = []
        self.texto = ""

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id") == ID:
            self.coincidencias += 1
            if self.coincidencias == 1:
                self.ancestros = [(t, at) for t, at, _ in self.pila]
                self.elemento = (tag, a)
                self.idx = len(self.pila)
        elif self.idx is not None:
            if tag in ELEMENTOS_PROHIBIDOS_DENTRO:
                self.dentro.add(tag)
            if tag == "a" and re.match(r"(mailto|tel|sms|whatsapp):", a.get("href", ""), re.I):
                self.enlaces_contacto.append(a["href"])
        if tag in VACIOS:
            return
        self.pila.append([tag, a, []])

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        if tag in VACIOS:
            return
        for i in range(len(self.pila) - 1, -1, -1):
            if self.pila[i][0] == tag:
                while len(self.pila) > i:
                    self._cerrar()
                return

    def handle_data(self, data):
        if self.pila:
            self.pila[-1][2].append(data)

    def _cerrar(self):
        tag, _, buf = self.pila.pop()
        texto = "".join(buf)
        if self.pila:
            self.pila[-1][2].append(texto)
        posicion = len(self.pila)
        if self.idx is not None:
            if posicion > self.idx and tag in TEXTUALES:
                self.hijos.append((tag, normalizar(texto)))
            elif posicion == self.idx:
                self.texto = normalizar(texto)
                self.idx = None


def revisar(html):
    p = Analizador()
    p.feed(html)
    p.close()
    errores = []

    if p.coincidencias == 0:
        return [f'No existe ningún elemento con id="{ID}" en la portada. El aviso fue borrado, movido a otra página o quedó dentro de un comentario.']
    if p.coincidencias > 1:
        errores.append(f'Hay {p.coincidencias} elementos con id="{ID}"; debe haber uno solo.')

    # 1. Dónde está: ni escondido ni detrás de un clic.
    for tag, a in p.ancestros + [p.elemento]:
        etiqueta = f"<{tag}>"
        if tag in CONTENEDORES_PROHIBIDOS:
            errores.append(f"El aviso está dentro de {CONTENEDORES_PROHIBIDOS[tag]}; debe verse sin hacer clic.")
        if "hidden" in a:
            errores.append(f"{etiqueta} tiene el atributo hidden; el aviso quedaría oculto.")
        if a.get("aria-hidden", "").lower() == "true":
            errores.append(f'{etiqueta} tiene aria-hidden="true"; el aviso quedaría oculto a los lectores de pantalla.')
        if OCULTO_EN_ESTILO.search(a.get("style", "") or ""):
            errores.append(f"{etiqueta} tiene un estilo que oculta el contenido ({a['style']}).")
        clase = a.get("class", "") or ""
        if CLASES_PROHIBIDAS.search(clase):
            errores.append(f'{etiqueta} usa la clase "{clase}" (animación al desplazarse, ventana, carrusel o acordeón); el aviso debe verse siempre, sin acciones.')

    # 2. Qué contiene: solo texto real y sin datos personales.
    for tag in sorted(p.dentro):
        errores.append(f"El aviso contiene <{tag}>; debe ser solo texto real (sin imágenes, botones ni elementos interactivos).")
    for href in p.enlaces_contacto:
        errores.append(f"El aviso contiene un enlace de contacto ({href}); no debe incluir correos ni teléfonos.")

    if not any(t in {"h1", "h2", "h3", "h4", "h5", "h6"} and x.lower() == "beneficiario final" for t, x in p.hijos):
        errores.append('Falta el título «Beneficiario final» como encabezado (h2–h4) dentro del bloque.')

    parrafos = [x for t, x in p.hijos if t == "p"]
    if not parrafos:
        errores.append("El aviso no tiene párrafos de texto.")
        return errores
    *cuerpo, ultima = parrafos
    if len(" ".join(cuerpo)) < 800:
        errores.append("El texto del aviso está incompleto (menos de 800 caracteres antes de la línea de fecha).")
    for frase in FRASES_OBLIGATORIAS:
        if frase not in p.texto:
            errores.append(f"Falta en el aviso: «{frase}».")
    if not cuerpo[-1].endswith(FINAL_DEL_TEXTO):
        errores.append(f"El último párrafo debe terminar en «…{FINAL_DEL_TEXTO}». El aviso no lleva nombres ni otros datos de los directivos.")

    # 3. Última línea: fecha en letras, real y no futura.
    m = FECHA.match(ultima)
    if not m:
        errores.append(f"La última línea debe ser «Información actualizada al D de mes de AAAA.»; ahora dice: «{ultima}».")
    else:
        try:
            fecha = date(int(m.group(3)), MESES[m.group(2)], int(m.group(1)))
            if fecha > date.today() + timedelta(days=1):
                errores.append(f"La fecha del aviso ({fecha.isoformat()}) está en el futuro.")
        except ValueError:
            errores.append(f"La fecha del aviso no existe en el calendario: «{ultima}».")

    # 4. Sin borradores ni datos personales.
    if MARCAS_DE_BORRADOR.search(p.texto):
        errores.append("El aviso contiene marcas de borrador (corchetes, «PENDIENTE», «TODO», «DÍA EN QUE…»).")
    for patron, descripcion in DATOS_PROHIBIDOS:
        hallado = patron.search(p.texto)
        if hallado:
            errores.append(f"El aviso contiene {descripcion}: «{hallado.group(0)}». El aviso no lleva datos personales.")
    return errores


def main():
    try:
        html = INDEX.read_text(encoding="utf-8")
    except OSError as e:
        print(f"No se pudo leer {INDEX}: {e}")
        return 1
    errores = revisar(html)
    if errores:
        print(f"✗ El aviso del beneficiario final NO cumple en {INDEX.name}:")
        for e in errores:
            print(f"  - {e}")
            if os.environ.get("GITHUB_ACTIONS"):
                print(f"::error file={INDEX.name},title=Aviso del beneficiario final::{e}")
        print("\nVer .github/REGISTRO-BENEFICIARIO-FINAL.md (qué es el aviso y cómo se actualiza).")
        return 1
    print(f"✓ El aviso del beneficiario final está en {INDEX.name} y cumple (ubicación, texto, fecha y datos).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
