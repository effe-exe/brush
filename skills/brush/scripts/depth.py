"""How far away is everything in a photo? python depth.py photo.jpg  writes photo_depth.npy (0 far, 1 near) and photo_depth.png to look at.
Uses MiDaS v2.1 small (MIT licence, github.com/isl-org/MiDaS), no graphics card needed. The first time it downloads the model (about 65 MB) next to this file.
Needs: pip install onnxruntime"""
import os, sys, urllib.request
import numpy as np
from PIL import Image, ImageOps

URL = "https://github.com/isl-org/MiDaS/releases/download/v2_1/model-small.onnx"
MODEL = os.environ.get("MIDAS") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "midas-small.onnx")


def estimate(image):
    import onnxruntime as ort
    if not os.path.exists(MODEL): urllib.request.urlretrieve(URL, MODEL + ".part"); os.replace(MODEL + ".part", MODEL)
    s = ort.InferenceSession(MODEL, providers=["CPUExecutionProvider"]); i = s.get_inputs()[0]
    x = (np.asarray(image.convert("RGB").resize((256, 256), Image.BICUBIC), np.float32) / 255 - [.485, .456, .406]) / [.229, .224, .225]
    d = s.run(None, {i.name: x.transpose(2, 0, 1)[None].astype(np.float32)})[0].squeeze(); return (d - d.min()) / max(1e-6, d.max() - d.min())


if __name__ == "__main__":
    for f in sys.argv[1:]:
        im = ImageOps.exif_transpose(Image.open(f)); d = estimate(im); name = os.path.splitext(f)[0] + "_depth"
        np.save(name + ".npy", d); Image.fromarray((d * 255).astype("uint8")).resize(im.size, Image.BICUBIC).save(name + ".png"); print(name + ".npy")
