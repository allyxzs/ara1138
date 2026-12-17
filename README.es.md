<p align="center"><img src="assets/demo.gif" alt="ARA 1138 demo" width="720"></p>

<p align="center"><img src="assets/logo.svg" alt="ARA 1138 logo" width="120"></p>

# ARA 1138 — Apoyo de Visión

**Apoyo práctico para ver mejor en casa — en texto grande, amarillo sobre negro de alto contraste, solo en su máquina.**

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

![CI](https://github.com/allyxzs/ara1138/actions/workflows/ci.yml/badge.svg)

## Qué hace

ARA 1138 · Apoyo de Visión (Vision Support) convierte un perfil breve — sus necesidades (baja visión, deslumbramiento, contraste, lectura, visión nocturna, campo visual), las tareas difíciles (lectura, medicamentos, cocinar, escaleras, pantalla, compras, documentos), la iluminación del hogar, el tamaño de texto actual y un par de colores texto/fondo — en un **plan práctico priorizado**: iluminación, ampliación, contraste, ajustes de pantalla, ayudas de lectura, seguridad en casa y preparación para la consulta. Calcula la **relación de contraste WCAG** real (luminancia relativa) con veredicto AA/AAA, tamaño de letra grande recomendado, porcentaje de zoom de pantalla e iluminación objetivo en lux.

- Interfaz accesible por diseño: amarillo sobre negro (19,56:1), texto muy grande con control de tamaño guardado (100–200%), botones y casillas grandes, foco visible
- Matemáticas de contraste WCAG 2.x reales: negro/blanco = 21,00:1, gris #777 sobre blanco = 4,48:1 (no pasa AA para texto normal)
- Plan priorizado con acciones concretas (lámpara de tarea, cinta de contraste, etiquetas táctiles de medicamentos, pasamanos, rehabilitación de baja visión…)
- Interfaz trilingüe EN (predeterminado) / PT / ES con preferencia guardada; la CLI también acepta `--lang en|pt|es`
- CLI + API JSON local, demo offline determinística

## Interfaz

![ARA 1138](assets/print.png)

## Gráfico generado por el propio código

![chart](assets/grafico.svg)

## Ejecutar localmente

Sin dependencias externas. Solo la biblioteca estándar de Python 3.

```bash
./bin/ara1138 demo
./bin/ara1138 demo --lang pt
./bin/ara1138 plan exemplo/perfil.json
./bin/ara1138 grafico assets/grafico.svg
./bin/ara1138 serve   # http://127.0.0.1:11380
make check
```

## Demo determinística

```text
ARA 1138 — Vision Support (demo, 2026-12-17)
Contrast: #777777 on #FFFFFF = 4.48:1 (AA-large-only) · yellow on black = 19.56:1
recommended text: 28 pt (now 12 pt) · screen zoom: 233% · target lighting: 750 lux
Practical plan:
 1. [Contrast] Fix the failing colour pair: darken the text or lighten the background (or use yellow on black) until it passes WCAG AA, ideally AAA.
 2. [Home safety] Relabel medication in large print with tactile marks (raised dots/bands), keep one fixed place per medicine, and never rely on colour alone.
 3. [Magnification] Use large print at or above the recommended size for labels, lists and letters; reprint key documents bigger instead of squinting.
... (16 prioritized actions in total)
```

## Entrada de ejemplo

Vea [`exemplo/perfil.json`](exemplo/perfil.json) — datos ficticios y fijos (fecha de referencia 2026-12-17), totalmente offline. Edite necesidades, tareas, iluminación, `currentFontPt`, `foreground` y `background` y ejecute `./bin/ara1138 plan exemplo/perfil.json`.

## API local

| Method | Route | Description |
|---|---|---|
| GET | `/api/health` | `{"ok":true,"agente":"ara1138","porta":11380}` |
| GET | `/api/demo` | plan de la demo determinística |
| POST | `/api/plan` | plan para un perfil JSON (`needs`, `tasks`, `lighting`, `currentFontPt`, `foreground`, `background`, `lang` opcional) |

## Pruebas

```bash
make test
make check   # tests + chart byte-for-byte diff + demo + example
```

## Privacidad

Funciona solo en `127.0.0.1:11380`, offline, sin telemetría, sin CDN y sin nube. Su perfil nunca sale de su máquina; solo las preferencias de idioma y tamaño de texto se guardan en `localStorage`.

## Límites honestos

Esto es **apoyo práctico solamente** — **no** sustituye a un oftalmólogo, optometrista ni profesional de baja visión, y no diagnostica nada. **La pérdida súbita de visión, destellos, una cortina sobre la visión o dolor ocular son urgencias: busque atención inmediata.** Las relaciones de contraste siguen WCAG 2.x para texto; las sugerencias de iluminación y tamaño de texto son puntos de partida para ajustar con un profesional.

## Licencia

MIT © 2026 allyxzs. See [LICENSE](LICENSE).
