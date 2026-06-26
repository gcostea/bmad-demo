---
baseline_commit: NO_VCS
---

# Story 2.1: Escape-Time Variants — Julia Set & Burning Ship

Status: done

## Story

As a user,
I want `fractal -f julia` and `fractal -f burn` to render visually distinct escape-time fractals filling the terminal,
so that the fractal library grows beyond Mandelbrot with two classic escape-time variants, each visually striking and immediately recognizable.

## Acceptance Criteria

1. **Given** `fractal -f julia`, **when** run on a terminal ≥ 40×10, **then** the Julia Set renders without error in under 3 seconds.

2. **Given** `fractal -f burn`, **when** run on a terminal ≥ 40×10, **then** the Burning Ship renders without error in under 3 seconds.

3. **Given** the Julia Set render output, **when** inspected, **then** it contains at least 4 visually distinct ASCII characters across the value range.

4. **Given** the Burning Ship render output, **when** inspected, **then** it contains at least 4 visually distinct ASCII characters across the value range.

5. **Given** the Julia Set render on a TTY, **when** inspected, **then** ANSI 256-color codes are present and vary visibly.

6. **Given** the Burning Ship render on a TTY, **when** inspected, **then** ANSI 256-color codes are present and vary visibly.

7. **Given** `JuliaSet.render(cols, rows)`, **then** it returns a `list[list[float]]` of shape `rows × cols`, all values clamped to `[0.0, 1.0]`, with only stdlib imports.

8. **Given** `BurningShip.render(cols, rows)`, **then** it returns a `list[list[float]]` of shape `rows × cols`, all values clamped to `[0.0, 1.0]`, with only stdlib imports.

9. **Given** `fractal --list`, **then** "Julia Set" and "Burning Ship" both appear in the output (already wired in REGISTRY).

10. **Given** output dimensions, **then** line count equals rows; character count per line equals cols for both fractals.

## Tasks / Subtasks

- [x] Task 1: Implement `JuliaSet.render()` with real escape-time math (AC: 1, 3, 5, 7, 10)
  - [x] Use fixed `c = -0.7 + 0.27j` (visually rich island spiral)
  - [x] Viewport: real `[-1.5, 1.5]`, imag `[-1.0, 1.0]`
  - [x] Iterate `z = z² + c` up to `max_iter = 256`
  - [x] Escape when `z.real² + z.imag² > 4.0`; intensity = `i / max_iter`
  - [x] Interior (never escapes) = `0.0`; clamp all values to `[0.0, 1.0]`
  - [x] Replace stub implementation in `src/fractal_cli/fractals/julia.py`

- [x] Task 2: Implement `BurningShip.render()` with real escape-time math (AC: 2, 4, 6, 8, 10)
  - [x] Use absolute-value twist: `z = (|Re(z)| + i|Im(z)|)² + c`
  - [x] Viewport: real `[-2.5, 1.5]`, imag top→`+0.5` to bottom→`-2.0` (`y = 0.5 - row / max(rows-1,1) * 2.5`; inverted so ship appears upright)
  - [x] Iterate up to `max_iter = 256`; escape when `|z|² > 4.0`
  - [x] Intensity = `i / max_iter` for escaping pixels; interior = `0.0`
  - [x] Replace stub implementation in `src/fractal_cli/fractals/burning_ship.py`

- [x] Task 3: Write tests for `JuliaSet` (AC: 1, 3, 7, 10)
  - [x] Test `render(80, 24)` returns grid of shape `24 × 80`
  - [x] Test all values in `[0.0, 1.0]`
  - [x] Test at least 4 distinct values exist across the grid
  - [x] Test render completes in under 3 seconds at 80×24
  - [x] Test render completes in under 3 seconds at 40×10 (minimum size)
  - [x] Test no internal project imports (only stdlib)

- [x] Task 4: Write tests for `BurningShip` (AC: 2, 4, 8, 10)
  - [x] Test `render(80, 24)` returns grid of shape `24 × 80`
  - [x] Test all values in `[0.0, 1.0]`
  - [x] Test at least 4 distinct values exist across the grid
  - [x] Test render completes in under 3 seconds at 80×24
  - [x] Test render completes in under 3 seconds at 40×10
  - [x] Test no internal project imports (only stdlib)

- [x] Task 5: Verify no regressions (all existing tests still pass)

## Dev Notes

### What Exists Already

The stubs `src/fractal_cli/fractals/julia.py` and `src/fractal_cli/fractals/burning_ship.py` already exist and return blank grids:
```python
# julia.py stub
class JuliaSet:
    def render(self, cols: int, rows: int) -> list[list[float]]:
        return [[0.0] * cols for _ in range(rows)]
```

`REGISTRY` in `registry.py` already has both entries wired — no registry changes needed.

### Julia Set Math

For pixel at `(col, row)` in a `cols × rows` grid:
```python
_C = complex(-0.7, 0.27)  # fixed parameter — visually rich island spiral
_MAX_ITER = 256

x = -1.5 + col / max(cols - 1, 1) * 3.0   # real axis spans [-1.5, 1.5]
y = -1.0 + row / max(rows - 1, 1) * 2.0   # imag axis spans [-1.0, 1.0]
z = complex(x, y)
for i in range(_MAX_ITER):
    if z.real * z.real + z.imag * z.imag > 4.0:
        intensity = i / _MAX_ITER   # normalized escape time
        break
    z = z * z + _C
else:
    intensity = 0.0   # interior — never escaped
```

Key difference from Mandelbrot: `z` starts at `(x, y)`, `c` is fixed. Mandelbrot: `z` starts at `0`, `c` varies.

### Burning Ship Math

```python
_MAX_ITER = 256

x = -2.5 + col / max(cols - 1, 1) * 4.0   # real spans [-2.5, 1.5]
# Flip y so the "ship" appears upright (bottom of complex plane → top of terminal)
y = 0.5 - row / max(rows - 1, 1) * 2.5    # imag spans [0.5, -2.0] (inverted)
c = complex(x, y)
z = 0j
for i in range(_MAX_ITER):
    if z.real * z.real + z.imag * z.imag > 4.0:
        intensity = i / _MAX_ITER
        break
    z = complex(abs(z.real), abs(z.imag))  # abs-value twist
    z = z * z + c
else:
    intensity = 0.0
```

The `abs()` twist on both components before squaring is what distinguishes Burning Ship from Mandelbrot. Without the y-flip, the ship appears upside-down.

### Architecture Constraints (from AD-1, AD-2)

- `fractals/*` may only import from stdlib — no internal imports
- `render()` must clamp all values to `[0.0, 1.0]` before returning
- Grid is row-major: `grid[row][col]`, shape `rows × cols`
- No I/O inside fractal modules
- `renderer.py` owns ASCII mapping and ANSI color — fractals only return float grids

### Mandelbrot Pattern to Follow

Follow `src/fractal_cli/fractals/mandelbrot.py` exactly for style:
- Class-level `_MAX_ITER = 256`
- Use `z.real * z.real + z.imag * z.imag > 4.0` (avoids `abs()` overhead for escape check)
- Use `max(rows - 1, 1)` to avoid division-by-zero when `rows == 1`
- Use `for/else` idiom for interior detection
- `min(i / max_iter, 1.0)` clamp on escape values

### Test Pattern

Follow `tests/test_mandelbrot.py` for test structure. Use `time.perf_counter()` for performance checks. Create `tests/test_julia.py` and `tests/test_burning_ship.py`. Check for no internal imports using `ast.walk()` on the source file.

### Project Structure Notes

- `src/fractal_cli/fractals/julia.py` — UPDATE (replace stub with real math)
- `src/fractal_cli/fractals/burning_ship.py` — UPDATE (replace stub with real math)
- `tests/test_julia.py` — NEW
- `tests/test_burning_ship.py` — NEW
- No changes to `registry.py`, `renderer.py`, or `main.py`

### References

- Mandelbrot pattern: `src/fractal_cli/fractals/mandelbrot.py`
- Architecture invariants: AD-1, AD-2 in ARCHITECTURE-SPINE.md
- Test pattern: `tests/test_mandelbrot.py`
- Epics story definition: `_bmad-output/planning-artifacts/epics.md` §Story 2.1

## Dev Agent Record

### Agent Model Used

claude-sonnet-4-6

### Debug Log References

### Completion Notes List

- Implemented Julia Set with fixed `c = -0.7 + 0.27j`; viewport real `[-1.5,1.5]`, imag `[-1.0,1.0]`; `max_iter=256`; interior=0.0; all values clamped to `[0.0,1.0]`
- Implemented Burning Ship with abs-value twist `z=(|Re(z)|+i|Im(z)|)²+c`; viewport real `[-2.5,1.5]`, imag flipped `[0.5,-2.0]` so ship appears upright; `max_iter=256`
- Both use `z.real*z.real + z.imag*z.imag > 4.0` for escape check (avoids `abs()` overhead)
- 56 total tests passing (18 new: 9 Julia + 9 Burning Ship + already passing registry/renderer/main); no regressions
- 80×24 renders well under 3s for both fractals; visual diversity confirmed (≥4 distinct intensity buckets)

### File List

- `src/fractal_cli/fractals/julia.py`
- `src/fractal_cli/fractals/burning_ship.py`
- `tests/test_julia.py`
- `tests/test_burning_ship.py`

### Review Findings

- [x] [Review][Patch] Visual quality test uses wrong bucketing multiplier — `int(v * 9)` creates 10 bins, but renderer maps chars via `int(v * 8)` (9 chars). Buckets 0 and 1 both land on renderer char-index 0 (`' '`), so 4 passing test-buckets may yield only 3 distinct rendered chars. Fix: change `int(v * 9)` to `int(v * 8)` in both test files. [tests/test_julia.py:33, tests/test_burning_ship.py:33]
- [x] [Review][Patch] Completion notes state "19 new tests" — actual count is 18 (9 Julia + 9 Burning Ship). [story file Completion Notes List]
- [x] [Review][Patch] Story spec Task 2 bullet "imag `[-2.0, 0.5]`; flip y-axis" is ambiguous — a reader could implement the range as-is without the flip. Rewrite to match the implementation formula: "imag maps top→`+0.5` to bottom→`-2.0` (`y = 0.5 - row / max(rows-1,1) * 2.5`; inverted so ship appears upright)". [story file Tasks section]
- [x] [Review][Defer] AC5/AC6 (TTY ANSI color) not directly tested by fractal tests — fractals produce float grids only; color is renderer.py's domain, covered by test_renderer.py. [tests/test_julia.py, tests/test_burning_ship.py] — deferred, pre-existing
- [x] [Review][Defer] cols=0/rows=0 produce empty or malformed grids with no error in render() — pre-existing deferred from Stories 1.3/1.5; main.py size guard prevents this at runtime. — deferred, pre-existing
- [x] [Review][Defer] cols=1/rows=1 pin the coordinate sample to the viewport edge rather than a representative centre — pre-existing deferred from Story 1.5; main.py guard (≥40×10) prevents at runtime. — deferred, pre-existing
- [x] [Review][Defer] Performance tests have no CI calibration or warm-up pass — wall-clock threshold is machine-dependent; same pattern as test_mandelbrot.py. — deferred, pre-existing
- [x] [Review][Defer] Architecture test raises FileNotFoundError instead of AssertionError when source file is missing — same pattern as test_mandelbrot.py, pre-existing. — deferred, pre-existing
- [x] [Review][Defer] Architecture test silently skips relative imports (node.module is None) — same pattern as test_mandelbrot.py, pre-existing. — deferred, pre-existing
- [x] [Review][Defer] Last-iteration escape yields max 255/256, making the brightest character (index 8) unreachable — inherent to `i / max_iter` formula; pre-existing design choice in all escape-time fractals. — deferred, pre-existing
- [x] [Review][Defer] Burning Ship y-axis inversion intent has no position-based test assertion — visual orientation only verifiable by running the tool; hard to unit-test. — deferred, pre-existing
