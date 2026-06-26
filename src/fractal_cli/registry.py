import difflib

from fractal_cli.fractals.barnsley_fern import BarnsleyFern
from fractal_cli.fractals.burning_ship import BurningShip
from fractal_cli.fractals.dragon_curve import DragonCurve
from fractal_cli.fractals.hilbert import HilbertCurve
from fractal_cli.fractals.julia import JuliaSet
from fractal_cli.fractals.koch_snowflake import KochSnowflake
from fractal_cli.fractals.lorenz import LorenzAttractor
from fractal_cli.fractals.mandelbrot import MandelbrotSet
from fractal_cli.fractals.newton import NewtonFractal
from fractal_cli.fractals.sierpinski import SierpinskiTriangle

REGISTRY: dict[str, type] = {
    "Barnsley Fern": BarnsleyFern,
    "Burning Ship": BurningShip,
    "Dragon Curve": DragonCurve,
    "Hilbert Curve": HilbertCurve,
    "Julia Set": JuliaSet,
    "Koch Snowflake": KochSnowflake,
    "Lorenz Attractor": LorenzAttractor,
    "Mandelbrot Set": MandelbrotSet,
    "Newton Fractal": NewtonFractal,
    "Sierpinski Triangle": SierpinskiTriangle,
}


class NoMatchError(Exception):
    pass


def list_fractals() -> str:
    return "\n".join(sorted(REGISTRY.keys()))


def resolve(query: str) -> type:
    names = sorted(REGISTRY.keys())
    lowered = [n.lower() for n in names]
    matches = difflib.get_close_matches(query.lower(), lowered, n=1, cutoff=0.4)
    if not matches:
        available = "\n  ".join(names)
        raise NoMatchError(
            f"Error: no fractal matching '{query}'.\nAvailable fractals:\n  {available}"
        )
    matched_lower = matches[0]
    for name in names:
        if name.lower() == matched_lower:
            return REGISTRY[name]
    raise NoMatchError(f"Error: no fractal matching '{query}'.")
