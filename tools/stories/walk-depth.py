"""After walk.cjs: soften each shot's depth once, so edges do not tear when the camera moves, and count its pictures.
  python3 tools/stories/walk-depth.py public/stories/persepolis/shots"""
import cv2, json, numpy as np, sys
from pathlib import Path
out, count = Path(sys.argv[1]), {}
for d in sorted(p for p in out.iterdir() if p.is_dir()):
    name, shape = d.name.rsplit('-', 1)
    count.setdefault(name, {})[shape] = len(list(d.glob('[0-9]*.jpg')))
    depth, raw = d / 'depth.jpg', d / 'depth-raw.jpg'
    if depth.exists() and not raw.exists():
        depth.rename(raw)
        near = cv2.dilate(cv2.imread(str(raw), 0), np.ones((9, 9)))
        cv2.imwrite(str(depth), cv2.GaussianBlur(near, (0, 0), 4), [cv2.IMWRITE_JPEG_QUALITY, 92])
(out / 'shots.json').write_text(json.dumps(count))
