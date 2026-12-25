"""facecol.py <scan>... : the photographed colour of each face, artifacts/scans/<scan>-fc1.npy (the build uses it to tell skin, hair, cloth and felt apart)"""
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import scan
for n in sys.argv[1:]:
    V, F, U = scan.load(n); T = np.array(scan.texture(n)); h, w = T.shape[:2]; c = U.mean(1)
    np.save(os.path.join(scan.WORK, n + '-fc1.npy'), (T[np.clip(((1 - c[:, 1]) * (h - 1)).astype(int), 0, h - 1), np.clip((c[:, 0] * (w - 1)).astype(int), 0, w - 1), :3] / 255.).astype(np.float32)); print(n, len(F))
