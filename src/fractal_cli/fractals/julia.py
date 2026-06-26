class JuliaSet:
    _C = complex(-0.7, 0.27)
    _MAX_ITER = 256

    def render(self, cols: int, rows: int) -> list[list[float]]:
        c = self._C
        max_iter = self._MAX_ITER
        grid = []
        for row in range(rows):
            y = -1.0 + row / max(rows - 1, 1) * 2.0
            line = []
            for col in range(cols):
                x = -1.5 + col / max(cols - 1, 1) * 3.0
                z = complex(x, y)
                for i in range(max_iter):
                    if z.real * z.real + z.imag * z.imag > 4.0:
                        line.append(min(i / max_iter, 1.0))
                        break
                    z = z * z + c
                else:
                    line.append(0.0)
            grid.append(line)
        return grid
