import sys, glob, numpy as np, cv2
sys.path.insert(0, "/tmp/claude-0/-home-user-slimmed-down/53c99130-536b-5075-8d31-c2afdb1cd256/scratchpad/tools")
from matte_birefnet import matte
import os; os.makedirs("r1m", exist_ok=True)
for p in sorted(glob.glob("r1/r*.png")):
    rgb = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB); a = matte(rgb)
    n, lab, st, _ = cv2.connectedComponentsWithStats((a > 0.5).astype(np.uint8))
    if n > 2:
        k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); keep = cv2.dilate((lab == k).astype(np.uint8), np.ones((25, 25), np.uint8))
        a = a * keep
    cv2.imwrite("r1m/" + os.path.basename(p), (a * 255).astype(np.uint8)); print(p, flush=True)
