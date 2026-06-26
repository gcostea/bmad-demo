import sys

Grid = list[list[float]]  # canonical location per Consistency Conventions

_CHARS = " .:-=+*#@"
_COLOR_RAMP = [17, 18, 19, 20, 21, 27, 33, 39, 45, 51, 87, 123, 159, 195, 231]


def _intensity_to_char(val: float) -> str:
    idx = max(0, min(int(val * (len(_CHARS) - 1)), len(_CHARS) - 1))
    return _CHARS[idx]


def _intensity_to_color(val: float) -> int:
    idx = max(0, min(int(val * (len(_COLOR_RAMP) - 1)), len(_COLOR_RAMP) - 1))
    return _COLOR_RAMP[idx]


def render_to_terminal(fractal, cols: int, rows: int, name: str) -> None:
    grid = fractal.render(cols, rows)
    is_tty = sys.stdout.isatty()

    for r in range(rows):
        row_vals = grid[r]
        if is_tty:
            cells = [
                f"\033[38;5;{_intensity_to_color(v)}m{_intensity_to_char(v)}\033[0m"
                for v in row_vals
            ]
        else:
            cells = [_intensity_to_char(v) for v in row_vals]

        line_parts = list(cells)

        if r == 0:
            name_len = len(name)
            if name_len <= cols:
                if is_tty:
                    styled_name = f"\033[1;97m{name}\033[0m"
                else:
                    styled_name = name
                # Replace the last name_len cells with the styled name
                line_parts[cols - name_len:] = [styled_name]

        line = "".join(line_parts)
        if r < rows - 1:
            print(line)
        else:
            print(line, end="")
