---
title: "Fractal CLI — ASCII Fractal Renderer for the Terminal"
status: final
created: 2026-06-24
updated: 2026-06-24
---

# PRD: Fractal CLI

## 0. Document Purpose

This PRD is for the implementer (Alin) and any downstream workflow artifacts (architecture, epics, stories). It defines what the `fractal` CLI tool does, what it must not do, and how success is measured. Vocabulary is anchored in §3 Glossary — terms there are used verbatim throughout the document. The product brief at `_bmad-output/planning-artifacts/briefs/brief-backup-demo-2026-06-24/brief.md` is the upstream source; this PRD supersedes it for implementation purposes.

## 1. Vision

`fractal` is a Python CLI tool that renders famous mathematical fractals as full-terminal ASCII art with ANSI color. One command, one screen-filling result — no preamble, no configuration, no explanation required before the audience reacts. It is built for conference presentations: a speaker types a command live on stage, the terminal fills instantly with a vivid, recognizable Fractal, and the Fractal's name appears in the top-right corner so the audience knows what they are seeing.

Ten of the most recognizable Fractals are included. The tool selects one at random by default; a `-f` flag with partial matching lets the speaker choose a specific Fractal without memorizing exact names.

## 2. Target User

### 2.1 Jobs To Be Done

- **Make a terminal demo visually memorable** — a conference slide is forgettable; a terminal that fills with a Mandelbrot Set is not.
- **Execute a live command without setup stress** — the tool must work on first invocation on a fresh machine with no configuration.
- **Signal mathematical depth without a lecture** — the Fractal and its name on screen do the work before the speaker says a word.
- **Pick a specific Fractal for a specific moment** — different talks call for different aesthetics; the `-f` flag makes selection effortless.
- **Explore Fractals across multiple invocations** — terminal enthusiasts and educators run successive invocations to demonstrate different mathematical structures side by side.

### 2.2 Non-Users (v1)

- Windows users — not supported in v1.
- Users needing animation, zoom, or interactive controls.
- Anyone needing to export or save Fractal images.

### 2.3 Key User Journeys

- **UJ-1. Alin runs a named Fractal live on stage.** Alin types `fractal -f mand` at the terminal. The tool fuzzy-matches to Mandelbrot Set and renders it full-screen, with "Mandelbrot Set" visible in the top-right corner. The audience sees a full-screen colored Fractal within seconds without Alin saying anything about it.

- **UJ-2. Alin lets the tool surprise the audience.** Alin types `fractal` with no arguments. A random Fractal renders, filling the terminal. The Name Overlay tells the audience what they are looking at.

- **UJ-3. Alin previews available Fractals before the talk.** Alin types `fractal --list`. The tool prints the names of all 10 Fractals and exits. Alin uses this to decide which to call during the presentation.

- **UJ-4. A terminal enthusiast cycles through Fractals.** A user runs `fractal` several times in succession to compare the visual character of different Fractals, using the Name Overlay each time to learn the names.

## 3. Glossary

- **Fractal** — one of the 10 mathematical sets included in the tool's Fractal library, identified by its display name.
- **Render** — the act of computing a Fractal's values and printing them to the Terminal as ASCII characters with ANSI color codes.
- **Terminal** — the CLI window in which the tool runs; its dimensions (columns × rows) are detected at runtime.
- **ASCII character** — a printable character from the standard ASCII set used to represent a pixel's intensity or region in a Render.
- **ANSI color** — terminal escape codes that color individual ASCII characters; used to produce the visual output.
- **Partial match** — name resolution that accepts a substring or approximate spelling of a Fractal display name (e.g. `mand` → `Mandelbrot Set`).
- **Name overlay** — the Fractal's display name rendered as text in the top-right corner of the Terminal output.
- **Fractal library** — the fixed set of 10 Fractals shipped with the tool.

## 4. Features

### 4.1 Fractal Rendering

**Description:** The core capability. On invocation, the tool computes the selected Fractal and prints it as ASCII characters with ANSI color to stdout, filling the entire Terminal. The output exactly matches the Terminal's current dimensions — no padding, no truncation, no scrolling. Realizes UJ-1, UJ-2, UJ-4.

**Functional Requirements:**

#### FR-1: Terminal-filling render

The tool renders the Fractal to exactly the Terminal's current column and row count, detected at invocation time.

**Consequences (testable):**
- Output line count equals terminal row count.
- Output character count per line equals terminal column count.
- No trailing blank lines or padding columns appear in output.

#### FR-2: ASCII character encoding

Each cell of the Render maps to a single printable ASCII character chosen to represent that cell's computed value (e.g. iteration depth, basin membership).

**Consequences (testable):**
- No non-ASCII or multi-byte characters appear in output.
- Character set is visually graduated — cells with different computed values produce visibly different characters.

#### FR-3: ANSI color

Each character is colored using ANSI escape codes. Color encodes the same computed value as the character, providing a second visual channel.

**Consequences (testable):**
- Output contains ANSI escape sequences when stdout is a TTY. [ASSUMPTION: suppressed when stdout is not a TTY]
- Color palette is visually distinct across the value range — adjacent regions are distinguishable by color.

#### FR-4: Runtime terminal size detection with minimum size guard

Terminal dimensions are read at invocation. If dimensions cannot be determined, the tool falls back to 80×24. If the detected or fallback dimensions are below the minimum viable size, the tool prints a warning to stderr and exits with a non-zero status code — no Render occurs.

**Consequences (testable):**
- Resizing the Terminal between invocations changes Render dimensions.
- On undetectable size, output is 80×24. [ASSUMPTION: 80×24 fallback]
- On Terminal smaller than minimum viable size, a warning is printed to stderr, no output is written to stdout, and exit code is non-zero. [ASSUMPTION: minimum viable size is 40 columns × 10 rows]

---

### 4.2 Name Overlay

**Description:** After rendering, the Fractal's display name appears as text in the top-right corner of the output, overlaid on the Fractal image. This tells the audience what they are looking at without requiring the speaker to explain it. Realizes UJ-1, UJ-2, UJ-4.

**Functional Requirements:**

#### FR-5: Name in top-right corner

The Fractal's display name is printed at the end of the first rendered line, right-aligned to the terminal column count, rendered in bold bright-white ANSI style to ensure legibility against the Fractal background.

**Consequences (testable):**
- Name appears on the first output line.
- Name is right-aligned to the terminal column count.
- Name is rendered with bold and bright-white ANSI attributes.
- Name characters do not wrap to a second line.

---

### 4.3 Fractal Selection

**Description:** The tool selects which Fractal to Render. Random selection is the default; the `-f` flag overrides it with a Partial match. A `--list` flag lets the user inspect available options without rendering. Realizes UJ-1, UJ-2, UJ-3.

**Functional Requirements:**

#### FR-6: Random default

When invoked without `-f`, the tool selects a Fractal at random from the Fractal library.

**Consequences (testable):**
- All 10 Fractals are reachable via random selection.
- Repeated invocations without `-f` do not always produce the same Fractal.

#### FR-7: Named selection with `-f` and Partial match

`-f <query>` selects the Fractal whose display name best matches `<query>` using case-insensitive Partial match.

**Consequences (testable):**
- `fractal -f mand` renders Mandelbrot Set.
- `fractal -f julia` renders Julia Set.
- `fractal -f fern` renders Barnsley Fern.
- Match is case-insensitive (`-f MAND` and `-f mand` produce the same result).
- When exactly one Fractal matches, it is rendered without prompting.
- When multiple Fractals match equally, the first alphabetically is selected. [ASSUMPTION]

#### FR-8: No-match error

When `-f <query>` matches no Fractal, the tool prints a human-readable error message listing all available Fractal display names and exits with a non-zero status code.

**Consequences (testable):**
- Exit code is non-zero on no match.
- Error output names all 10 Fractals.
- No partial Render occurs.

#### FR-9: `--list` flag

`--list` prints the display names of all 10 Fractals, one per line, and exits with status 0. No Render occurs.

**Consequences (testable):**
- Output is exactly 10 lines, one Fractal display name per line.
- Exit code is 0.
- No ANSI color in list output. [ASSUMPTION]

---

### 4.4 Fractal Library

**Description:** The fixed set of 10 Fractals shipped with the tool. Each Fractal has a canonical display name and a dedicated renderer. The library is not user-extensible in v1.

**Functional Requirements:**

#### FR-10: Ten included fractals

The Fractal library contains exactly these 10 Fractals, each visually distinct from all others at a glance:

| # | Display Name | Notes |
|---|--------------|-------|
| 1 | Mandelbrot Set | Canonical escape-time renderer |
| 2 | Julia Set | Parameter chosen for visual appeal [ASSUMPTION] |
| 3 | Burning Ship | Mandelbrot variant with absolute values |
| 4 | Newton Fractal | Newton's method on z³−1 [ASSUMPTION] |
| 5 | Barnsley Fern | IFS attractor |
| 6 | Sierpinski Triangle | Chaos game or recursive subdivision |
| 7 | Koch Snowflake | Iteration depth suited to standard terminal [ASSUMPTION] |
| 8 | Dragon Curve | Iteration depth suited to standard terminal [ASSUMPTION] |
| 9 | Lorenz Attractor | 2D projection of attractor trajectory |
| 10 | Hilbert Curve | Space-filling curve at sufficient iteration depth |

**Consequences (testable):**
- `fractal --list` outputs exactly these 10 display names.
- Each Fractal renders without error on a standard Terminal.
- No two Fractals produce visually indistinguishable output at the same Terminal size.

---

### 4.5 Technical Surface

**CLI commands:**

```
fractal                    # Render a random Fractal
fractal -f <query>         # Render the Fractal matching <query> (Partial match, case-insensitive)
fractal --list             # List all Fractal display names, then exit
fractal --help             # Print usage and exit
```

Exit codes: `0` on success, non-zero on error (no match, Terminal too small, unknown flag, etc.).

**Language and runtime:**
- **Language:** Python 3.9+ [ASSUMPTION: minimum version]
- **Package name:** `fractal-cli` (installed via `pip install fractal-cli`)
- **Entry point:** `fractal`
- **Distribution:** PyPI
- **Dependencies:** standard library preferred; third-party only if required for fractal math or fuzzy matching
- **Platforms:** macOS, Linux

## 5. Scope

### 5.1 In Scope

- 10 Fractals from the Fractal library (FR-10)
- Terminal-filling ASCII + ANSI color Render (FR-1 through FR-4)
- Name Overlay in top-right corner, bold bright-white (FR-5)
- Random default selection (FR-6)
- `-f <query>` Partial match selection (FR-7)
- No-match error handling (FR-8)
- `--list` flag (FR-9)
- `pip install fractal-cli` distribution via PyPI
- macOS and Linux support

### 5.2 Out of Scope

- **Windows support** — deferred; no timeline.
- **Animation or zoom** — deferred.
- **File export** — deferred.
- **Interactive controls** — deferred.
- **Custom color themes** — deferred.
- **User-defined Fractal parameters** — hardcoded in v1.
- **User-extensible Fractal library** — fixed set in v1.
- **GUI or web interface** — Terminal only.

## 6. Success Metrics

**Primary**
- **SM-1**: All 10 Fractals render without error on macOS and Linux on a fresh `pip install fractal-cli`. Validates FR-1 through FR-10.
- **SM-2**: Each Fractal renders in under 3 seconds on a modern laptop (2020+). [ASSUMPTION: 3s threshold] Validates FR-1, FR-4.
- **SM-3**: A live conference audience produces an audible response or a visible attention shift during the demo. Validates UJ-1, UJ-2.

**Secondary**
- **SM-4**: Partial match resolves correctly for all 10 Fractals using a 3-character prefix. Validates FR-7.
- **SM-5**: Name Overlay is rendered in bold bright-white and is not obscured by surrounding Fractal characters. Validates FR-5.

**Counter-metrics (do not optimize)**
- **SM-C1**: Render time must not be optimized at the cost of visual quality — each Fractal must use at least 4 visually distinct ASCII characters across its intensity range. Counterbalances SM-2.

## 7. Assumptions

- **§4.1 / FR-3** — ANSI color is suppressed when stdout is not a TTY.
- **§4.1 / FR-4** — Terminal size fallback is 80×24 when size cannot be detected.
- **§4.1 / FR-4** — Minimum viable Terminal size is 40 columns × 10 rows.
- **§4.2 / FR-5** — Name Overlay style is bold bright-white ANSI.
- **§4.3 / FR-7** — On equal Partial match, first Fractal alphabetically wins.
- **§4.3 / FR-9** — `--list` output contains no ANSI color.
- **§4.4 / FR-10** — Julia Set parameter chosen for visual appeal by the implementer.
- **§4.4 / FR-10** — Newton Fractal uses z³−1 as the target polynomial.
- **§4.4 / FR-10** — Koch Snowflake and Dragon Curve iteration depth chosen for legibility at standard Terminal sizes.
- **§4.5** — Python 3.9+ minimum version.
- **§6 / SM-2** — Render time target is 3 seconds on a 2020+ laptop.
- **§6 / SM-C1** — Visual quality floor is 4 distinct ASCII characters across a Fractal's intensity range.

## 8. Open Questions

1. Julia Set: which `c` parameter produces the most visually striking result for a general audience?
2. Koch Snowflake and Dragon Curve: what iteration depth is legible on a standard 80×24 Terminal?
3. What is the exact minimum Terminal size threshold? [ASSUMPTION: 40 columns × 10 rows]
