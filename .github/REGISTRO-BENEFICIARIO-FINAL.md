# Registro del aviso del beneficiario final

Cada publicación o cambio del aviso se anota en la tabla de abajo. El historial de commits dice qué se cambió y cuándo; este registro agrega el motivo y el documento que lo respalda.

> El repositorio es público. Anotar solo fechas, cargos y el nombre o número de cada documento. No copiar el contenido de actas ni incluir DNI, domicilios, teléfonos o correos.

## Base y requisitos

AUDECO declara su beneficiario final ante SUNAT con el criterio del puesto administrativo superior (Consejo Directivo). Quien declara así debe publicar ese hecho en la página de inicio de su portal web, de manera permanente (D. Leg. N.° 1372, art. 6.3 c), segundo párrafo; D.S. N.° 003-2019-EF, art. 7.3, según la fe de erratas del 15/01/2019).

El aviso está en `index.html`, bloque `#beneficiario-final`, dentro de la sección «Transparencia». Enlace directo: <https://audeco.org.pe/#beneficiario-final>.

1. Texto real que se pueda seleccionar, visible en la página de inicio sin hacer clic. No va en ventana emergente, carrusel, noticia que se desplaza, acordeón cerrado ni imagen. No basta un enlace a otra página.
2. Permanente: se conserva en todas las versiones futuras de la web, también si se rediseña la portada.
3. Legible en celular y en computadora, con la misma tipografía del resto de la web.
4. Solo nombres y cargos de los directivos.
5. Última línea: «Información actualizada al D de mes de AAAA.», con la fecha del día en que se publica, en letras y en hora de Lima.

## Verificación automática

El proceso [Verificar aviso del beneficiario final](../../actions/workflows/verificar-beneficiario-final.yml) corre en cada `push` y `pull request`, y a mano con **Actions → Verificar aviso del beneficiario final → Run workflow**. Si un cambio daña el aviso, el proceso termina en rojo (✗) y GitHub suele avisar por correo a quien hizo el cambio, según sus notificaciones. Tiene dos partes:

- **HTML** (`.github/scripts/verificar_beneficiario_final.py`): el elemento `#beneficiario-final` existe una sola vez; no está en un comentario, `<details>`, `<dialog>`, `<template>`, ventana ni carrusel; no está oculto ni usa la animación al desplazarse; no tiene imágenes ni botones; conserva el título, el texto base y la línea de fecha válida en letras; no tiene marcas de borrador, DNI, correos ni teléfonos.
- **Navegador** (`.github/scripts/verificar_beneficiario_final_visual.js`): abre la portada en computadora (1366 px) y en celular (390 px) y comprueba que el aviso se ve al cargar sin hacer nada, que el texto es seleccionable, de al menos 14 px y con contraste suficiente, que no desborda la pantalla, que nada lo tapa y que el ancla `#beneficiario-final` lo deja a la vista.

Si el proceso falla, el mensaje indica qué regla se rompió. Si el cambio es intencional y legítimo (por ejemplo, nuevo texto aprobado por el asesor), se ajustan primero los scripts y se anota aquí el motivo.

Avisa, pero no bloquea: un cambio que falle puede publicarse igual si se fusiona con `main`. Antes de fusionar, confirmar la marca verde (✓) del proceso. Si se exigiera el proceso como condición en `main` (reglas de rama), habría que dejar pasar al proceso que sincroniza Facebook, porque sube sus cambios directamente a `main`.

## Cómo actualizar el aviso (cambio del Consejo Directivo o del texto)

1. Confirmar el cambio con su documento de respaldo (acta o inscripción vigente).
2. En `index.html`, cambiar los nombres y la fecha de la última línea (fecha del día en que se publica, en letras).
3. Hacer el commit con el prefijo «Beneficiario final:». El historial del aviso se consulta con `git log --grep="Beneficiario final"`.
4. Esperar la marca verde del proceso de verificación y publicar.
5. Comprobar en la web en vivo, en celular y en computadora, que el bloque aparece en la portada (si hay caché, limpiarla).
6. Agregar una fila a la tabla de abajo.
7. Avisar al chat del archivo administrativo, porque también cambia la declaración ante SUNAT.
8. El presidente toma dos capturas con la fecha visible (la portada entera y el aviso de cerca) y las envía al chat del archivo administrativo.

## Registro de cambios

| N.° | Fecha de publicación | Cambio | Consejo Directivo publicado | Respaldo (documento) | Autorizó | Commit o PR |
|---|---|---|---|---|---|---|
| 1 | _pendiente_ | Primera publicación del aviso | Renzo Gabriel Nuñez Yanyachy, presidente; Julio Ronald Nuñez Cisneros, secretario de actas; Juan Percy Velazco Peralta, tesorero | _por completar_ | _por completar_ | _por completar_ |
