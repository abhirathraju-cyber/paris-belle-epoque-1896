"""Where each piece of MakeHuman's 2048 skin goes in our 1024 cell. Four cells make the 2048 skin atlas:
0 man, 1 old or weathered man, 2 young woman and child, 3 older woman."""
import numpy as np
MIR = 2304.0        # left hand mirrors onto the right one: x' = MIR - x
MIRT = 1560.0       # torso and arms mirror about x = 780
#        source box x0 x1 y0 y1        stops: source x -> cell x ; source y -> cell y
P = {
 'head': ((1290, 2048, 360, 1750), ([1290, 1560, 2048], [0, 92, 624]), ([360, 700, 1410, 1750], [0, 180, 844, 1024])),
 'hand': ((738, 1142, 1630, 2040), ([738, 1142], [628, 1022]), ([1630, 2040], [2, 402])),
 'neck': ((520, 1040, 40, 345), ([520, 1040], [628, 1022]), ([40, 345], [408, 642])),
 'arm':  ((1235, 1548, 240, 505), ([1235, 1548], [628, 936]), ([240, 505], [648, 910])),
}


def piece_of(px, py):
    """name of the piece per source pixel (after mirroring) and the mirrored x"""
    x = px.copy(); n = np.full(len(px), -1); keys = list(P)
    m = (px < 330) & (py < 520); x[m] = MIRT - px[m]                    # right arm -> left arm
    m = (px > 1152) & (px < 1575) & (py > 1625); x[m] = MIR - px[m]     # left hand -> right hand
    for i, k in enumerate(keys):
        a, b, c, d = P[k][0]; n[(x >= a) & (x <= b) & (py >= c) & (py <= d) & (n < 0)] = i
    return n, x


def remap(uv, cell):
    """MakeHuman uv (v up) -> atlas uv for glTF (v down)"""
    px, py = uv[:, 0] * 2048, (1 - uv[:, 1]) * 2048
    n, x = piece_of(px, py); out = np.zeros_like(uv)
    for i, k in enumerate(P):
        m = n == i; _, (a, b), (c, d) = P[k]
        out[m, 0] = np.interp(x[m], a, b); out[m, 1] = np.interp(py[m], c, d)
    out = (out + [1024 * (cell % 2), 1024 * (cell // 2)]) / 2048
    return out, n
