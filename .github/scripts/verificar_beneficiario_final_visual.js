// Comprobación visual del aviso permanente del beneficiario final.
//
// Abre la portada en un navegador real (Chromium), en computadora y en celular, y confirma que el
// aviso se ve al cargar la página, sin hacer clic ni desplazarse, que el texto es seleccionable y
// legible, que nada lo tapa y que el ancla #beneficiario-final lleva directo a él.
// Complementa a verificar_beneficiario_final.py, que revisa el HTML.
//
// Uso:  node .github/scripts/verificar_beneficiario_final_visual.js
// Requiere el paquete «playwright» con Chromium instalado. Variable opcional RAIZ_SITIO: carpeta del sitio.

const http = require('http');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const RAIZ = path.resolve(process.env.RAIZ_SITIO || path.join(__dirname, '..', '..'));
const ID = 'beneficiario-final';
const TIPOS = {
  '.html': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8', '.js': 'text/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8', '.png': 'image/png', '.jpg': 'image/jpeg', '.ico': 'image/x-icon',
  '.svg': 'image/svg+xml', '.pdf': 'application/pdf',
};
const CASOS = [
  { nombre: 'computadora', contexto: { viewport: { width: 1366, height: 800 } } },
  { nombre: 'celular', contexto: { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 2 } },
];

function servir() {
  return new Promise((resolver) => {
    const servidor = http.createServer((req, resp) => {
      let ruta = decodeURIComponent(new URL(req.url, 'http://local').pathname);
      if (ruta.endsWith('/')) ruta += 'index.html';
      const archivo = path.join(RAIZ, path.normalize(ruta));
      if (!archivo.startsWith(RAIZ)) { resp.writeHead(403).end(); return; }
      fs.readFile(archivo, (error, datos) => {
        if (error) { resp.writeHead(404).end('no encontrado'); return; }
        resp.writeHead(200, { 'Content-Type': TIPOS[path.extname(archivo)] || 'application/octet-stream' }).end(datos);
      });
    });
    servidor.listen(0, '127.0.0.1', () => resolver(servidor));
  });
}

// Se ejecuta dentro de la página: reúne los datos; las decisiones se toman fuera para dar mensajes claros.
function medirAviso(id) {
  const el = document.getElementById(id);
  if (!el) return { existe: false };

  // Contraste del texto contra su fondo (WCAG). Devuelve null si el fondo es una imagen o un degradado.
  const leer = (c) => {
    const m = String(c).match(/rgba?\(([^)]+)\)/);
    if (!m) return null;
    const v = m[1].split(/[,\s/]+/).filter(Boolean).map(Number);
    return [v[0], v[1], v[2], v.length > 3 ? v[3] : 1];
  };
  const luz = ([r, g, b]) => {
    const f = (x) => { x /= 255; return x <= 0.03928 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4); };
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b);
  };
  const contrasteDe = (nodo) => {
    let fondo = [255, 255, 255];
    for (let n = nodo; n && n.nodeType === 1; n = n.parentElement) {
      const cs = getComputedStyle(n);
      if (cs.backgroundImage !== 'none') return null;
      const c = leer(cs.backgroundColor);
      if (c && c[3] > 0.5) { fondo = c.slice(0, 3); break; }
    }
    const t = leer(getComputedStyle(nodo).color);
    if (!t) return null;
    const mezcla = [0, 1, 2].map((i) => t[3] * t[i] + (1 - t[3]) * fondo[i]);
    const [a, b] = [luz(mezcla), luz(fondo)].sort((x, y) => y - x);
    return (a + 0.05) / (b + 0.05);
  };

  let opacidad = 1;
  let ocultoPor = null;
  for (let n = el; n && n.nodeType === 1; n = n.parentElement) {
    const cs = getComputedStyle(n);
    opacidad *= parseFloat(cs.opacity);
    if (!ocultoPor && (cs.display === 'none' || cs.visibility === 'hidden' || cs.visibility === 'collapse')) {
      ocultoPor = `${n.tagName.toLowerCase()}${n.className ? '.' + String(n.className).trim().split(/\s+/).join('.') : ''}`;
    }
  }
  const r = el.getBoundingClientRect();
  const parrafo = el.querySelector('p');
  const seleccionables = [el, ...el.querySelectorAll('h1,h2,h3,h4,p')].every((n) => getComputedStyle(n).userSelect !== 'none');
  return {
    existe: true,
    visible: typeof el.checkVisibility === 'function' ? el.checkVisibility({ checkOpacity: true, checkVisibilityCSS: true }) : true,
    opacidad,
    ocultoPor,
    ancho: r.width,
    alto: r.height,
    izquierda: r.left,
    derecha: r.right,
    contraste: parrafo ? contrasteDe(parrafo) : null,
    anchoVentana: window.innerWidth,
    texto: el.innerText || '',
    tamanoLetra: parrafo ? parseFloat(getComputedStyle(parrafo).fontSize) : 0,
    seleccionable: seleccionables,
    elementosNoTexto: el.querySelectorAll('img,picture,svg,canvas,video,iframe,button,input').length,
    desborde: document.documentElement.scrollWidth - document.documentElement.clientWidth,
  };
}

// Tras entrar por el ancla: el aviso queda a la vista y nada lo tapa.
function medirAncla(id) {
  const el = document.getElementById(id);
  if (!el) return { existe: false };
  const p = el.querySelector('p');
  const r = p.getBoundingClientRect();
  const x = Math.min(window.innerWidth - 5, r.left + Math.min(r.width / 2, 200));
  const y = r.top + 10;
  const tapa = document.elementFromPoint(x, y);
  return {
    existe: true,
    arriba: r.top,
    altoVentana: window.innerHeight,
    sinPunto: !tapa,
    tapadoPor: tapa && !el.contains(tapa)
      ? `${tapa.tagName.toLowerCase()}${tapa.className ? '.' + String(tapa.className).trim().split(/\s+/).join('.') : ''}`
      : null,
  };
}

async function revisarCaso(navegador, base, caso) {
  const fallos = [];
  const contexto = await navegador.newContext({ ...caso.contexto, reducedMotion: 'no-preference' });
  // Resultado repetible: solo se carga el sitio propio (sin fuentes, imágenes ni redes externas).
  await contexto.route((url) => url.origin !== base, (ruta) => ruta.abort());
  const pagina = await contexto.newPage();

  await pagina.goto(`${base}/index.html`, { waitUntil: 'load' });
  await pagina.waitForTimeout(1500); // deja terminar las animaciones de entrada
  const m = await pagina.evaluate(medirAviso, ID);

  if (!m.existe) {
    fallos.push(`no existe el elemento #${ID} en la portada.`);
  } else {
    if (m.ocultoPor) fallos.push(`está oculto por CSS (${m.ocultoPor} con display:none o visibility:hidden).`);
    if (!m.visible) fallos.push('el navegador lo considera no visible (oculto, sin opacidad o dentro de algo cerrado).');
    if (m.opacidad < 0.99) fallos.push(`aparece solo con una animación o al desplazarse (opacidad ${m.opacidad.toFixed(2)} al cargar); debe verse sin hacer nada.`);
    if (m.ancho < m.anchoVentana * 0.6 || m.alto < 100) fallos.push(`su tamaño es demasiado pequeño (${Math.round(m.ancho)}×${Math.round(m.alto)} px).`);
    if (m.izquierda < -2 || m.derecha > m.anchoVentana + 2) fallos.push(`queda fuera de la pantalla (de ${Math.round(m.izquierda)} a ${Math.round(m.derecha)} px; la ventana mide ${m.anchoVentana} px).`);
    if (m.contraste !== null && m.contraste < 3) fallos.push(`el texto casi no se distingue del fondo (contraste ${m.contraste.toFixed(1)}:1; mínimo 3:1).`);
    if (m.texto.length < 900) fallos.push(`el texto visible es muy corto (${m.texto.length} caracteres); no es el aviso completo.`);
    if (!/Información actualizada al/.test(m.texto)) fallos.push('no se ve la línea «Información actualizada al…».');
    if (!m.seleccionable) fallos.push('el texto no se puede seleccionar (user-select:none).');
    if (m.tamanoLetra < 14) fallos.push(`la letra es demasiado pequeña (${m.tamanoLetra}px; mínimo 14px).`);
    if (m.elementosNoTexto > 0) fallos.push('contiene imágenes, botones u otros elementos que no son texto.');
    if (m.desborde > 1) fallos.push(`la página se desborda ${m.desborde}px en horizontal y obliga a deslizar de lado.`);
  }

  // Entrada directa por el ancla: https://audeco.org.pe/#beneficiario-final
  await pagina.goto(`${base}/index.html#${ID}`, { waitUntil: 'load' });
  await pagina.waitForTimeout(2000); // desplazamiento suave
  const a = await pagina.evaluate(medirAncla, ID);
  if (a.existe) {
    if (a.arriba < 0 || a.arriba > a.altoVentana - 40) fallos.push(`el ancla #${ID} no deja el aviso a la vista (queda a ${Math.round(a.arriba)}px del borde superior).`);
    if (a.sinPunto) fallos.push('el texto del aviso no está dentro del área visible al entrar por el ancla.');
    if (a.tapadoPor) fallos.push(`algo tapa el aviso al entrar por el ancla (${a.tapadoPor}).`);
  }

  await contexto.close();
  return fallos;
}

(async () => {
  const servidor = await servir();
  const base = `http://127.0.0.1:${servidor.address().port}`;
  const navegador = await chromium.launch();
  let hayFallos = false;
  try {
    for (const caso of CASOS) {
      const fallos = await revisarCaso(navegador, base, caso);
      if (fallos.length) {
        hayFallos = true;
        console.log(`✗ Aviso del beneficiario final en ${caso.nombre}:`);
        for (const f of fallos) {
          console.log(`  - ${f}`);
          if (process.env.GITHUB_ACTIONS) console.log(`::error title=Aviso del beneficiario final (${caso.nombre})::${f}`);
        }
      } else {
        console.log(`✓ Aviso del beneficiario final visible y legible en ${caso.nombre}.`);
      }
    }
  } finally {
    await navegador.close();
    servidor.close();
  }
  if (hayFallos) console.log('\nVer .github/REGISTRO-BENEFICIARIO-FINAL.md (qué es el aviso y cómo se actualiza).');
  process.exit(hayFallos ? 1 : 0);
})().catch((error) => {
  console.error('No se pudo completar la comprobación visual:', error);
  process.exit(2);
});
