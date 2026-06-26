import time
import unittest

from fractal_cli.fractals.mandelbrot import MandelbrotSet


class TestMandelbrotShape(unittest.TestCase):
    def setUp(self):
        self.m = MandelbrotSet()

    def test_render_returns_correct_row_count(self):
        grid = self.m.render(80, 24)
        self.assertEqual(len(grid), 24)

    def test_render_returns_correct_col_count(self):
        grid = self.m.render(80, 24)
        for row in grid:
            self.assertEqual(len(row), 80)

    def test_all_values_in_unit_range(self):
        grid = self.m.render(40, 20)
        for r, row in enumerate(grid):
            for c, val in enumerate(row):
                self.assertGreaterEqual(val, 0.0, f"grid[{r}][{c}] = {val} < 0")
                self.assertLessEqual(val, 1.0, f"grid[{r}][{c}] = {val} > 1")


class TestMandelbrotVisualQuality(unittest.TestCase):
    def test_at_least_4_distinct_float_values(self):
        m = MandelbrotSet()
        grid = m.render(80, 24)
        flat = [v for row in grid for v in row]
        # Bucket into 10 bins to count distinct intensity regions
        buckets = set(int(v * 9) for v in flat)
        self.assertGreaterEqual(len(buckets), 4, f"Only {len(buckets)} distinct intensity buckets")

    def test_has_interior_points(self):
        """Classic Mandelbrot has a large interior — should have many 0.0 values."""
        m = MandelbrotSet()
        grid = m.render(80, 24)
        interior = sum(1 for row in grid for v in row if v == 0.0)
        self.assertGreater(interior, 0, "No interior (0.0) points found — math may be wrong")

    def test_has_exterior_points(self):
        """Exterior points (escape-time > 0) exist throughout the grid."""
        m = MandelbrotSet()
        grid = m.render(80, 24)
        exterior = sum(1 for row in grid for v in row if v > 0.5)
        self.assertGreater(exterior, 0, "No exterior points found")


class TestMandelbrotPerformance(unittest.TestCase):
    def test_renders_80x24_in_under_3_seconds(self):
        m = MandelbrotSet()
        start = time.monotonic()
        m.render(80, 24)
        elapsed = time.monotonic() - start
        self.assertLess(elapsed, 3.0, f"Render took {elapsed:.2f}s — exceeds 3s budget")

    def test_renders_40x10_minimum_terminal_size(self):
        m = MandelbrotSet()
        start = time.monotonic()
        grid = m.render(40, 10)
        elapsed = time.monotonic() - start
        self.assertEqual(len(grid), 10)
        self.assertEqual(len(grid[0]), 40)
        self.assertLess(elapsed, 3.0, f"Render at 40x10 took {elapsed:.2f}s — exceeds 3s budget")


class TestMandelbrotArchitecture(unittest.TestCase):
    def test_no_project_internal_imports(self):
        import ast
        import pathlib
        src = pathlib.Path(__file__).parents[1] / "src/fractal_cli/fractals/mandelbrot.py"
        tree = ast.parse(src.read_text())
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    self.assertFalse(
                        alias.name.startswith("fractal_cli"),
                        f"Illegal internal import in mandelbrot.py: {alias.name}"
                    )
            elif isinstance(node, ast.ImportFrom) and node.module:
                self.assertFalse(
                    node.module.startswith("fractal_cli"),
                    f"Illegal internal import in mandelbrot.py: {node.module}"
                )


if __name__ == "__main__":
    unittest.main()
