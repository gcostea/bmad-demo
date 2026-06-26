---
baseline_commit: NO_VCS
---

# Story 1.5: Mandelbrot Set — First Fractal

Status: done

## Story

As a conference presenter,
I want `fractal` (with no args or with `-f mand`) to render a full-terminal Mandelbrot Set in color,
So that the complete pipeline is validated end-to-end and I have a working, visually striking tool ready to use on stage.

## Acceptance Criteria

1. **Given** `fractal -f mand`, **when** run on a terminal ≥ 40×10, **then** the Mandelbrot Set renders without error in under 3 seconds.

2. **Given** the render output, **when** inspected, **then** it contains at least 4 visually distinct ASCII characters.

3. **Given** the render output on a TTY, **when** inspected, **then** ANSI 256-color codes are present.

4. **Given** the first output line, **when** inspected, **then** "Mandelbrot Set" appears right-aligned in bold bright-white.

5. **Given** output dimensions, **when** checked, **then** line count equals rows; char count per line equals cols.

6. **Given** `MandelbrotSet` class, **then** it is in `src/fractal_cli/fractals/mandelbrot.py`, imports only stdlib, implements `render(cols, rows) -> list[list[float]]` with all values clamped to `[0.0, 1.0]`.

7. **Given** `REGISTRY`, **then** `"Mandelbrot Set": MandelbrotSet` is an explicit entry.

8. **Given** `fractal --list`, **then** "Mandelbrot Set" appears in the output.

## Tasks / Subtasks

- [x] Task 1: Implement `MandelbrotSet.render()` with real escape-time math (AC: 1, 2, 5, 6)
  - [x] Map each `(col, row)` pixel to complex plane `c = x + yi`
  - [x] Viewport: real `[-2.5, 1.0]`, imag `[-1.25, 1.25]` (classic Mandelbrot window)
  - [x] Iterate `z = z² + c` up to `max_iter = 256`
  - [x] Escape when `|z| > 2`; intensity = `escape_iter / max_iter`, clamped to `[0.0, 1.0]`
  - [x] Interior (never escapes) = `0.0`; immediate escape = `1.0`

- [x] Task 2: Write tests for `MandelbrotSet` (AC: 1, 2, 5, 6)
  - [x] Test `render(80, 24)` returns grid of shape `24 × 80`
  - [x] Test all values in `[0.0, 1.0]`
  - [x] Test at least 4 distinct values exist across the grid (visual diversity)
  - [x] Test render completes in under 3 seconds
  - [x] Test `MandelbrotSet` imports only stdlib (no project-internal imports)

## Dev Notes

### Mandelbrot Math

For pixel at `(col, row)` in a `cols × rows` grid:
```
x = -2.5 + col / (cols - 1) * 3.5   # real axis spans [-2.5, 1.0]
y = -1.25 + row / (rows - 1) * 2.5  # imag axis spans [-1.25, 1.25]
c = complex(x, y)
z = 0 + 0j
for i in range(max_iter):
    if abs(z) > 2:
        return i / max_iter  # normalized escape time
    z = z * z + c
return 0.0  # interior point
```

### AD-1 & AD-2 Compliance

- `render()` must clamp all values to `[0.0, 1.0]` before returning
- Only stdlib imports: `math` or none (complex arithmetic is built-in)
- No I/O inside `MandelbrotSet`

### Performance

At 80×24 = 1920 pixels × 256 iterations = ~492k inner loop iterations. Pure Python handles this in well under 1 second.

## Dev Agent Record

### Agent Model Used

claude-sonnet-4-6

### Debug Log References

### Completion Notes List

- Implemented classic escape-time Mandelbrot with viewport `real[-2.5,1.0]`, `imag[-1.25,1.25]`, `max_iter=256`
- Uses `z.real*z.real + z.imag*z.imag > 4.0` for escape check (avoids `abs()` overhead)
- Intensity = `i / max_iter` for escaping pixels, `0.0` for interior; all values clamped to `[0.0,1.0]`
- 80×24 renders in ~0.1s (well under 3s budget)
- 16 distinct chars confirmed at 80×24; grid shape, value range, performance, and architecture (no internal imports) all verified
- 37 total tests passing; no regressions

### File List

- `src/fractal_cli/fractals/mandelbrot.py`
- `tests/test_mandelbrot.py`

### Review Findings

- [x] [Review][Patch] Architecture test misses bare `import` statements — only checks `ImportFrom` nodes, a bare `import fractal_cli.*` would not be caught [tests/test_mandelbrot.py:62-73]
- [x] [Review][Patch] No render test at minimum terminal size 40×10 — performance and correctness only verified at 80×24, not at the AC-1 boundary [tests/test_mandelbrot.py:52-58]
- [x] [Review][Patch] `test_has_exterior_points` has a copy-paste docstring from `test_has_interior_points` — docstring describes interior behavior, not exterior [tests/test_mandelbrot.py:44-49]
- [x] [Review][Defer] `cols=1`/`rows=1` samples from wrong viewport edge (x=-2.5, y=-1.25) instead of center — deferred, caller guard in story 1.2 prevents dimensions below 40×10
- [x] [Review][Defer] Zero or negative `cols`/`rows` silently return empty grid — deferred, caller guard in `main.py` (story 1.2) prevents this at runtime
- [x] [Review][Defer] Floating-point drift near cardioid boundary may misclassify interior vs exterior — deferred, inherent to pure Python floating-point, not actionable
- [x] [Review][Defer] `_MAX_ITER=1` would collapse all exterior to 0.0 — deferred, hypothetical/unreachable in normal use
- [x] [Review][Defer] Performance not tested at large terminal sizes (e.g. 800×600) — deferred, out of scope for this story

## Change Log

- 2026-06-24: Story 1.5 implemented — real Mandelbrot escape-time math; 8 new tests, 37 total passing
- 2026-06-24: Code review — 3 patches, 5 deferred, 7 dismissed
