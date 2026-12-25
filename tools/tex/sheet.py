"""PY tools/tex/sheet.py out.jpg cols files...   joins renders (same size) with their names"""
import sys, os, cv2, numpy as np
o, w, f = sys.argv[1], int(sys.argv[2]), sys.argv[3:]; I = [cv2.imread(x) for x in f]; h0, w0 = I[0].shape[:2]; I = [cv2.resize(i, (w0, h0)) for i in I]
for i, x in zip(I, f): cv2.putText(i, os.path.basename(x)[:-4], (8, 20), 0, .6, (0, 0, 0), 3, cv2.LINE_AA); cv2.putText(i, os.path.basename(x)[:-4], (8, 20), 0, .6, (255, 255, 255), 1, cv2.LINE_AA)
while len(I) % w: I.append(np.zeros_like(I[0]))
cv2.imwrite(o, np.vstack([np.hstack(I[k:k + w]) for k in range(0, len(I), w)]), [1, 84])
