---
baseline_commit: NO_VCS
---

# Story 1.3: Registry & Fractal Selection

Status: done

## Story

As a user,
I want to list all available fractals and select one by partial name match,
So that I can discover what's in the library and pick a specific fractal without memorising exact names.

## Acceptance Criteria

1. **Given** `fractal --list`, **when** run, **then** output is exactly 10 lines on stdout, one display name per line, sorted alphabetically, with no ANSI escape codes — even when stdout is a TTY.

2. **Given** `fractal -f mand`, **when** `resolve()` is called in `registry.py`, **then** `MandelbrotSet` class is returned (case-insensitive match on `"Mandelbrot Set"`).

3. **Given** `fractal -f JULIA` (uppercase), **when** `resolve()` is called, **then** `JuliaSet` is returned (match is case-insensitive).

4. **Given** `fractal -f xyz` (no match), **when** `resolve()` is called, **then** `NoMatchError` is raised; the exception message lists all 10 display names.

5. **Given** a query with equal-score partial matches, **when** `resolve()` is called, **then** the first matching name alphabetically is returned.

6. **Given** `REGISTRY` in `registry.py`, **when** inspected, **then** it is a plain `dict[str, type]` literal with all 10 entries written explicitly — no runtime discovery or reflection.

7. **Given** `fractal` with no `-f`, **when** the registry is queried, **then** a class is selected at random from all `REGISTRY` entries using `random`.

## Tasks / Subtasks

- [x] Task 1: Create stub fractal classes for all 10 fractals (AC: 6)
  - [x] `src/fractal_cli/fractals/mandelbrot.py` — class `MandelbrotSet` with stub `render()`
  - [x] `src/fractal_cli/fractals/julia.py` — class `JuliaSet` with stub `render()`
  - [x] `src/fractal_cli/fractals/burning_ship.py` — class `BurningShip` with stub `render()`
  - [x] `src/fractal_cli/fractals/newton.py` — class `NewtonFractal` with stub `render()`
  - [x] `src/fractal_cli/fractals/barnsley_fern.py` — class `BarnsleyFern` with stub `render()`
  - [x] `src/fractal_cli/fractals/sierpinski.py` — class `SierpinskiTriangle` with stub `render()`
  - [x] `src/fractal_cli/fractals/koch_snowflake.py` — class `KochSnowflake` with stub `render()`
  - [x] `src/fractal_cli/fractals/dragon_curve.py` — class `DragonCurve` with stub `render()`
  - [x] `src/fractal_cli/fractals/lorenz.py` — class `LorenzAttractor` with stub `render()`
  - [x] `src/fractal_cli/fractals/hilbert.py` — class `HilbertCurve` with stub `render()`

- [x] Task 2: Populate `REGISTRY` with all 10 entries (AC: 6)
  - [x] Import all 10 fractal classes into `registry.py`
  - [x] Declare `REGISTRY` as explicit dict literal with all 10 `"Display Name": ClassName` entries

- [x] Task 3: Implement `resolve()` with difflib (AC: 2, 3, 4, 5)
  - [x] Use `difflib.get_close_matches(query.lower(), lowered_names, n=1, cutoff=0.4)`
  - [x] On no match raise `NoMatchError` with full name list
  - [x] On equal-score tie, first alphabetically wins

- [x] Task 4: Implement `list_fractals()` (AC: 1)
  - [x] Return `"\n".join(sorted(REGISTRY.keys()))` — no ANSI codes

- [x] Task 5: Write tests for registry (AC: 1–7)
  - [x] Test `list_fractals()` returns 10 lines sorted, no ANSI
  - [x] Test `resolve("mand")` returns `MandelbrotSet`
  - [x] Test `resolve("JULIA")` returns `JuliaSet` (case-insensitive)
  - [x] Test `resolve("xyz")` raises `NoMatchError` listing all names
  - [x] Test REGISTRY has exactly 10 explicit entries

## Dev Notes

### Architecture Rules

- **AD-2**: `registry.py` may import from `fractals/*` and stdlib only. No imports from `renderer.py` or `main.py`.
- **AD-4**: Use `difflib.get_close_matches(query.lower(), names, n=1, cutoff=0.4)`. `NoMatchError` defined and raised in `registry.py`. Alphabetical tiebreak.
- **AD-7**: REGISTRY is a plain dict literal. No auto-discovery. `--list` from `sorted(REGISTRY.keys())`.

### Stub `render()` Shape

Each stub class must satisfy AD-1 interface for future stories:
```python
def render(self, cols: int, rows: int) -> list[list[float]]:
    return [[0.0] * cols for _ in range(rows)]
```

### All 10 Display Names (sorted)

Barnsley Fern, Burning Ship, Dragon Curve, Hilbert Curve, Julia Set,
Koch Snowflake, Lorenz Attractor, Mandelbrot Set, Newton Fractal, Sierpinski Triangle

## Dev Agent Record

### Agent Model Used

claude-sonnet-4-6

### Debug Log References

### Completion Notes List

- Created all 10 stub fractal classes in `src/fractal_cli/fractals/` (each implementing `render()` returning a zero-filled grid)
- Populated `REGISTRY` as an explicit 10-entry dict literal; imports sorted alphabetically
- `resolve()` uses `difflib.get_close_matches(cutoff=0.4)` against sorted names for deterministic alphabetical tiebreaking
- `list_fractals()` returns `"\n".join(sorted(REGISTRY.keys()))` — no ANSI codes
- `fractal --list` confirmed: 10 lines, alphabetically sorted, exit 0
- 18 tests passing (11 registry + 7 main)

### File List

- `src/fractal_cli/registry.py`
- `src/fractal_cli/fractals/mandelbrot.py`
- `src/fractal_cli/fractals/julia.py`
- `src/fractal_cli/fractals/burning_ship.py`
- `src/fractal_cli/fractals/newton.py`
- `src/fractal_cli/fractals/barnsley_fern.py`
- `src/fractal_cli/fractals/sierpinski.py`
- `src/fractal_cli/fractals/koch_snowflake.py`
- `src/fractal_cli/fractals/dragon_curve.py`
- `src/fractal_cli/fractals/lorenz.py`
- `src/fractal_cli/fractals/hilbert.py`
- `tests/test_registry.py`

## Change Log

- 2026-06-24: Story 1.3 implemented — 10 fractal stubs, populated REGISTRY, resolve() with difflib, list_fractals(); 18 tests passing
