---
title: "Fractal CLI — ASCII Fractal Renderer for the Terminal"
status: draft
created: 2026-06-24
updated: 2026-06-24
---

# Product Brief: Fractal CLI

## Executive Summary

Fractal CLI is a Python command-line tool that renders famous mathematical fractals as full-terminal ASCII art with ANSI color. A single command fills the screen — the fractal's name visible, the terminal painted. It is designed for conference presentations: zero setup, one invocation, immediate visual impact.

Ten of the most recognizable fractals are included. The tool picks one at random by default; a `-f` flag lets the presenter select a specific one live on stage.

## The Problem

Technical presenters want terminal demos that look impressive and are effortless to trigger. Existing options fall short: GUI-based fractal tools break the terminal aesthetic; web renderers require switching to a browser; general-purpose ASCII art tools have no fractal support; and building a custom renderer mid-talk is not feasible.

There is no single-command, zero-configuration way to put a beautiful, recognizable fractal on a terminal screen in front of an audience.

## Who This Serves

**Primary: conference speakers** doing live terminal demos — Python developers, math enthusiasts, CS educators. They need something that works on the first try, looks sharp under projector light, and requires no explanation before the reaction.

**Secondary: terminal enthusiasts** who want a visually striking utility and a way to demonstrate mathematical concepts interactively.

## The Solution

A `pip`-installable Python CLI. One command fills the terminal with a fractal rendered in ASCII characters and ANSI color, sized automatically to the current window. The fractal's name appears on screen. Random by default, named on request.

**Invocation:**
```
fractal                  # random fractal, fills terminal
fractal -f mandelbrot    # specific fractal by name
```

The ten fractals:

1. Mandelbrot Set
2. Julia Set
3. Burning Ship
4. Newton Fractal
5. Barnsley Fern
6. Sierpinski Triangle
7. Koch Snowflake
8. Dragon Curve
9. Lorenz Attractor
10. Hilbert Curve

## Success Criteria

- All 10 fractals render and fill the terminal without distortion or overflow
- Each fractal is visually distinctive — no two look alike at a glance
- Fractal name is clearly visible on screen
- `pip install` and single command work on a fresh machine (macOS, Linux)
- `-f <name>` accepts at least the lowercase fractal name
- A live audience demonstrates a visible reaction during the demo

## Scope

**In for v1:**
- 10 fractals listed above
- ASCII rendering with ANSI color
- Full terminal window fill (auto-detects terminal size)
- Fractal name displayed on screen
- Random fractal by default
- `-f <name>` flag to select a specific fractal
- `pip install` distribution via PyPI

**Out for v1:**
- Animation or zoom
- Interactive controls (arrow keys, zoom in/out)
- Saving output to file or image
- GUI or web interface
- Windows support
- Custom color themes
- User-defined fractal parameters (iteration depth, zoom level)

## Technical Constraints

- Language: Python
- Distribution: PyPI (`pip install`)
- Target platforms: macOS, Linux
- Rendering: pure ASCII characters + ANSI escape codes for color
- Terminal size: detected at runtime via `shutil.get_terminal_size()` or equivalent

## Open Questions

| # | Question | Impact |
|---|----------|--------|
| 1 | Windows support — in or out for v1? | Scope |
| 2 | Fractal name placement — corner, header, or footer? | UX |
| 3 | `-f` name matching — exact only, or partial/fuzzy? | UX |
