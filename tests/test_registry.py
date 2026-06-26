import unittest

from fractal_cli.registry import REGISTRY, NoMatchError, list_fractals, resolve


EXPECTED_NAMES = sorted([
    "Barnsley Fern",
    "Burning Ship",
    "Dragon Curve",
    "Hilbert Curve",
    "Julia Set",
    "Koch Snowflake",
    "Lorenz Attractor",
    "Mandelbrot Set",
    "Newton Fractal",
    "Sierpinski Triangle",
])


class TestRegistry(unittest.TestCase):
    def test_registry_has_exactly_10_entries(self):
        self.assertEqual(len(REGISTRY), 10)

    def test_registry_has_all_expected_names(self):
        self.assertEqual(sorted(REGISTRY.keys()), EXPECTED_NAMES)

    def test_registry_values_are_classes(self):
        for name, cls in REGISTRY.items():
            self.assertIsInstance(cls, type, f"{name} value is not a class")


class TestListFractals(unittest.TestCase):
    def test_returns_10_lines_sorted(self):
        output = list_fractals()
        lines = output.splitlines()
        self.assertEqual(len(lines), 10)
        self.assertEqual(lines, EXPECTED_NAMES)

    def test_no_ansi_codes(self):
        output = list_fractals()
        self.assertNotIn("\033[", output)


class TestResolve(unittest.TestCase):
    def test_resolve_mand_returns_mandelbrot(self):
        from fractal_cli.fractals.mandelbrot import MandelbrotSet
        self.assertIs(resolve("mand"), MandelbrotSet)

    def test_resolve_case_insensitive(self):
        from fractal_cli.fractals.julia import JuliaSet
        self.assertIs(resolve("JULIA"), JuliaSet)

    def test_resolve_exact_name(self):
        from fractal_cli.fractals.mandelbrot import MandelbrotSet
        self.assertIs(resolve("Mandelbrot Set"), MandelbrotSet)

    def test_resolve_no_match_raises_no_match_error(self):
        with self.assertRaises(NoMatchError) as cm:
            resolve("xyz_no_match_at_all")
        msg = str(cm.exception)
        self.assertIn("Error:", msg)
        for name in EXPECTED_NAMES:
            self.assertIn(name, msg)

    def test_resolve_no_match_lists_all_names(self):
        with self.assertRaises(NoMatchError) as cm:
            resolve("zzzzzzz")
        msg = str(cm.exception)
        for name in EXPECTED_NAMES:
            self.assertIn(name, msg)


class TestStubRender(unittest.TestCase):
    def test_all_stubs_implement_render(self):
        for name, cls in REGISTRY.items():
            instance = cls()
            grid = instance.render(10, 5)
            self.assertEqual(len(grid), 5, f"{name}: expected 5 rows")
            self.assertEqual(len(grid[0]), 10, f"{name}: expected 10 cols")
            for row in grid:
                for val in row:
                    self.assertGreaterEqual(val, 0.0, f"{name}: value < 0")
                    self.assertLessEqual(val, 1.0, f"{name}: value > 1")


if __name__ == "__main__":
    unittest.main()
