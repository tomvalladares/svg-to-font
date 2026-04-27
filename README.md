# Icon Font Pipeline

Pipeline genérico para construir un icon font a partir de cualquier conjunto de SVGs,
con alineación tipográfica opcional a una fuente de texto de referencia.

Dado un directorio de SVGs y (opcionalmente) una fuente de texto, produce:

- `dist/<nombre>.ttf / .woff / .woff2` — el icon font listo para producción
- `dist/<nombre>.css` — clases CSS listas para usar
- `dist/<nombre>.html` — preview interactivo con guías tipográficas

---

## Requisitos

```bash
node --version   # >= 18
python3 --version

pip3 install fonttools brotli
npm install
```

---

## Estructura del proyecto

```
font-config.json       ← generado por setup; editable manualmente
unicode-map.json       ← creado/actualizado en cada build automáticamente

input/
  svgs/                ← tus SVGs van aquí (configurable en font-config.json)

scripts/
  1-extract-metrics.py ← lee métricas de la fuente de referencia
  2-build.js           ← orquesta el build (unicode-map + fantasticon)
  patch-metrics.py     ← aplica métricas al TTF generado
  optimize.py          ← optimiza TTF, woff, woff2
  type-guides.js       ← utilidad de guías tipográficas (sin cambios)

templates/
  preview.hbs          ← template del HTML de preview

export-svgs.js         ← utilidad: extrae SVGs de un TTF existente
rename-svgs.js         ← utilidad: renombra SVGs en lote

dist/                  ← output del build (en .gitignore)
```

---

## Uso rápido

### 1. Poner los SVGs

Copia tus SVGs a `input/svgs/`. El nombre del archivo (sin extensión) se convierte
en el nombre del ícono y en la clase CSS resultante.

```
input/svgs/
  arrow-right.svg
  close.svg
  menu.svg
```

### 2. Setup (primera vez, o cuando cambia la fuente de referencia)

```bash
npm run setup fonts/mi-fuente.woff2
```

Opciones adicionales:

```bash
npm run setup -- fonts/mi-fuente.woff2 --name my-icons --svgs ./input/svgs --output-dir ./dist
```

Esto lee las métricas verticales de la fuente y crea `font-config.json`.

Si no tienes fuente de referencia, salta este paso y usa `build:bare`.

### 3. Build

```bash
npm run build        # con alineación tipográfica (requiere font-config.json)
npm run build:bare   # sin fuente de referencia — fantasticon defaults + optimización
```

Los archivos generados quedan en `dist/`.

---

## Comandos

| Comando | Cuándo usarlo |
|---|---|
| `npm run setup fonts/mi-fuente.woff2` | Primera vez, o cuando cambia la fuente de referencia |
| `npm run build` | Flujo normal — con alineación tipográfica |
| `npm run build:bare` | Sin fuente de referencia |

---

## font-config.json

Generado por `setup`. Puedes editar cualquier campo manualmente.
Volver a correr `setup` actualiza solo los bloques `metrics` y `fantasticon`,
conservando los demás cambios.

```json
{
  "icon_font_name": "my-icons",
  "input_svgs_dir": "./input/svgs",
  "output_dir": "./dist",
  "source_font": "fonts/mi-fuente.woff2",
  "metrics": {
    "unitsPerEm": 1000,
    "typoAscender": 940,
    "typoDescender": -260,
    "typoLineGap": 0,
    "winAscent": 1000,
    "winDescent": 390,
    "capHeight": 700,
    "xHeight": 500,
    "hheaAscender": 940,
    "hheaDescender": -260,
    "hheaLineGap": 0
  },
  "fantasticon": {
    "fontHeight": 1000,
    "descent": 60
  }
}
```

---

## unicode-map.json

Mapeo entre nombre de ícono y codepoint Unicode (rango de uso privado, desde `U+E000`).

- Si no existe al correr build, se crea automáticamente asignando codepoints secuenciales.
- Si ya existe, solo se añaden los íconos nuevos. Los existentes nunca cambian de codepoint.
- Puedes asignar codepoints manualmente editando el archivo; las entradas vacías (`""`) se
  auto-completan en el siguiente build.

```json
{
  "arrow-right": "e000",
  "close":       "e001",
  "menu":        "e002"
}
```

Commitear este archivo garantiza codepoints estables entre builds.

---

## Preview HTML

Abre `dist/<nombre>.html` en el navegador después del build.

- **Grilla de íconos** con el ícono alineado junto a texto de prueba
- **Guías tipográficas** — baseline (azul), ½ x-height (verde), ½ cap-height (naranja)
- **Controles** — texto de prueba, tamaño de texto, tamaño de ícono, peso tipográfico
- **Click en una card** copia la clase CSS al portapapeles (`icon-<nombre>`)

Las guías usan las métricas de `font-config.json` si están disponibles. Si no,
hacen fallback a `canvas.measureText()` con la fuente del sistema.

---

## Alineación tipográfica — cómo funciona

El objetivo es que los íconos compartan la misma línea base, cap-height y x-height
que la fuente de texto con la que se usan, sin ajustes CSS.

El pipeline tiene tres pasos:

1. **`setup`** — extrae las métricas verticales de la fuente de referencia y las guarda en
   `font-config.json`. Calcula `fontHeight` y `descent` para que fantasticon use el mismo
   espacio de ascendentes que la fuente de referencia.

2. **`patch-metrics.py`** — después de que fantasticon genera el TTF, sobrescribe las tablas
   `OS/2` y `hhea` con los valores exactos de la fuente de referencia. También activa el bit
   `USE_TYPO_METRICS` (`fsSelection` bit 7), que le dice al navegador que use las métricas
   Typo (y no Win) para calcular el line-height.

3. **`optimize.py`** — elimina la tabla `GSUB` (innecesaria en icon fonts), quita los hints
   (ahorra ~30% del peso) y re-exporta woff y woff2 finales.

---

## Uso en CSS

```css
@font-face {
  font-family: 'my-icons';
  src: url('my-icons.woff2') format('woff2'),
       url('my-icons.woff') format('woff');
  font-weight: normal;
  font-style: normal;
}

.icon {
  font-family: 'my-icons';
  font-style: normal;
  font-weight: normal;
  -webkit-font-smoothing: antialiased;
}
```

Las clases generadas en el CSS del build tienen el formato `icon-<nombre>`:

```html
<span class="icon icon-arrow-right"></span>
<span class="icon icon-close"></span>
```

---

## Utilidades incluidas

### export-svgs.js

Extrae los glifos de un TTF existente como SVGs individuales.
Útil para migrar desde un icon font ya compilado.

```bash
node export-svgs.js fonts/mi-icon-font.ttf
# → output/svgs/*.svg
```

### rename-svgs.js

Renombra SVGs en lote según un mapa de nombres.

```bash
node rename-svgs.js
```

Edita el mapa dentro del archivo antes de correrlo.

---

## .gitignore

El `.gitignore` incluye por defecto:

```
node_modules/
dist/
input/svgs/
```

Si la fuente de referencia es propietaria, descomentar en `.gitignore`:

```
# font-config.json
# fonts/
# reference/
```

`unicode-map.json` **sí debe commitearse** para mantener codepoints estables.
