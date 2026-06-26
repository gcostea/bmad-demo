---
name: 'Fractal CLI'
type: architecture-spine
purpose: build-substrate
altitude: feature
paradigm: 'layered-cli-with-strategy-registry'
scope: 'Full fractal-cli tool — all 10 fractals, CLI surface, ANSI output'
status: final
created: 2026-06-24
updated: 2026-06-24
binds: [FR-1, FR-2, FR-3, FR-4, FR-5, FR-6, FR-7, FR-8, FR-9, FR-10]
sources:
  - _bmad-output/planning-artifacts/prds/prd-backup-demo-2026-06-24/prd.md
companions: []
---

# Architecture Spine — Fractal CLI

## Design Paradigm

**Layered CLI with Strategy Registry.** Four layers, no upward dependencies:

1. **CLI** (`main.py`) — arg parsing, terminal size detection, minimum-size guard, dispatch
2. **Registry** (`registry.py`) — fractal name resolution (fuzzy match → class lookup), `NoMatchError`
3. **Compute** (`fractals/`) — one module per fractal; pure math, no I/O
4. **Output** (`renderer.py`) — grid → ANSI chars + color → stdout; name overlay; TTY detection

```mermaid
graph LR
    CLI["CLI\nmain.py"] --> Registry["Registry\nregistry.py"]
    CLI --> Output["Output\nrenderer.py"]
    Registry --> Compute["Compute\nfractals/"]
    Compute --> Output
```

The **Compute → Output** arrow is data-only (the float grid); no module import crosses it.

## Invariants & Rules

### AD-1 — Fractal protocol: `render(cols, rows) -> Grid`; clamping is the fractal's responsibility

- **Binds:** all `fractals/` modules, `renderer.py`
- **Prevents:** each fractal inventing its own output shape; renderer receiving out-of-range values and producing corrupt color indexes
- **Rule:** Every fractal class implements `render(cols: int, rows: int) -> list[list[float]]`. Grid is row-major (`grid[row][col]`). All values MUST already be clamped to `[0.0, 1.0]` before returning — `render()` owns clamping; no downstream layer may rely on it. `0.0` = set interior / attractor; `1.0` = maximum escape or boundary. No fractal module may perform I/O or import from `renderer`, `registry`, or `main`.

### AD-2 — Dependency direction: leaf modules have no project-internal imports

- **Binds:** `fractals/*`, `renderer.py`
- **Prevents:** circular imports; a fractal accidentally pulling in CLI state or another fractal's constants
- **Rule:** `fractals/*` and `renderer.py` may only import from the Python standard library. `registry.py` may import from `fractals/*` and stdlib only. `main.py` is the sole integrator — the only module permitted to import from all layers.

```mermaid
graph TD
    main --> registry
    main --> renderer
    registry --> fractals["fractals/*"]
    fractals -. "Grid data only" .-> renderer
```

### AD-3 — Output channel discipline

- **Binds:** all modules
- **Prevents:** error messages appearing on stdout (breaking piped use); fractal output on stderr
- **Rule:** stdout receives only fractal render output and `--list` output. stderr receives all warnings and error messages. `sys.exit()` is called only from `main.py`.

### AD-4 — Name resolution: `difflib` in `registry.py`; `NoMatchError` defined and raised there

- **Binds:** `registry.py`, `main.py`, FR-7, FR-8
- **Prevents:** two fuzzy-match implementations with different behaviour; `NoMatchError` creating an illegal upward import if defined in `main.py`
- **Rule:** `registry.py` uses `difflib.get_close_matches(query.lower(), names, n=1, cutoff=0.4)` for Partial match. On equal-score ties, the first match alphabetically wins. `NoMatchError` is defined in `registry.py` and raised there on zero matches. `main.py` imports and catches `NoMatchError` — no other module defines or catches it.

### AD-5 — ANSI output: manual escape codes; `isatty()` check owned by `renderer.py`; `--list` always plain

- **Binds:** `renderer.py`, `main.py`, FR-2, FR-3, FR-5, FR-9
- **Prevents:** `isatty()` logic duplicated across modules; `--list` accidentally emitting color on a TTY
- **Rule:** `renderer.py` owns the single `isatty()` check (`sys.stdout.isatty()`). No other module checks `isatty()`. The result is used internally in `renderer.py` — not passed as a flag. ANSI escape sequences are suppressed when `isatty()` returns `False`; plain ASCII characters are still emitted. `--list` output MUST always be plain text with no ANSI — even when stdout is a TTY. 256-color foreground: `\033[38;5;{n}m`. Reset: `\033[0m`. Name overlay: `\033[1;97m` (bold bright-white).

### AD-6 — Terminal size: `shutil` detection; guard runs before each render; `--list` bypasses guard

- **Binds:** `main.py`, FR-4
- **Prevents:** crashes on headless or tiny terminals; `--list` being blocked by a size constraint it doesn't need
- **Rule:** `shutil.get_terminal_size(fallback=(80, 24))` provides dimensions. The minimum-size guard (`cols >= 40 and rows >= 10`) runs immediately before each call to render — not at startup. If the guard fails, `main.py` prints a warning to stderr and exits with code 1; no render occurs. `--list` bypasses the guard entirely.

### AD-7 — Fractal registry: plain dict literal; no auto-discovery; test mutation must restore

- **Binds:** `registry.py`, FR-6, FR-9, FR-10
- **Prevents:** auto-discovery magic making the fractal set non-obvious; a fractal silently missing from `--list`; test pollution
- **Rule:** `registry.py` contains `REGISTRY: dict[str, type]` as a plain dict literal with all entries written explicitly as `"Display Name": ClassName` pairs. No runtime discovery, reflection, or proxy wrapping. `--list` output is derived from `sorted(REGISTRY.keys())`. Adding a fractal requires: (1) a new module in `fractals/`, (2) one explicit entry in `REGISTRY`. Test code MAY temporarily mutate `REGISTRY` but MUST restore its original state.

### AD-8 — Renderer output discipline: exact fill, no trailing newline after final row

- **Binds:** `renderer.py`, FR-1
- **Prevents:** a trailing `\n` after the last row causing an extra blank line that scrolls the terminal; padding lines below the fractal
- **Rule:** `renderer.py` prints exactly `rows` lines of exactly `cols` characters each. The final row is NOT followed by a newline. Use `print(..., end='')` for the last row or equivalent. No blank lines, no padding columns.

## Consistency Conventions

| Concern | Convention |
|---------|------------|
| Module naming | Snake-case matching display name: `mandelbrot.py`, `barnsley_fern.py`, `koch_snowflake.py` |
| Fractal class naming | PascalCase matching display name: `MandelbrotSet`, `BarnsleyFern`, `KochSnowflake` |
| Grid type alias | `Grid = list[list[float]]` — defined once in `renderer.py`, imported where needed |
| Float range | All grid values in `[0.0, 1.0]`; clamped inside `render()` before returning (AD-1) |
| Visual quality floor | Each fractal's render MUST use at least 4 visually distinct ASCII characters across its intensity range (SM-C1) |
| Error messages | `"Error: {reason}.\nAvailable fractals:\n  {list}"` — stderr, single format |
| Exit codes | 0 = success; 1 = user error (no match, terminal too small, bad flag) |
| No global state | No module-level mutable variables outside `REGISTRY`; fractal classes are stateless |
| Render performance | Each fractal must render in under 3 seconds on a 2020+ laptop in pure Python; no render-time I/O |

## Stack

| Name | Version |
|------|---------|
| Python | 3.10+ ¹ |
| stdlib: argparse, difflib, shutil, math, cmath, random, colorsys | (bundled) |
| pyproject.toml build backend | hatchling [ASSUMPTION] |

¹ PRD specifies 3.9+; spine raises the floor to 3.10+ because Python 3.9 reached end-of-life in October 2025. No 3.9-exclusive syntax is used, so dropping to 3.9 for a specific deployment target is safe without spine changes.

## Structural Seed

```text
fractal-cli/
  src/
    fractal_cli/
      __init__.py         # package version
      main.py             # arg parse, size guard, dispatch; sole integrator
      registry.py         # REGISTRY dict, resolve(), NoMatchError
      renderer.py         # Grid type alias, render_to_terminal(), name overlay, isatty()
      fractals/
        __init__.py
        mandelbrot.py     # MandelbrotSet
        julia.py          # JuliaSet
        burning_ship.py   # BurningShip
        newton.py         # NewtonFractal
        barnsley_fern.py  # BarnsleyFern
        sierpinski.py     # SierpinskiTriangle
        koch_snowflake.py # KochSnowflake
        dragon_curve.py   # DragonCurve
        lorenz.py         # LorenzAttractor
        hilbert.py        # HilbertCurve
  pyproject.toml          # [project.scripts] fractal = "fractal_cli.main:main"
  README.md
```

## Capability → Architecture Map

| Capability / FR | Lives in | Governed by |
|-----------------|----------|-------------|
| FR-1: Terminal-filling render, exact cols×rows | `renderer.py` | AD-1, AD-8 |
| FR-2: ASCII character encoding, visually graduated | `renderer.py` | AD-1, AD-5; conventions (visual quality floor) |
| FR-3: ANSI color (TTY-conditional) | `renderer.py` | AD-5 |
| FR-4: Terminal size detection + minimum-size guard | `main.py` | AD-6 |
| FR-5: Name overlay (top-right, bold bright-white) | `renderer.py` | AD-5 |
| FR-6: Random default selection | `main.py` + `registry.py` | AD-7 |
| FR-7: `-f` partial/fuzzy match | `registry.py` | AD-4 |
| FR-8: No-match error + name list | `registry.py` + `main.py` | AD-3, AD-4 |
| FR-9: `--list` flag (plain, sorted, stdout) | `main.py` + `registry.py` | AD-3, AD-5, AD-7 |
| FR-10: 10-fractal library, each visually distinct | `fractals/*` | AD-1, AD-2, AD-7; conventions |

## Deferred

- **Color palette per fractal** — implementer chooses the 256-color ramp for each fractal; `renderer.py` maps `[0.0, 1.0]` through it. No cross-fractal consistency requirement.
- **Julia Set `c` parameter** — chosen for visual appeal at implementation time (PRD §8 open question).
- **Iteration depths** (Koch Snowflake, Dragon Curve, Hilbert Curve) — tuned at implementation time for legibility at standard terminal sizes (PRD §8 open question); constrained by the 3-second render budget.
- **Build backend** (`hatchling` assumed) — any PEP 517-compliant backend works.
- **`py.typed` marker / type stubs** — useful but not a build-time invariant.
