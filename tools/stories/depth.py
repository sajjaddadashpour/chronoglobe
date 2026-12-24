"""Prepare a picture for a moving film shot: resize it and work out its depth.

  python3 tools/stories/depth.py PICTURE OUT_NAME MIDAS.onnx [WIDTH]

Writes OUT_NAME.jpg and OUT_NAME-depth.jpg (light is near). Needs opencv-python-headless, onnxruntime and
the small MiDaS 2.1 model (MIT, https://github.com/isl-org/MiDaS/releases/tag/v2_1, model-small.onnx or
model-f6b98070.onnx). Do not use this on photos of real people.
"""
import sys

import cv2
import numpy as np
import onnxruntime

picture, out, model = sys.argv[1:4]
width = int(sys.argv[4]) if len(sys.argv) > 4 else 2400
image = cv2.imread(picture)
high, wide = image.shape[:2]
if wide > width:
    image = cv2.resize(image, (width, round(high * width / wide)), interpolation=cv2.INTER_AREA)
cv2.imwrite(out + '.jpg', image, [cv2.IMWRITE_JPEG_QUALITY, 80, cv2.IMWRITE_JPEG_PROGRESSIVE, 1])

session = onnxruntime.InferenceSession(model)
entry = session.get_inputs()[0]
size = entry.shape[2] if isinstance(entry.shape[2], int) else 384
x = cv2.resize(image, (size, size), interpolation=cv2.INTER_AREA)[..., ::-1] / 255
x = ((x - [.485, .456, .406]) / [.229, .224, .225]).transpose(2, 0, 1)[None].astype(np.float32)
depth = session.run(None, {entry.name: x})[0].squeeze()
low, top = np.percentile(depth, [1, 99])
depth = cv2.resize(np.clip((depth - low) / (top - low), 0, 1), (512, round(512 * high / wide)), interpolation=cv2.INTER_CUBIC)
# Near things spread a little, so that a camera move stretches the background and not the subject.
depth = cv2.GaussianBlur(cv2.dilate(depth, np.ones((7, 7))), (0, 0), 2.2)
cv2.imwrite(out + '-depth.jpg', (np.clip(depth, 0, 1) * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 88])
