import re
import sys
import unittest
from io import StringIO
from unittest.mock import patch

from fractal_cli.renderer import render_to_terminal

_ANSI_RE = re.compile(r"\033\[[0-9;]*m")


def _strip_ansi(s: str) -> str:
    return _ANSI_RE.sub("", s)


class _FullRangeFractal:
    """Returns a grid where values span [0.0, 1.0] across columns."""
    def render(self, cols: int, rows: int) -> list[list[float]]:
        grid = []
        for r in range(rows):
            row = [c / max(cols - 1, 1) for c in range(cols)]
            grid.append(row)
        return grid


class _ZeroFractal:
    def render(self, cols: int, rows: int) -> list[list[float]]:
        return [[0.0] * cols for _ in range(rows)]


class TestOutputShape(unittest.TestCase):
    def _capture(self, fractal, cols=20, rows=5, name="Test", tty=False):
        buf = StringIO()
        with patch("sys.stdout", buf), \
             patch("sys.stdout.isatty", return_value=tty):
            render_to_terminal(fractal, cols, rows, name)
        return buf.getvalue()

    def test_exact_row_count(self):
        out = self._capture(_ZeroFractal(), cols=10, rows=5)
        lines = out.split("\n")
        # Last line has no trailing newline, so split gives rows lines + empty string
        non_empty = [l for l in lines if l or lines.index(l) < len(lines) - 1]
        # Count actual lines: rows-1 newline-terminated + 1 no-newline
        self.assertFalse(out.endswith("\n"), "Final row must not be followed by newline")
        self.assertEqual(out.count("\n"), 4)  # rows-1 = 4 newlines for 5 rows

    def test_exact_col_count_per_line(self):
        out = self._capture(_ZeroFractal(), cols=10, rows=3)
        lines = out.split("\n")
        for line in lines:
            visible = _strip_ansi(line)
            self.assertEqual(len(visible), 10, f"Line length mismatch: {repr(line)}")

    def test_no_trailing_newline(self):
        out = self._capture(_ZeroFractal(), cols=10, rows=3)
        self.assertFalse(out.endswith("\n"))


class TestNonTTY(unittest.TestCase):
    def _capture_no_tty(self, fractal, cols=10, rows=3, name="X"):
        buf = StringIO()
        with patch("sys.stdout", buf), \
             patch.object(buf, "isatty", return_value=False):
            render_to_terminal(fractal, cols, rows, name)
        return buf.getvalue()

    def test_no_ansi_codes_when_not_tty(self):
        out = self._capture_no_tty(_FullRangeFractal(), cols=10, rows=3)
        self.assertNotIn("\033[", out)

    def test_only_printable_ascii(self):
        out = self._capture_no_tty(_ZeroFractal(), cols=8, rows=2)
        for ch in out:
            self.assertTrue(ch == "\n" or (32 <= ord(ch) <= 126), f"Non-printable: {repr(ch)}")


class TestTTY(unittest.TestCase):
    def _capture_tty(self, fractal, cols=10, rows=3, name="X"):
        buf = StringIO()
        with patch("sys.stdout", buf), \
             patch.object(buf, "isatty", return_value=True):
            render_to_terminal(fractal, cols, rows, name)
        return buf.getvalue()

    def test_ansi_codes_present_when_tty(self):
        out = self._capture_tty(_FullRangeFractal(), cols=10, rows=3)
        self.assertIn("\033[38;5;", out)

    def test_reset_codes_present_when_tty(self):
        out = self._capture_tty(_FullRangeFractal(), cols=10, rows=3)
        self.assertIn("\033[0m", out)


class TestVisualQuality(unittest.TestCase):
    def test_at_least_4_distinct_chars(self):
        buf = StringIO()
        fractal = _FullRangeFractal()
        with patch("sys.stdout", buf), \
             patch.object(buf, "isatty", return_value=False):
            render_to_terminal(fractal, 80, 24, "Test")
        plain = _strip_ansi(buf.getvalue()).replace("\n", "")
        distinct = set(plain)
        self.assertGreaterEqual(len(distinct), 4, f"Only {len(distinct)} distinct chars: {distinct}")


class TestNameOverlay(unittest.TestCase):
    def _first_line_visible(self, name, cols=40, tty=False):
        buf = StringIO()
        with patch("sys.stdout", buf), \
             patch.object(buf, "isatty", return_value=tty):
            render_to_terminal(_ZeroFractal(), cols, 3, name)
        first_line = buf.getvalue().split("\n")[0]
        return _strip_ansi(first_line)

    def test_name_right_aligned_no_tty(self):
        name = "Mandelbrot Set"
        visible = self._first_line_visible(name, cols=40, tty=False)
        self.assertEqual(len(visible), 40)
        self.assertTrue(visible.endswith(name), f"Expected '{name}' at end, got: {repr(visible)}")

    def test_name_right_aligned_tty(self):
        name = "Test"
        buf = StringIO()
        with patch("sys.stdout", buf), \
             patch.object(buf, "isatty", return_value=True):
            render_to_terminal(_ZeroFractal(), 20, 3, name)
        first_line = buf.getvalue().split("\n")[0]
        visible = _strip_ansi(first_line)
        self.assertEqual(len(visible), 20)
        self.assertTrue(visible.endswith(name))

    def test_name_styled_bold_when_tty(self):
        buf = StringIO()
        with patch("sys.stdout", buf), \
             patch.object(buf, "isatty", return_value=True):
            render_to_terminal(_ZeroFractal(), 20, 3, "Hi")
        self.assertIn("\033[1;97m", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
