import sys
import unittest
from io import StringIO
from unittest.mock import MagicMock, patch

import fractal_cli.main as main_mod
from fractal_cli.main import main
from fractal_cli.registry import NoMatchError

_MOCK_CLS = MagicMock()
_REGISTRY = {"Mandelbrot Set": _MOCK_CLS}


class TestSizeGuard(unittest.TestCase):
    def _run_main(self, argv, cols, rows):
        with patch("sys.argv", ["fractal"] + argv), \
             patch("fractal_cli.main.REGISTRY", _REGISTRY), \
             patch("fractal_cli.main.render_to_terminal"), \
             patch("shutil.get_terminal_size", return_value=MagicMock(columns=cols, lines=rows)):
            with self.assertRaises(SystemExit) as cm:
                main()
        return cm.exception.code

    def test_guard_fails_narrow_terminal(self):
        err = StringIO()
        with patch("sys.stderr", err):
            code = self._run_main([], cols=30, rows=24)
        self.assertEqual(code, 1)
        self.assertIn("terminal too small", err.getvalue())

    def test_guard_fails_short_terminal(self):
        err = StringIO()
        with patch("sys.stderr", err):
            code = self._run_main([], cols=80, rows=5)
        self.assertEqual(code, 1)
        self.assertIn("terminal too small", err.getvalue())

    def test_guard_passes_minimum_size(self):
        with patch("sys.argv", ["fractal"]), \
             patch("fractal_cli.main.REGISTRY", _REGISTRY), \
             patch("shutil.get_terminal_size", return_value=MagicMock(columns=40, lines=10)), \
             patch("fractal_cli.main.render_to_terminal") as mock_render:
            main()
        mock_render.assert_called_once()

    def test_fallback_80x24_when_undetectable(self):
        with patch("sys.argv", ["fractal"]), \
             patch("fractal_cli.main.REGISTRY", _REGISTRY), \
             patch("shutil.get_terminal_size", side_effect=lambda fallback=(80, 24): MagicMock(columns=fallback[0], lines=fallback[1])), \
             patch("fractal_cli.main.render_to_terminal") as mock_render:
            main()
        _, kwargs = mock_render.call_args
        args_pos = mock_render.call_args[0]
        self.assertEqual(args_pos[1], 80)
        self.assertEqual(args_pos[2], 24)


class TestListFlag(unittest.TestCase):
    def test_list_exits_0_and_prints_to_stdout(self):
        out = StringIO()
        with patch("sys.argv", ["fractal", "--list"]), \
             patch("fractal_cli.main.list_fractals", return_value="Mandelbrot Set"), \
             patch("sys.stdout", out), \
             self.assertRaises(SystemExit) as cm:
            main()
        self.assertEqual(cm.exception.code, 0)
        self.assertIn("Mandelbrot Set", out.getvalue())

    def test_list_bypasses_size_guard(self):
        with patch("sys.argv", ["fractal", "--list"]), \
             patch("fractal_cli.main.list_fractals", return_value="x"), \
             patch("shutil.get_terminal_size", return_value=MagicMock(columns=10, lines=5)):
            with self.assertRaises(SystemExit) as cm:
                main()
        self.assertEqual(cm.exception.code, 0)


class TestNoMatchError(unittest.TestCase):
    def test_no_match_exits_1_writes_stderr_not_stdout(self):
        err = StringIO()
        out = StringIO()
        with patch("sys.argv", ["fractal", "-f", "xyz"]), \
             patch("fractal_cli.main.resolve", side_effect=NoMatchError("Error: no match.\nAvailable fractals:\n  Mandelbrot Set")), \
             patch("sys.stderr", err), \
             patch("sys.stdout", out), \
             self.assertRaises(SystemExit) as cm:
            main()
        self.assertEqual(cm.exception.code, 1)
        self.assertIn("Error", err.getvalue())
        self.assertEqual(out.getvalue(), "")


if __name__ == "__main__":
    unittest.main()
