"""Draufsicht-QS: Silhouetten-IoU und Farbzonen-ΔE zwischen Rendering und Sprite."""
import numpy as np
from PIL import Image


def _lab(rgb):
    c = rgb / 255.0
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ M.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    L = 116 * f[..., 1] - 16
    a = 500 * (f[..., 0] - f[..., 1])
    b = 200 * (f[..., 1] - f[..., 2])
    return np.stack([L, a, b], -1)


def crop_alpha(im):
    im = im.convert("RGBA")
    return im.crop(im.getchannel("A").getbbox())


def compare(render_path, ref_img, grid=(16, 8)):
    """IoU (Masken nach Bounding-Box ausgerichtet) und mittleres ΔE76 auf einem Raster."""
    ref = crop_alpha(ref_img)
    ren = crop_alpha(Image.open(render_path)).resize(ref.size, Image.NEAREST)
    a = np.array(ref).astype(float)
    b = np.array(ren).astype(float)
    ma, mb = a[..., 3] > 0, b[..., 3] > 127
    iou = (ma & mb).sum() / max(1, (ma | mb).sum())
    both = ma & mb
    la, lb = _lab(a[..., :3]), _lab(b[..., :3])
    H, W = ma.shape
    gx, gy = grid
    des = []
    for j in range(gy):
        for i in range(gx):
            sl = (slice(j * H // gy, (j + 1) * H // gy), slice(i * W // gx, (i + 1) * W // gx))
            m = both[sl]
            if m.sum() < 2:
                continue
            ca = la[sl][m].mean(0)
            cb = lb[sl][m].mean(0)
            des.append(float(np.linalg.norm(ca - cb)))
    return {"iou": round(float(iou), 4), "delta_e_mean": round(float(np.mean(des)), 2),
            "delta_e_p90": round(float(np.percentile(des, 90)), 2), "cells": len(des)}
