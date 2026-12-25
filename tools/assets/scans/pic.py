"""Quick orthographic pictures of a mesh, for checking by eye: painter's algorithm, no Blender."""
import numpy as np, cv2


def pic(V, F, az=0, size=(700, 1000), centre=(0, .9, 0), height=1.9, col=None, marks=None, lines=None, back=False):
    """az 0 = from the front (camera at -Z), 90 = from the person's right. col: per face BGR 0..1. marks: {name: point}"""
    r = np.radians(az); d = np.array([np.sin(r), 0, -np.cos(r)]); x = np.array([-np.cos(r), 0, -np.sin(r)]); k = size[1] / height     # d points at the camera
    P = V - np.array(centre); S = np.c_[P @ x, -P[:, 1]] * k + np.array(size) / 2; D = P @ d; T = V[F]; N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
    f = N @ d; im = np.full((size[1], size[0], 3), 40, np.uint8); L = np.clip(.25 + .5 * np.clip(f, 0, 1) + .35 * np.clip(N @ np.array([.3, .8, -.5]) , 0, 1), 0, 1); L[f < 0] *= .5
    c = (np.full((len(F), 3), .8) if col is None else col) * L[:, None] * 255; o = np.argsort(D[F].mean(1)); q = np.round(S[F] * 16).astype(np.int32)
    for i in o:
        if f[i] > 0 or back: cv2.fillConvexPoly(im, q[i], c[i].tolist(), cv2.LINE_8, 4)
    pt = lambda p: tuple(int(v) for v in (np.array([(np.array(p) - centre) @ x, -(p[1] - centre[1])]) * k + np.array(size) / 2))
    for a, b in (lines or []): cv2.line(im, pt(marks[a]), pt(marks[b]), (0, 200, 255), 1, cv2.LINE_AA)
    for n, p in (marks or {}).items(): cv2.circle(im, pt(p), 4, (0, 0, 255), -1, cv2.LINE_AA)
    return im


def sheet(path, *ims): cv2.imwrite(path, np.hstack(ims), [cv2.IMWRITE_JPEG_QUALITY, 90])
