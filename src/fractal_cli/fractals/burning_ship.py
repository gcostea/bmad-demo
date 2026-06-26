class BurningShip:
    _MAX_ITER = 256

    def render(self, cols: int, rows: int) -> list[list[float]]:
        max_iter = self._MAX_ITER
        grid = []
        for row in range(rows):
            y = 0.5 - row / max(rows - 1, 1) * 2.5
            line = []
            for col in range(cols):
                x = -2.5 + col / max(cols - 1, 1) * 4.0
                c = complex(x, y)
                z = 0j
                for i in range(max_iter):
                    if z.real * z.real + z.imag * z.imag > 4.0:
                        line.append(min(i / max_iter, 1.0))
                        break
                    z = complex(abs(z.real), abs(z.imag))
                    z = z * z + c
                else:
                    line.append(0.0)
            grid.append(line)
        return grid
