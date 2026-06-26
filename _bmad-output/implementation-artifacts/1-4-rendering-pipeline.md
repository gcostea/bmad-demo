---
baseline_commit: NO_VCS
---

# Story 1.4: Rendering Pipeline

Status: done

## Story

As a user,
I want `fractal` to fill my terminal with ASCII characters colored with ANSI codes and the fractal's name in the top-right corner,
So that I get a vivid, screen-filling visual result with clear identification.

## Acceptance Criteria

1. **Given** a fractal whose `render(cols, rows)` returns a Grid, **when** `render_to_terminal(fractal, cols, rows, name)` is called, **then** exactly `rows` lines of exactly `cols` characters are printed to stdout.

2. **Given** stdout is a TTY, **when** output is produced, **then** ANSI 256-color codes (`\033[38;5;{n}m`) appear and `\033[0m` resets color.

3. **Given** stdout is NOT a TTY, **when** output is produced, **then** no ANSI escape sequences appear — only plain ASCII.

4. **Given** a grid spanning full `[0.0, 1.0]` range, **when** mapped to ASCII, **then** at least 4 visually distinct characters are used.

5. **Given** the first output line, **when** the name is rendered, **then** it is right-aligned to `cols`, styled `\033[1;97m`, and does not wrap.

6. **Given** the final row, **when** printed, **then** it is NOT followed by a newline.

7. **Given** `isatty()` logic, **then** it exists only in `renderer.py`.

8. **Given** `Grid = list[list[float]]`, **then** defined once in `renderer.py`.

## Tasks / Subtasks

- [x] Task 1: Define ASCII character palette (AC: 4)
  - [x] Choose ≥5 visually distinct chars covering `[0.0, 1.0]` (e.g. ` .:-=+*#@`)
  - [x] Map float intensity to char index via `int(val * (len(CHARS) - 1))`

- [x] Task 2: Implement `render_to_terminal()` — line construction (AC: 1, 6)
  - [x] Call `fractal.render(cols, rows)` to get grid
  - [x] Build each row as a string of `cols` characters
  - [x] Print rows 0..rows-2 with `print(line)`; print final row with `print(line, end="")`

- [x] Task 3: Implement ANSI color wrapping (AC: 2, 3, 7)
  - [x] Single `isatty = sys.stdout.isatty()` check at top of `render_to_terminal()`
  - [x] When TTY: wrap each char as `\033[38;5;{n}m{char}\033[0m` where `n` is 256-color index
  - [x] When not TTY: emit plain chars only

- [x] Task 4: Implement name overlay on first line (AC: 5)
  - [x] Compute `name_styled = f"\033[1;97m{name}\033[0m"` when TTY
  - [x] Right-align: replace the last `len(name)` visible chars of row 0 with the styled name
  - [x] Ensure total visible length of first line remains exactly `cols`

- [x] Task 5: Write tests for renderer (AC: 1–8)
  - [x] Test output has exactly `rows` lines
  - [x] Test each line has exactly `cols` chars (visible, non-ANSI)
  - [x] Test non-TTY output has no `\033[` sequences
  - [x] Test TTY output contains `\033[38;5;` sequences
  - [x] Test final line has no trailing newline
  - [x] Test at least 4 distinct chars used across a full-range grid
  - [x] Test name appears right-aligned in first line

### Review Findings

- [x] [Review][Patch] Wrong ANSI color code: background `\033[48;5;` used instead of foreground `\033[38;5;` as required by AD-5/FR-3 [renderer.py:27] — also update test_renderer.py:88 which asserts the wrong code
- [x] [Review][Patch] No intensity clamping: `val > 1.0` causes `IndexError` in `_intensity_to_char`/`_intensity_to_color`; `val` in `[-0.125, 0)` silently uses negative index [renderer.py:10,15]
- [x] [Review][Defer] Grid row count not validated in `render_to_terminal` — if fractal breaks the render contract and returns fewer than `rows` rows, uncaught `IndexError` gives no diagnostic [renderer.py:23] — deferred, pre-existing

## Dev Notes

### ANSI Codes (AD-5)
- 256-color foreground: `\033[38;5;{n}m`
- Reset: `\033[0m`
- Name overlay: `\033[1;97m` (bold bright-white)
- `isatty()` check owned by `renderer.py` only. No other module checks it.

### Output Discipline (AD-8)
- Print rows 0 to rows-2 with `print(line)` (adds `\n`)
- Print last row with `print(line, end="")` — no trailing newline

### Color Palette Strategy
Map `[0.0, 1.0]` → 256-color range. A simple gradient using blue→cyan→green→yellow→white range (colors 17–231 in xterm-256) gives visual variety. For simplicity, use a hand-picked ramp of ~8 colors.

### Visible Length vs Byte Length
ANSI codes are invisible. When right-aligning the name, use `len(name)` (visible chars), not the byte length of the styled string.

### AD-2 Compliance
`renderer.py` may only import from stdlib.

## Dev Agent Record

### Agent Model Used

claude-sonnet-4-6

### Debug Log References

### Completion Notes List

- `_CHARS = " .:-=+*#@"` (9 chars) maps float intensity via `int(val*(len-1))`; satisfies ≥4 distinct chars AC
- `_COLOR_RAMP` maps intensity to 15 xterm-256 color indices spanning blue→white gradient
- Single `isatty = sys.stdout.isatty()` check at top of `render_to_terminal()` per AD-5
- Name overlay: replaces last `len(name)` cells in row 0 with styled/plain name; visible length preserved
- Final row printed with `end=""` per AD-8; all other rows via `print()` with `\n`
- 11 renderer tests + 29 total passing; no regressions

### File List

- `src/fractal_cli/renderer.py`
- `tests/test_renderer.py`

## Change Log

- 2026-06-24: Story 1.4 implemented — full rendering pipeline with ANSI color, ASCII chars, name overlay, AD-8 output discipline; 29 tests passing
