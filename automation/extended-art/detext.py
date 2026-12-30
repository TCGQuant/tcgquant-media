"""Removes card text that sits on top of the artwork inside given boxes: finds the thin letter strokes (dark fill + pale outline) and fills them from the surrounding art.
Classical fill only (OpenCV inpaint); nothing is generated. detext(img_bgr, boxes) -> img_bgr"""
import numpy as np, cv2
def detext(img, boxes, k=13, thr=26, grow=2, rad=4):
    out = img.copy(); mask = np.zeros(img.shape[:2], np.uint8)
    med = cv2.medianBlur(img, 2 * (k // 2) + 1); med = cv2.medianBlur(med, 2 * (k // 2) + 1)
    diff = np.abs(img.astype(np.int16) - med.astype(np.int16)).max(axis=2)
    for x0, y0, x1, y1 in boxes: mask[y0:y1, x0:x1] = (diff[y0:y1, x0:x1] > thr).astype(np.uint8) * 255
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)); mask = cv2.dilate(mask, np.ones((2 * grow + 1, 2 * grow + 1), np.uint8))
    return cv2.inpaint(out, mask, rad, cv2.INPAINT_TELEA), mask
if __name__ == "__main__":
    import sys
    img = cv2.imread("raw/latias.png"); boxes = [(380, 592, 612, 630), (600, 672, 690, 722), (540, 720, 612, 756)]
    o, m = detext(img, boxes); x0, y0, x1, y1 = 360, 540, 734, 780
    cv2.imwrite("detext_test.jpg", np.hstack([img[y0:y1, x0:x1], o[y0:y1, x0:x1]]), [cv2.IMWRITE_JPEG_QUALITY, 93])
    img = cv2.imread("raw/mewtwo.png"); boxes = [(225, 505, 400, 560), (55, 558, 690, 618), (225, 640, 520, 690), (55, 688, 460, 718)]
    o, m = detext(img, boxes); x0, y0, x1, y1 = 180, 480, 560, 730
    cv2.imwrite("detext_test2.jpg", np.hstack([img[y0:y1, x0:x1], o[y0:y1, x0:x1]]), [cv2.IMWRITE_JPEG_QUALITY, 93])
