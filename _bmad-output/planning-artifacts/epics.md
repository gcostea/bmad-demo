---
stepsCompleted: [step-01, step-02, step-03]
inputDocuments:
  - _bmad-output/planning-artifacts/prds/prd-backup-demo-2026-06-24/prd.md
  - _bmad-output/planning-artifacts/architecture/architecture-backup-demo-2026-06-24/ARCHITECTURE-SPINE.md
---

# Fractal CLI - Epic Breakdown

## Overview

This document provides the complete epic and story breakdown for Fractal CLI, decomposing the requirements from the PRD and Architecture into implementable stories.

## Requirements Inventory

### Functional Requirements

FR-1: The tool renders the Fractal to exactly the Terminal's current column and row count, detected at invocation time. Output line count equals terminal row count; output character count per line equals terminal column count; no trailing blank lines or padding columns appear in output.

FR-2: Each cell of the Render maps to a single printable ASCII character chosen to represent that cell's computed value (iteration depth, basin membership). No non-ASCII or multi-byte characters appear in output. Character set is visually graduated — cells with different computed values produce visibly different characters.

FR-3: Each character is colored using ANSI escape codes. Color encodes the same computed value as the character, providing a second visual channel. Output contains ANSI escape sequences when stdout is a TTY. Color palette is visually distinct across the value range.

FR-4: Terminal dimensions are read at invocation. If dimensions cannot be determined, the tool falls back to 80×24. If the detected or fallback dimensions are below the minimum viable size (40 columns × 10 rows), the tool prints a warning to stderr and exits with a non-zero status code — no Render occurs.

FR-5: The Fractal's display name is printed at the end of the first rendered line, right-aligned to the terminal column count, rendered in bold bright-white ANSI style (`\033[1;97m`) to ensure legibility against the Fractal background. Name characters do not wrap to a second line.

FR-6: When invoked without `-f`, the tool selects a Fractal at random from the Fractal library. All 10 Fractals are reachable via random selection. Repeated invocations without `-f` do not always produce the same Fractal.

FR-7: `-f <query>` selects the Fractal whose display name best matches `<query>` using case-insensitive Partial match. `fractal -f mand` renders Mandelbrot Set; `fractal -f julia` renders Julia Set; etc. On equal-score tie, the first Fractal alphabetically is selected.

FR-8: When `-f <query>` matches no Fractal, the tool prints a human-readable error message listing all available Fractal display names and exits with a non-zero status code. No partial Render occurs.

FR-9: `--list` prints the display names of all 10 Fractals, one per line, and exits with status 0. No Render occurs. Output is exactly 10 lines; no ANSI color in list output.

FR-10: The Fractal library contains exactly these 10 Fractals, each visually distinct from all others at a glance: Mandelbrot Set, Julia Set, Burning Ship, Newton Fractal, Barnsley Fern, Sierpinski Triangle, Koch Snowflake, Dragon Curve, Lorenz Attractor, Hilbert Curve.

### NonFunctional Requirements

NFR-1: Performance — each Fractal must render in under 3 seconds on a modern laptop (2020+). No render-time I/O allowed.

NFR-2: Visual quality floor — each Fractal's render MUST use at least 4 visually distinct ASCII characters across its intensity range.

NFR-3: Platform support — macOS and Linux. Windows is explicitly out of scope for v1.

NFR-4: Distribution — PyPI package `fractal-cli` installable via `pip install fractal-cli`. Entry point: `fractal`.

NFR-5: Language/Runtime — Python 3.10+ (spine raises PRD's 3.9+ floor to 3.10+ due to Python 3.9 EOL). Standard library preferred; third-party only if required for fractal math or fuzzy matching.

NFR-6: No global mutable state outside `REGISTRY`; all fractal classes are stateless.

### Additional Requirements

From the Architecture Spine (ARCHITECTURE-SPINE.md):

- **Layered architecture with strict dependency direction (AD-2):** Four layers — CLI (`main.py`), Registry (`registry.py`), Compute (`fractals/`), Output (`renderer.py`). `fractals/*` and `renderer.py` may only import from stdlib. `registry.py` may import from `fractals/*` and stdlib. `main.py` is the sole integrator.
- **Fractal protocol (AD-1):** Every fractal class implements `render(cols: int, rows: int) -> list[list[float]]`. Grid is row-major (`grid[row][col]`). All values clamped to `[0.0, 1.0]` before returning. No I/O in fractal modules.
- **Output channel discipline (AD-3):** stdout receives only fractal render and `--list` output. stderr receives all warnings and errors. `sys.exit()` called only from `main.py`.
- **Name resolution (AD-4):** `difflib.get_close_matches(query.lower(), names, n=1, cutoff=0.4)` used in `registry.py`. `NoMatchError` defined and raised in `registry.py`, caught only in `main.py`.
- **ANSI output (AD-5):** Single `isatty()` check owned by `renderer.py`. 256-color: `\033[38;5;{n}m`. Reset: `\033[0m`. Name overlay: `\033[1;97m`. `--list` always plain text, even on TTY.
- **Terminal size guard (AD-6):** `shutil.get_terminal_size(fallback=(80, 24))`. Guard runs immediately before each render. `--list` bypasses guard.
- **Registry (AD-7):** `REGISTRY: dict[str, type]` as plain dict literal in `registry.py`. No auto-discovery. `--list` output derived from `sorted(REGISTRY.keys())`.
- **Renderer output discipline (AD-8):** Exactly `rows` lines of exactly `cols` characters. Final row NOT followed by newline.
- **Project structure (Structural Seed):** `src/fractal_cli/` layout with `pyproject.toml` using `hatchling` build backend. Modules: `main.py`, `registry.py`, `renderer.py`, `fractals/__init__.py`, plus one module per fractal.
- **Module naming:** snake-case filenames (`mandelbrot.py`, `barnsley_fern.py`, etc.), PascalCase class names (`MandelbrotSet`, `BarnsleyFern`, etc.).
- **Greenfield project — no starter template specified.** Epic 1, Story 1 must scaffold the entire project structure from scratch.
- **Exit codes:** 0 = success; 1 = user error (no match, terminal too small, bad flag).
- **Error message format:** `"Error: {reason}.\nAvailable fractals:\n  {list}"` — stderr only.

### UX Design Requirements

N/A — `fractal-cli` is a pure CLI tool with no graphical or web UI. All visual output is terminal ASCII + ANSI color, governed by the PRD functional requirements and Architecture conventions above.

### FR Coverage Map

| FR | Epic | What it delivers |
|----|------|-----------------|
| FR-1 | Epic 1 | Terminal-filling render in `renderer.py` |
| FR-2 | Epic 1 | ASCII character encoding in `renderer.py` |
| FR-3 | Epic 1 | ANSI color output, TTY-conditional |
| FR-4 | Epic 1 | Terminal size detection + minimum-size guard in `main.py` |
| FR-5 | Epic 1 | Name overlay (top-right, bold bright-white) in `renderer.py` |
| FR-6 | Epic 1 (partial) / Epic 2 (full) | Random selection from available fractals |
| FR-7 | Epic 1 | `-f` partial/fuzzy match via `difflib` in `registry.py` |
| FR-8 | Epic 1 | No-match error + full name list, non-zero exit |
| FR-9 | Epic 1 | `--list` flag, plain text, 10 lines, exit 0 |
| FR-10 | Epic 1 (Mandelbrot) / Epic 2 (remaining 9) | Full fractal library |

All NFRs (performance, visual quality floor, platform, distribution, Python 3.10+, statelessness) apply across both epics — enforced by the architecture conventions each story must follow.

## Epic List

### Epic 1: Working Fractal CLI
Users can install `fractal-cli` via pip, run `fractal` to render a Mandelbrot Set filling their terminal, use `fractal -f mand` to select it explicitly, run `fractal --list` to inspect available fractals, and receive proper error messages on bad input. The complete rendering pipeline, CLI surface, and PyPI distribution are fully in place.
**FRs covered:** FR-1, FR-2, FR-3, FR-4, FR-5, FR-6 (partial), FR-7, FR-8, FR-9, FR-10 (partial — Mandelbrot Set)

Stories:
- 1.1 Project Scaffold
- 1.2 CLI Surface & Entry Point
- 1.3 Registry & Fractal Selection
- 1.4 Rendering Pipeline
- 1.5 Mandelbrot Set — First Fractal

### Epic 2: Complete Fractal Library
All 10 fractals are available. Random selection draws from the full library; `--list` shows all 10 names; each fractal is visually distinct from all others.
**FRs covered:** FR-6 (fully), FR-10 (fully — remaining 9 fractals)

Stories:
- 2.1 Escape-Time Variants: Julia Set & Burning Ship
- 2.2 Newton Fractal
- 2.3 IFS Fractals: Barnsley Fern & Sierpinski Triangle
- 2.4 Curve Fractals: Koch Snowflake & Dragon Curve
- 2.5 Dynamic Fractals: Lorenz Attractor & Hilbert Curve

---

## Epic 1: Working Fractal CLI

Users can install `fractal-cli` via pip, run `fractal` to render a Mandelbrot Set filling their terminal, use `fractal -f mand` to select it explicitly, run `fractal --list` to inspect available fractals, and receive proper error messages on bad input. The complete rendering pipeline, CLI surface, and PyPI distribution are fully in place.

**FRs covered:** FR-1, FR-2, FR-3, FR-4, FR-5, FR-6 (partial), FR-7, FR-8, FR-9, FR-10 (partial — Mandelbrot Set)

### Story 1.1: Project Scaffold

As a developer,
I want the `fractal-cli` package scaffolded with the correct `src/` layout, `pyproject.toml`, and entry point,
So that the package is pip-installable and ready for development and eventual PyPI publication.

**Acceptance Criteria:**

**Given** the project root,
**When** `pip install -e .` is run,
**Then** the `fractal` command is available in the environment with no `ImportError`.

**Given** `pyproject.toml`,
**When** inspected,
**Then** it declares: build backend `hatchling`, package name `fractal-cli`, `requires-python = ">=3.10"`, and `[project.scripts] fractal = "fractal_cli.main:main"`.

**Given** the `src/fractal_cli/` directory,
**When** checked,
**Then** these stub files exist: `__init__.py`, `main.py`, `registry.py`, `renderer.py`, `fractals/__init__.py`.

**Given** `fractal --help`,
**When** invoked after install,
**Then** it exits with code 0 and raises no unhandled exception.

---

### Story 1.2: CLI Surface & Entry Point

As a user,
I want `fractal` to parse command-line arguments correctly and enforce terminal size constraints before rendering,
So that I get a clean interface with `--help`, `--list`, `-f <query>` support and safe behaviour on undersized terminals.

**Acceptance Criteria:**

**Given** `fractal --help`,
**When** run,
**Then** a usage message is printed to stdout and the process exits with code 0.

**Given** `fractal --list`,
**When** run,
**Then** `main.py` delegates to the registry and prints results to stdout, exiting with code 0.

**Given** `fractal -f <query>` where the registry raises `NoMatchError`,
**When** run,
**Then** the error message is printed to stderr and the process exits with code 1; nothing is written to stdout.

**Given** `fractal` (no args) on a terminal with dimensions ≥ 40 columns × 10 rows,
**When** run,
**Then** the size guard passes and render dispatch is invoked (stub renderer acceptable at this stage).

**Given** `fractal` on a terminal smaller than 40 columns or 10 rows,
**When** run,
**Then** a warning is printed to stderr and the process exits with code 1; nothing is written to stdout.

**Given** `shutil.get_terminal_size` cannot detect dimensions,
**When** `fractal` is run,
**Then** dimensions fall back to 80×24 and rendering proceeds normally.

**Given** any error path,
**Then** `sys.exit()` is called only from `main.py` — not from registry or renderer modules.

---

### Story 1.3: Registry & Fractal Selection

As a user,
I want to list all available fractals and select one by partial name match,
So that I can discover what's in the library and pick a specific fractal without memorising exact names.

**Acceptance Criteria:**

**Given** `fractal --list`,
**When** run,
**Then** output is exactly 10 lines on stdout, one display name per line, sorted alphabetically, with no ANSI escape codes — even when stdout is a TTY.

**Given** `fractal -f mand`,
**When** `resolve()` is called in `registry.py`,
**Then** `MandelbrotSet` class is returned (case-insensitive match on `"Mandelbrot Set"`).

**Given** `fractal -f JULIA` (uppercase),
**When** `resolve()` is called,
**Then** `JuliaSet` is returned (match is case-insensitive).

**Given** `fractal -f xyz` (no match),
**When** `resolve()` is called,
**Then** `NoMatchError` is raised by `registry.py`; the exception message lists all 10 display names.

**Given** a query with equal-score partial matches,
**When** `resolve()` is called,
**Then** the first matching name alphabetically is returned.

**Given** `REGISTRY` in `registry.py`,
**When** inspected,
**Then** it is a plain `dict[str, type]` literal with all 10 entries written explicitly — no runtime discovery or reflection.

**Given** `fractal` with no `-f`,
**When** the registry is queried,
**Then** a class is selected at random from all `REGISTRY` entries using `random`.

---

### Story 1.4: Rendering Pipeline

As a user,
I want `fractal` to fill my terminal with ASCII characters colored with ANSI codes and the fractal's name in the top-right corner,
So that I get a vivid, screen-filling visual result with clear identification.

**Acceptance Criteria:**

**Given** a fractal class whose `render(cols, rows)` returns a `Grid` with all values in `[0.0, 1.0]`,
**When** `render_to_terminal(fractal, cols, rows, name)` is called,
**Then** exactly `rows` lines of exactly `cols` characters are printed to stdout.

**Given** stdout is a TTY,
**When** output is produced,
**Then** ANSI 256-color foreground codes (`\033[38;5;{n}m`) appear in the output and `\033[0m` resets color appropriately.

**Given** stdout is NOT a TTY,
**When** output is produced,
**Then** no ANSI escape sequences appear — only plain ASCII characters.

**Given** a grid mapped to ASCII characters,
**When** values span the full `[0.0, 1.0]` range,
**Then** at least 4 visually distinct characters are used across that range.

**Given** the first output line,
**When** the fractal's display name is rendered,
**Then** it is right-aligned to `cols`, styled with `\033[1;97m` (bold bright-white), and does not wrap to a second line.

**Given** the final row of output,
**When** printed,
**Then** it is NOT followed by a newline character (no trailing blank line).

**Given** `isatty()` logic,
**Then** it exists only in `renderer.py` — no other module calls `sys.stdout.isatty()`.

**Given** `Grid = list[list[float]]`,
**Then** this type alias is defined once in `renderer.py` and imported from there wherever needed.

---

### Story 1.5: Mandelbrot Set — First Fractal

As a conference presenter,
I want `fractal` (with no args or with `-f mand`) to render a full-terminal Mandelbrot Set in color,
So that the complete pipeline is validated end-to-end and I have a working, visually striking tool ready to use on stage.

**Acceptance Criteria:**

**Given** `fractal -f mand` (or `fractal` with Mandelbrot selected at random),
**When** run on a terminal ≥ 40×10,
**Then** the Mandelbrot Set renders without error in under 3 seconds on a 2020+ laptop.

**Given** the render output,
**When** inspected,
**Then** it contains at least 4 visually distinct ASCII characters across the escape-time depth range.

**Given** the render output on a TTY,
**When** inspected,
**Then** ANSI 256-color codes are present and vary visibly across the fractal.

**Given** the first output line,
**When** inspected,
**Then** "Mandelbrot Set" appears right-aligned in bold bright-white.

**Given** output dimensions,
**When** checked,
**Then** line count equals the terminal's row count; character count per line equals the terminal's column count.

**Given** `MandelbrotSet` class,
**Then** it is defined in `src/fractal_cli/fractals/mandelbrot.py`, imports only from stdlib, and implements `render(cols: int, rows: int) -> list[list[float]]` with all values clamped to `[0.0, 1.0]` before returning.

**Given** `REGISTRY` in `registry.py`,
**Then** `"Mandelbrot Set": MandelbrotSet` is an explicit entry.

**Given** `fractal --list`,
**When** run with the full registry,
**Then** "Mandelbrot Set" appears in the output.
