#!/usr/bin/env python3
"""Natural skin retouch + soft background blur for talking-head footage.

Usage:
  python3 retouch.py in.mp4 out.mp4 [--models DIR] [--frame SEC --png out.png]

- Skin: mediapipe multiclass segmenter (face-skin class) minus eyes, brows and lips
  (face landmarker). Edge-preserving smoothing evens out spots, then fine texture is
  added back so pores stay visible (no plastic look).
- Background: softly blurred (depth-of-field look) using the segmenter's background class.
Video only; audio is copied from the input.
"""
import argparse, subprocess, sys
import cv2
import numpy as np
import mediapipe as mp
mpt = mp.tasks
vision = mp.tasks.vision

LEFT_EYE = [33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246]
RIGHT_EYE = [362, 382, 381, 380, 374, 373, 390, 249, 263, 466, 388, 387, 386, 385, 384, 398]
LEFT_BROW = [70, 63, 105, 66, 107, 55, 65, 52, 53, 46]
RIGHT_BROW = [300, 293, 334, 296, 336, 285, 295, 282, 283, 276]
LIPS = [61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291, 409, 270, 269, 267, 0, 37, 39, 40, 185]
NOSTRILS = [98, 97, 2, 326, 327, 294, 278, 344, 440, 275, 4, 45, 220, 115, 48, 64]

SKIN_STRENGTH = 0.8   # how much of the smoothed skin replaces the original
TEXTURE_BACK = 0.55   # fine detail added back on top of the smoothing
BG_SIGMA = 9          # background blur
EMA = 0.6             # temporal smoothing of masks (higher = steadier)


def build(models):
    seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
        base_options=mpt.BaseOptions(model_asset_path=f"{models}/multiclass.tflite"),
        running_mode=vision.RunningMode.VIDEO, output_confidence_masks=True))
    lm = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
        base_options=mpt.BaseOptions(model_asset_path=f"{models}/face_landmarker.task"),
        running_mode=vision.RunningMode.VIDEO, num_faces=1))
    return seg, lm


class Retoucher:
    def __init__(self, models):
        self.seg, self.lm = build(models)
        self.skin_prev = None
        self.bg_prev = None

    def process(self, bgr, ts_ms):
        h, w = bgr.shape[:2]
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        img = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        masks = self.seg.segment_for_video(img, ts_ms).confidence_masks
        bg = cv2.resize(masks[0].numpy_view().squeeze(), (w, h))
        skin = cv2.resize(masks[3].numpy_view().squeeze(), (w, h))  # face-skin

        excl = np.zeros((h, w), np.uint8)
        res = self.lm.detect_for_video(img, ts_ms)
        if res.face_landmarks:
            pts = np.array([(p.x * w, p.y * h) for p in res.face_landmarks[0]], np.int32)
            for idx in (LEFT_EYE, RIGHT_EYE, LEFT_BROW, RIGHT_BROW, LIPS, NOSTRILS):
                cv2.fillConvexPoly(excl, cv2.convexHull(pts[idx]), 255)
            excl = cv2.dilate(excl, np.ones((9, 9), np.uint8))
        excl = cv2.GaussianBlur(excl, (0, 0), 5).astype(np.float32) / 255

        skin = np.clip(skin * (1 - excl), 0, 1)
        skin = cv2.GaussianBlur(skin, (0, 0), 4)
        bg = cv2.GaussianBlur(bg, (0, 0), 3)
        if self.skin_prev is not None:
            skin = EMA * self.skin_prev + (1 - EMA) * skin
            bg = EMA * self.bg_prev + (1 - EMA) * bg
        self.skin_prev, self.bg_prev = skin, bg

        f = bgr.astype(np.float32)
        low = cv2.bilateralFilter(bgr, 0, 38, 7)
        low = cv2.bilateralFilter(low, 0, 30, 5).astype(np.float32)
        detail = f - cv2.GaussianBlur(f, (0, 0), 1.1)
        smooth = low + TEXTURE_BACK * detail
        a = (SKIN_STRENGTH * skin)[..., None]
        out = f * (1 - a) + smooth * a

        blurred = cv2.GaussianBlur(out, (0, 0), BG_SIGMA)
        b = np.clip(bg * 1.1, 0, 1)[..., None]
        out = out * (1 - b) + blurred * b
        return np.clip(out, 0, 255).astype(np.uint8)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("dst")
    ap.add_argument("--models", default="/tmp/claude-0/models")
    ap.add_argument("--frame", type=float); ap.add_argument("--png")
    a = ap.parse_args()
    cap = cv2.VideoCapture(a.src)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    w, h = int(cap.get(3)), int(cap.get(4))
    r = Retoucher(a.models)
    if a.frame is not None:
        start = max(0, int((a.frame - 1.0) * fps))
        cap.set(cv2.CAP_PROP_POS_FRAMES, start)
        n = int(1.0 * fps) + 1
        for i in range(n):
            ok, fr = cap.read()
            out = r.process(fr, int((start + i) * 1000 / fps))
        cv2.imwrite(a.png, np.hstack([fr, out]))
        return
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
                            "-i", a.src, "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p",
                            "-c:a", "copy", a.dst], stdin=subprocess.PIPE)
    i = 0
    while True:
        ok, fr = cap.read()
        if not ok:
            break
        enc.stdin.write(r.process(fr, int(i * 1000 / fps)).tobytes())
        i += 1
        if i % 300 == 0:
            print("frames", i, file=sys.stderr, flush=True)
    enc.stdin.close(); enc.wait()


if __name__ == "__main__":
    main()
