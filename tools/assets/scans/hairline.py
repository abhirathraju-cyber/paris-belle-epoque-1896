"""Where pinned-up hair begins, for the build and for the painter: metres above (+) or below (-) the hairline of each person."""
import numpy as np
LINE = {'grandmother': ((.107, -.165), [0, 30, 45, 58, 70, 85, 100, 120, 140, 180], [1.603, 1.597, 1.580, 1.551, 1.524, 1.512, 1.518, 1.488, 1.464, 1.456]),
        'midinette': ((.089, -.058), [0, 25, 40, 52, 62, 72, 85, 100, 120, 140, 180], [1.668, 1.663, 1.648, 1.622, 1.590, 1.552, 1.538, 1.535, 1.522, 1.510, 1.504])}
def above(name, P):
    (x, z), a, y = LINE[name]; t = np.degrees(np.arctan2(np.abs(P[..., 0] - x), -(P[..., 2] - z))); return P[..., 1] - np.interp(t, a, y)
