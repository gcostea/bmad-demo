import argparse
import random
import shutil
import sys

from fractal_cli.registry import REGISTRY, NoMatchError, list_fractals, resolve
from fractal_cli.renderer import render_to_terminal


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="fractal",
        description="Render ASCII fractals in your terminal.",
    )
    parser.add_argument("-f", metavar="QUERY", help="Select fractal by partial name match")
    parser.add_argument("--list", action="store_true", help="List all available fractals")
    args = parser.parse_args()

    if args.list:
        print(list_fractals())
        sys.exit(0)

    if args.f:
        try:
            fractal_cls = resolve(args.f)
        except NoMatchError as exc:
            print(str(exc), file=sys.stderr)
            sys.exit(1)
        name = next((k for k, v in REGISTRY.items() if v is fractal_cls), None)
        if name is None:
            print("Error: resolved fractal class not found in REGISTRY.", file=sys.stderr)
            sys.exit(1)
    else:
        name, fractal_cls = random.choice(list(REGISTRY.items()))

    size = shutil.get_terminal_size(fallback=(80, 24))
    cols, rows = size.columns, size.lines

    if cols < 40 or rows < 10:
        print(
            f"Error: terminal too small ({cols}x{rows}); minimum is 40x10.",
            file=sys.stderr,
        )
        sys.exit(1)

    render_to_terminal(fractal_cls(), cols, rows, name)


if __name__ == "__main__":
    main()
