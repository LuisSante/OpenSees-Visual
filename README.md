# OpenSees Visual

Análisis y visualización interactiva de pórticos de concreto sobre suelo, en 2D y en 3D (prototipo), usando un **OpenSees compilado localmente** como motor de cálculo.

- **Backend:** FastAPI, arquitectura hexagonal (dominio puro → puerto `StructuralSolver` → adaptador OpenSees).
- **Frontend:** SvelteKit 2 + Svelte 5 (runes) + D3 + Threlte (Three.js) + Tailwind CSS 4 + shadcn-svelte, SPA estática con tipos generados desde el OpenAPI.

## Inicio rápido

```bash
make install   # backend con uv (crea backend/.venv) + frontend con pnpm
make dev       # API en :8000 + interfaz en http://localhost:5173
make test      # pytest + vitest
make types     # regenera los tipos TypeScript si cambian los esquemas del backend
```

Requisitos: [uv](https://docs.astral.sh/uv/) (gestiona Python 3.12 y las dependencias del backend,
fijadas en `backend/uv.lock`); Node ≥ 22 con pnpm; el módulo `opensees` en `~/opensees-install/bin` (configurable con `OSV_OPENSEES_DIR`).

## Estándar de código

Antes de cada commit, el hook `.githooks/pre-commit` revisa **solo los archivos preparados**:

| Parte | Linter | Formato |
|---|---|---|
| backend (`*.py`) | `ruff check` (pycodestyle, pyflakes, isort, bugbear, pyupgrade, simplify, pep8-naming) | `ruff format` |
| frontend (`*.ts`, `*.svelte`, `*.css`…) | ESLint 9 (JS + TypeScript + Svelte) | Prettier + plugins de Svelte y Tailwind (ordena clases) |

Si falla, el commit se detiene. Corrige con `make format` y vuelve a hacer `git add`.

```bash
make hooks    # activa el hook (make install ya lo hace)
make lint     # verifica todo el repo sin modificar (incluye svelte-check)
make format   # corrige formato y lo que el linter puede arreglar solo
git commit --no-verify   # saltar la revisión, solo en casos excepcionales
```

ESLint está fijado en 9.x porque la 10 requiere Node ≥ 22.18.

Comandos útiles del backend con uv:

```bash
cd backend
uv sync                      # crea/actualiza .venv según uv.lock
uv add <paquete>             # nueva dependencia (actualiza pyproject.toml y uv.lock)
uv add --dev <paquete>       # dependencia de desarrollo
uv run pytest                # tests
uv run uvicorn opensees_visual.main:app --reload
```

## Arquitectura

```
backend/src/opensees_visual/
├── domain/          Python puro: modelo, constructor de pórticos, cargas, suelo, posproceso, verificaciones
├── solver/          ports.py (interfaz abstracta) + opensees/ (único lugar que importa `opensees`)
├── records/         registros sísmicos (repositorio abstracto + archivos)
├── services/        caso de uso AnalysisService + mapeadores DTO ⇄ dominio
├── schemas/         contrato HTTP (Pydantic) → OpenAPI
└── api/v1/          rutas delgadas, inyección de dependencias, manejo de errores

frontend/src/lib/
├── api/             cliente HTTP + tipos generados (schema.d.ts)
├── domain/          mecánica de vigas, campos de desplazamiento, geometría (puro, testeado)
├── state/           estado global con runes (edificio, análisis, visor)
├── viz/             capas D3 puras: terreno, zapatas, pórtico, deformada, diagramas, cargas…
└── components/      Svelte: layout, formularios, visor, sismo, UI
```

### Estilos

Tailwind 4 sin archivo de configuración: el tema vive en `frontend/src/app.css` (`@theme`).

- **Colores:** `bg-paper`, `bg-surface`, `bg-sunken`, `text-ink`, `text-ink-muted`, `text-ink-faint`,
  `border-rule`, `border-rule-strong` y los de datos `blue`, `teal`, `amber`, `red`, `mauve` (con `-soft`).
- **Utilidades propias:** `panel`, `eyebrow` (título en versalitas), `field-box`, `chip`, `no-spin`.
- **Fuentes:** `font-sans` (Avenir Next) y `font-mono` (JetBrains Mono, para cifras).
- **D3** usa los mismos tokens: `lib/viz/style.ts` referencia `var(--color-…)` y las capas aplican color
  con `.style()`. Cambiar un color en `@theme` cambia también el dibujo.
- `lib/viz/` está excluido del escaneo de Tailwind (`@source not`), porque sus clases SVG
  (`row`, `trace`…) podrían coincidir con utilidades.

### Componentes (shadcn-svelte)

`frontend/src/lib/components/ui/` contiene las primitivas de [shadcn-svelte](https://www.shadcn-svelte.com)
(estilo *vega*, sobre bits-ui). Son código propio del proyecto: se pueden modificar. La Card, por ejemplo,
usa borde fino en lugar de sombra.

- Los nombres semánticos de shadcn (`primary`, `border`, `ring`, `muted`…) apuntan a la paleta HopViz
  en el bloque `:root` de `app.css`.
- Para agregar más: `pnpm dlx shadcn-svelte@latest add <componente>` y luego `make format`.
- Están en uso: accordion, alert, badge, button, button-group, card, checkbox, field, input, input-group,
  kbd, label, radio-group, select, separator, skeleton, slider, spinner, switch, table, toggle-group y tooltip.

Los componentes de la app (`form/`, `layout/`, `viewer/`, `seismic/`) se construyen sobre esas primitivas.

Reglas de dependencia: `api → services → domain ← solver`. El dominio no importa nada de fuera;
el frontend dibuja solo a través de `viz/`, que no conoce a Svelte.

## Prototipo 3D (`/3d`)

Pórtico espacial con ejes en X e Y. Se cambia entre 2D y 3D con el selector de la barra lateral.

- **Modelo:**
  - 6 grados de libertad por nudo.
  - Losas como `rigidDiaphragm`, con la masa del piso en su centro de masa.
  - Seis resortes de suelo por zapata.
  - La carga de losa (kPa) se reparte mitad a las vigas X y mitad a las vigas Y.
- **Torsión:** la *excentricidad de masa* desplaza el centro de masa en X. Con carga lateral en Y, el
  edificio gira. Se informa Δmáx/Δprom de la E.030 (irregular si > 1.3, extrema si > 1.5) y la
  participación de masa de cada modo en X, Y y giro.
- **Visor:**
  - Threlte, con barras instanciadas que tienen su sección real.
  - Losas, zapatas coloreadas por presión, deformada estática y modos animados.
  - Tooltip con los esfuerzos de cada barra.
- **Paridad con el 2D** (`tests/integration/test_frame3d_solver.py`): dos pórticos de 3 vanos dan el
  mismo periodo en X que el pórtico plano, y el desplazamiento difiere menos de 1 %, porque el
  diafragma elimina el acortamiento de las vigas.
- **Sismo en el tiempo:** el registro se aplica en la base en X o en Y (Newmark lineal, Rayleigh en los
  modos 1 y 2). Se guarda el movimiento de cada losa (ux, uy, rz) y el visor reconstruye cada nudo como
  cuerpo rígido. Con excentricidad de masa se ve el giro del edificio; el gráfico muestra la
  aceleración del suelo, el desplazamiento y el giro del techo.
- **Pendiente:** registros con dos componentes simultáneas y cortes 2D enlazados.

## Normas peruanas (RNE)

| Norma | Qué se aplica | Dónde |
|---|---|---|
| **E.030** Diseño Sismorresistente (2018) | Z (Tabla 1), S·TP·TL por perfil S0–S3 (Tablas 3 y 4), U por categoría (Tabla 5), R0 por sistema (Tabla 7), C (art. 14), V = ZUCS/R·P con C/R ≥ 0.11, Fi con exponente k (art. 28), peso P = CM + 25/50 % CV (art. 26), derivas inelásticas 0.75R/0.85R ≤ 0.007 (art. 31, Tabla 11), irregularidad de rigidez Ki = Vi/Δi < 0.70 K(i+1) o < 0.80 del promedio de los 3 superiores con Ia (Tabla 8), irregularidad torsional Δmáx/Δprom > 1.3/1.5 con Ip (Tabla 9), R = R0·Ia·Ip, excentricidad accidental 5 % (art. 28.5, en 3D), periodo empírico hn/CT y aplicabilidad del método estático (art. 28.1) | `domain/norms/e030.py` |
| **E.030** art. 29 | Análisis modal espectral: Sa = ZUCS/R·g, CQC con ξ = 5 %, modos hasta ≥ 90 % de masa, V dinámico ≥ 80 % (regular) o 90 % (irregular) del estático, con factor de escala para las fuerzas | `domain/norms/modal_spectral.py` |
| **E.030** art. 30 | El registro sísmico se escala para que su espectro no quede por debajo del espectro elástico (R = 1) entre 0.2·T1 y 1.5·T1 | `domain/norms/spectrum.py` |
| **E.020** Cargas | Sobrecarga por uso (Tabla 1); viento V_h = V·(h/10)^0.22, V ≥ 75 km/h, p = 0.005·C·V_h² con C = 0.8 + 0.6 | `domain/norms/e020.py` |
| **E.050** Suelos | Los suelos del catálogo se clasifican S0–S3 por Vs; la q adm es referencial (la norma exige un estudio de suelos) | `domain/soil/catalog.py` |

El periodo T de la E.030 sale del análisis modal: en 3D es el del modo con más masa participante en la
dirección de análisis. Si se detecta una irregularidad, se repite el análisis con R = R0·Ia·Ip. La deriva
que se verifica es la del análisis modal espectral (en 3D, la mayor entre esta y la del estático con
excentricidad accidental, porque el espectral no incluye la torsión accidental).

**Fuera de alcance por ahora:**

- **E.060 (concreto armado):** el diseño por resistencia con combinaciones 1.4CM + 1.7CV y
  1.25(CM + CV) ± S necesita el acero de refuerzo. La "utilización" sigue siendo σ/(0.45 f'c), una
  verificación simplificada.
- **Otras irregularidades:** solo se evalúan la de rigidez (piso blando) y la torsional; las demás de
  las Tablas 8 y 9 no aplican a pórticos regulares de vanos iguales.
- **Registros (art. 30):** la norma pide al menos 3 pares; solo hay uno, de una sola componente.

## Tesis (`Tesis/`)

Tesis de pregrado (UNSA, Ingeniería Civil) sobre la plataforma, en LaTeX con abnTeX2. Las tablas y
gráficos del capítulo de resultados se generan desde `Tesis/data/*.csv`, que produce el estudio
paramétrico reproducible:

```bash
cd backend && uv run python ../Tesis/scripts/estudio_parametrico.py   # regenera Tesis/data/*.csv
cd ../Tesis && latexmk -pdf main.tex                                   # compila main.pdf
```

## API

| Método | Ruta | Descripción |
|---|---|---|
| POST | `/api/v1/analyses` | Analiza un edificio (estático, modal, sismo en el tiempo y verificaciones) |
| POST | `/api/v1/analyses3d` | Prototipo 3D: estático, modal y sismo en el tiempo del pórtico espacial, con torsión |
| GET | `/api/v1/catalog` | Suelos, exposiciones al viento y registros disponibles |
| GET | `/api/v1/health` | Estado y versión de OpenSees |

Documentación interactiva: http://localhost:8000/docs

## Limitaciones

Modelo elástico lineal; asentamientos elásticos (sin consolidación); utilización = σ/(0.45 f'c) como
verificación simplificada, no un diseño según la E.060. El sismo en el tiempo es elástico (R = 1). `legacy/` contiene el piloto original.
