---
baseline_commit: NO_VCS
---

# Story 1.1: Project Scaffold

Status: done

## Story

As a developer,
I want the `fractal-cli` package scaffolded with the correct `src/` layout, `pyproject.toml`, and entry point,
so that the package is pip-installable and ready for development and eventual PyPI publication.

## Acceptance Criteria

1. **Given** the project root, **when** `pip install -e .` is run, **then** the `fractal` command is available in the environment with no `ImportError`.

2. **Given** `pyproject.toml`, **when** inspected, **then** it declares: build backend `hatchling`, package name `fractal-cli`, `requires-python = ">=3.10"`, and `[project.scripts] fractal = "fractal_cli.main:main"`.

3. **Given** the `src/fractal_cli/` directory, **when** checked, **then** these stub files exist: `__init__.py`, `main.py`, `registry.py`, `renderer.py`, `fractals/__init__.py`.

4. **Given** `fractal --help`, **when** invoked after install, **then** it exits with code 0 and raises no unhandled exception.

## Tasks / Subtasks

- [x] Task 1: Create project directory structure (AC: 1, 3)
  - [x] Create `src/fractal_cli/` directory tree
  - [x] Create `src/fractal_cli/fractals/` sub-directory

- [x] Task 2: Write `pyproject.toml` (AC: 1, 2)
  - [x] Declare `hatchling` build backend
  - [x] Set `name = "fractal-cli"`, `requires-python = ">=3.10"`
  - [x] Add `[project.scripts]` entry: `fractal = "fractal_cli.main:main"`
  - [x] Set version (use `"0.1.0"` or dynamic version via hatchling)

- [x] Task 3: Create `src/fractal_cli/__init__.py` (AC: 1, 3)
  - [x] Set `__version__ = "0.1.0"`

- [x] Task 4: Create `src/fractal_cli/main.py` stub (AC: 1, 3, 4)
  - [x] Define `main()` function
  - [x] Add `argparse.ArgumentParser` with a description
  - [x] Register `--help` (automatic with argparse), `-f`, `--list` as placeholder arguments
  - [x] End with `if __name__ == "__main__": main()`

- [x] Task 5: Create `src/fractal_cli/registry.py` stub (AC: 3)
  - [x] Add placeholder comment: `# REGISTRY populated in Story 1.3`
  - [x] Define empty `REGISTRY: dict[str, type] = {}`

- [x] Task 6: Create `src/fractal_cli/renderer.py` stub (AC: 3)
  - [x] Define `Grid = list[list[float]]` type alias (architecture-mandated location)

- [x] Task 7: Create `src/fractal_cli/fractals/__init__.py` stub (AC: 3)
  - [x] Empty file (serves as package marker)

- [x] Task 8: Create `README.md` at project root (structural seed requirement)
  - [x] Minimal content: project name, one-line description, install command

- [x] Task 9: Verify installation (AC: 1, 4)
  - [x] Run `pip install -e .` in the project root — must complete with no errors
  - [x] Run `fractal --help` — must exit 0 with no `ImportError`

## Dev Notes

### Project Root Placement

The `fractal-cli` project root maps to the **workspace root** (`backup-demo/`). Do NOT create a nested `fractal-cli/` subfolder — the structural seed's top-level `fractal-cli/` label is the project root itself. Place `pyproject.toml`, `README.md`, and `src/` directly under `backup-demo/`.

Final on-disk layout after this story:

```
backup-demo/               ← project root
  pyproject.toml
  README.md
  src/
    fractal_cli/
      __init__.py
      main.py
      registry.py
      renderer.py
      fractals/
        __init__.py
```

### `pyproject.toml` Required Content

```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "fractal-cli"
version = "0.1.0"
requires-python = ">=3.10"

[project.scripts]
fractal = "fractal_cli.main:main"
```

Hatchling with `src/` layout auto-discovers the package at `src/fractal_cli/` — no additional `[tool.hatch.build.targets.wheel]` config needed for basic install.

### Stub File Minimum Content

**`src/fractal_cli/__init__.py`**
```python
__version__ = "0.1.0"
```

**`src/fractal_cli/main.py`** — must define `main()` so the entry point resolves; argparse handles `--help` automatically:
```python
import argparse

def main() -> None:
    parser = argparse.ArgumentParser(
        prog="fractal",
        description="Render ASCII fractals in your terminal.",
    )
    parser.add_argument("-f", metavar="QUERY", help="Select fractal by partial name match")
    parser.add_argument("--list", action="store_true", help="List all available fractals")
    parser.parse_args()

if __name__ == "__main__":
    main()
```

**`src/fractal_cli/registry.py`**
```python
REGISTRY: dict[str, type] = {}  # populated in Story 1.3
```

**`src/fractal_cli/renderer.py`**
```python
Grid = list[list[float]]  # defined here per AD-1; imported by fractals modules
```

**`src/fractal_cli/fractals/__init__.py`** — empty file.

### Architecture Constraints for This Story

- **AD-2 (dependency direction):** Stubs must not import from each other in a way that violates the layer rule. At stub level this means: `main.py` may import `argparse` only; `registry.py` and `renderer.py` may import stdlib only; `fractals/__init__.py` is empty.
- **`Grid` type alias lives in `renderer.py`** — not in `fractals/__init__.py`, not in `main.py`. Future stories will import it from there. [Source: ARCHITECTURE-SPINE.md — Consistency Conventions]
- **No `sys.exit()` outside `main.py`** — argparse's default `--help` calls `sys.exit(0)`, which is fine because argparse is invoked from `main()`. [Source: ARCHITECTURE-SPINE.md — AD-3]
- **Python 3.10+ only** — spine raises the PRD's 3.9+ floor; use `>=3.10` in `pyproject.toml`. [Source: ARCHITECTURE-SPINE.md — Stack]

### What This Story Deliberately Does NOT Implement

Stories 1.2–1.5 own the real implementation. This story's `main()` stub intentionally calls `parser.parse_args()` and returns — no rendering, no registry lookup, no error handling. The `-f` and `--list` args are registered so argparse doesn't reject them, but they do nothing yet.

### References

- [Source: ARCHITECTURE-SPINE.md — Structural Seed] — complete file tree
- [Source: ARCHITECTURE-SPINE.md — AD-2] — dependency direction rule
- [Source: ARCHITECTURE-SPINE.md — AD-3] — `sys.exit()` from `main.py` only
- [Source: ARCHITECTURE-SPINE.md — Consistency Conventions] — `Grid` alias location, module naming
- [Source: ARCHITECTURE-SPINE.md — Stack] — Python 3.10+, hatchling
- [Source: epics.md — Story 1.1] — acceptance criteria
- [Source: prd.md — §4.5] — `fractal-cli` package name, entry point

## Dev Agent Record

### Agent Model Used

claude-sonnet-4-6

### Debug Log References

- System Python (3.14.6) is Homebrew-managed and externally locked; used `python3 -m venv .venv` to create a project-local virtualenv before running `pip install -e .`

### Completion Notes List

- Created full project scaffold per story spec: `pyproject.toml` (hatchling backend, name=fractal-cli, requires-python>=3.10, scripts entry point), all five stub source files under `src/fractal_cli/`, and `README.md`
- All stub files follow AD-2 dependency rules: no cross-module imports at stub level
- `Grid` type alias placed in `renderer.py` per AD-1 / Consistency Conventions
- Installation verified: `pip install -e .` succeeded, `fractal --help` exits 0 with no ImportError
- All four Acceptance Criteria satisfied

### File List

- `pyproject.toml`
- `README.md`
- `src/fractal_cli/__init__.py`
- `src/fractal_cli/main.py`
- `src/fractal_cli/registry.py`
- `src/fractal_cli/renderer.py`
- `src/fractal_cli/fractals/__init__.py`
- `.venv/` (virtual environment, not tracked)

## Change Log

- 2026-06-24: Story 1.1 implemented — created project scaffold with pyproject.toml, all stub source files, README.md; verified pip install -e . and fractal --help (exit 0)
