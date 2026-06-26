# Deferred Work

## Deferred from: code review of stories 1.1–1.4 (2026-06-24)

- Grid row count not validated in `render_to_terminal` — if any fractal's `render()` returns fewer than `rows` rows, an uncaught `IndexError` fires with no diagnostic. Architecture contract (AD-1) requires fractals to return correct dimensions; defensive check deferred.
- `BrokenPipeError` on SIGPIPE not handled in `main.py` — `fractal --list | head -1` causes a traceback to stderr. Standard Python CLI concern, not spec-required.

## Deferred from: code review of 1-5-mandelbrot-set-first-fractal (2026-06-24)

- `cols=1`/`rows=1` samples from wrong viewport edge (x=-2.5, y=-1.25 bottom-left corner) instead of centering — caller guard in story 1.2 prevents dimensions below 40×10, but if guard is ever relaxed the render will sample a non-representative slice. Fix: use `(row + 0.5) / rows` when `rows == 1`.
- Zero or negative `cols`/`rows` silently return an empty list — `main.py` guards prevent this at runtime, but `render()` has no internal defense. Fix: add a `ValueError` guard at the top of `render()`.
- Floating-point drift near cardioid boundary may misclassify interior vs exterior pixels — inherent to 64-bit float iteration in pure Python. Not actionable without switching to arbitrary precision or adding smooth coloring.
- `_MAX_ITER=1` would collapse all exterior pixels to 0.0 (escape at `i=0` impossible → all escape at `i=0` which gives `0/1=0.0`). Hypothetical — the constant is hardcoded and not user-configurable in v1.
- Performance not tested at large terminal sizes (e.g. 800×600) — O(cols×rows×max_iter) scaling is not validated beyond 80×24. Relevant if a future story adds large-format export.

## Deferred from: code review of 2-1-escape-time-variants-julia-set-and-burning-ship (2026-06-24)

- AC5/AC6 (TTY ANSI color) not directly unit-tested by fractal tests — fractals produce float grids only; ANSI color is renderer.py's responsibility, already covered by test_renderer.py.
- cols=0/rows=0 produce empty or malformed grids with no error inside render() — main.py minimum-size guard (≥40×10) prevents this at runtime; same pre-existing gap as mandelbrot.
- cols=1/rows=1 pin coordinate sample to viewport edge rather than centre — same pre-existing issue as mandelbrot (deferred from Story 1.5); main.py guard prevents at runtime.
- Performance tests lack CI calibration or warm-up — 3-second wall-clock threshold is machine-dependent; same pattern as test_mandelbrot.py.
- Architecture test raises FileNotFoundError instead of AssertionError when source file is missing — same pattern as test_mandelbrot.py.
- Architecture test silently skips relative imports (ast.ImportFrom with node.module is None) — same pattern as test_mandelbrot.py.
- Last-iteration escape value is max 255/256 — the brightest rendered character (index 8) is unreachable; inherent to `i / max_iter` formula with fixed max_iter. Same applies to all escape-time fractals.
- Burning Ship y-axis inversion has no position-based test assertion — visual orientation is only verifiable by running the tool; hard to express as a unit test.
