---
baseline_commit: NO_VCS
---

# Story 1.2: CLI Surface & Entry Point

Status: done

## Story

As a user,
I want `fractal` to parse command-line arguments correctly and enforce terminal size constraints before rendering,
So that I get a clean interface with `--help`, `--list`, `-f <query>` support and safe behaviour on undersized terminals.

## Acceptance Criteria

1. **Given** `fractal --help`, **when** run, **then** a usage message is printed to stdout and the process exits with code 0.

2. **Given** `fractal --list`, **when** run, **then** `main.py` delegates to the registry and prints results to stdout, exiting with code 0.

3. **Given** `fractal -f <query>` where the registry raises `NoMatchError`, **when** run, **then** the error message is printed to stderr and the process exits with code 1; nothing is written to stdout.

4. **Given** `fractal` (no args) on a terminal with dimensions ≥ 40 columns × 10 rows, **when** run, **then** the size guard passes and render dispatch is invoked.

5. **Given** `fractal` on a terminal smaller than 40 columns or 10 rows, **when** run, **then** a warning is printed to stderr and the process exits with code 1; nothing is written to stdout.

6. **Given** `shutil.get_terminal_size` cannot detect dimensions, **when** `fractal` is run, **then** dimensions fall back to 80×24 and rendering proceeds normally.

7. **Given** any error path, **then** `sys.exit()` is called only from `main.py`.

## Tasks / Subtasks

- [x] Task 1: Implement full arg parsing in `main.py` (AC: 1, 2, 3)
  - [x] Capture `args = parser.parse_args()`
  - [x] Add `--list` branch: call `list_fractals()` from registry, print to stdout, exit 0
  - [x] Add `-f` branch: call `resolve(query)` from registry, catch `NoMatchError`, print to stderr, exit 1
  - [x] Add default (no args) branch: random fractal selection, dispatch to renderer

- [x] Task 2: Implement terminal size guard in `main.py` (AC: 4, 5, 6)
  - [x] Use `shutil.get_terminal_size(fallback=(80, 24))`
  - [x] Guard: `cols >= 40 and rows >= 10`; on failure print to stderr and exit 1
  - [x] Guard runs immediately before render; `--list` bypasses guard

- [x] Task 3: Wire imports — `sys`, `shutil`, `registry`, `renderer` into `main.py` (AC: 7)
  - [x] Import `sys`, `shutil`
  - [x] Import `REGISTRY`, `resolve`, `list_fractals`, `NoMatchError` from `fractal_cli.registry`
  - [x] Import `render_to_terminal` from `fractal_cli.renderer`
  - [x] Stub `render_to_terminal` call (real implementation in Story 1.4)

- [x] Task 4: Write tests for CLI dispatch and size guard (AC: 1–7)
  - [x] Test `--list` delegates and prints to stdout, exit 0
  - [x] Test `-f xyz` raises NoMatchError → stderr, exit 1
  - [x] Test size guard fails when cols < 40 → stderr, exit 1
  - [x] Test size guard passes when cols >= 40, rows >= 10
  - [x] Test fallback size 80×24 when terminal size undetectable

### Review Findings

- [x] [Review][Patch] `next()` name reverse-lookup has no default — `StopIteration` escapes as an uncaught exception if resolved class is somehow absent from `REGISTRY` [main.py:29]
- [x] [Review][Defer] `BrokenPipeError` on SIGPIPE not handled — `fractal --list | head -1` emits a traceback to stderr instead of a clean exit [main.py:20] — deferred, pre-existing

## Dev Notes

### Architecture Rules for This Story

- **AD-2**: `main.py` may import from all layers. `registry.py` and `renderer.py` must not be imported by each other.
- **AD-3**: All `sys.exit()` calls live only in `main.py`. Errors to stderr, render output to stdout.
- **AD-6**: `shutil.get_terminal_size(fallback=(80, 24))`. Guard: `cols >= 40 and rows >= 10`. Guard runs before each render. `--list` bypasses guard.
- **Exit codes**: 0 = success, 1 = user error.
- **Error format**: `"Error: {reason}.\nAvailable fractals:\n  {list}"` to stderr.

### Stub Strategy

`registry.list_fractals()`, `registry.resolve()`, and `renderer.render_to_terminal()` will be stubs/partial until Stories 1.3/1.4. Use try/except for `NoMatchError` — the actual exception class comes from `registry.py` in Story 1.3. For now, define `NoMatchError` in `registry.py` as a simple Exception subclass.

### Main Flow

```
parse_args()
if --list:
    print list_fractals() output, exit 0
if -f:
    fractal_cls = resolve(query)  # raises NoMatchError on miss
else:
    fractal_cls = random choice from REGISTRY
detect terminal size (with fallback)
run size guard (exit 1 if too small)
render_to_terminal(fractal_cls, cols, rows, name)
```

### Testing Strategy

Use `unittest.mock` to patch `shutil.get_terminal_size`, `fractal_cli.registry`, and `fractal_cli.renderer`. Test `main()` by calling it directly with `sys.argv` monkeypatched.

## Dev Agent Record

### Agent Model Used

claude-sonnet-4-6

### Debug Log References

### Completion Notes List

- Implemented full CLI dispatch in `main.py`: `--list` exits 0 to stdout; `-f` catches `NoMatchError` and exits 1 to stderr; default branch does random REGISTRY selection
- Size guard uses `shutil.get_terminal_size(fallback=(80,24))`, enforces cols≥40 and rows≥10, only runs before render (bypassed by `--list`)
- Added `NoMatchError`, `list_fractals()`, and `resolve()` (with difflib) stubs to `registry.py`
- Added `render_to_terminal()` stub to `renderer.py` (real implementation in Story 1.4)
- All 7 tests pass; `fractal --help` exits 0

### File List

- `src/fractal_cli/main.py`
- `src/fractal_cli/registry.py`
- `src/fractal_cli/renderer.py`
- `tests/__init__.py`
- `tests/test_main.py`

## Change Log

- 2026-06-24: Story 1.2 implemented — full CLI dispatch, size guard, NoMatchError handling; 7 tests all passing
