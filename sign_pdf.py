#!/usr/bin/env python3
"""
Place a signature image onto a PDF by locating a reference crop image.

Usage:
    python sign_pdf.py input.pdf signature.png reference_crop.png
"""

import sys
import fitz       # PyMuPDF
import cv2
import numpy as np


DPI = 300  # Resolution to render PDF for matching


def find_region_in_pdf(doc, reference_img_path):
    """Find the page and bounding box (in PDF points) where the reference crop appears.

    Uses multi-scale matching so the reference crop can be taken at any screen
    resolution/zoom level and still match the PDF rendered at DPI.
    """
    ref = cv2.imread(reference_img_path, cv2.IMREAD_GRAYSCALE)
    if ref is None:
        print(f"Error: cannot read reference image '{reference_img_path}'", file=sys.stderr)
        sys.exit(1)

    scale = DPI / 72.0  # PDF points → pixels at DPI

    # Try rescaling the reference crop across a wide range to handle any source resolution
    test_scales = [s / 100 for s in range(25, 401, 5)]  # 0.25x … 4.0x in 5% steps

    best = {"score": -1, "page": 0, "x": 0, "y": 0, "w": 0, "h": 0}

    for page_index in range(len(doc)):
        page = doc[page_index]
        mat = fitz.Matrix(scale, scale)
        pix = page.get_pixmap(matrix=mat, colorspace=fitz.csGRAY)
        page_img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width)

        for ts in test_scales:
            new_w = max(1, int(ref.shape[1] * ts))
            new_h = max(1, int(ref.shape[0] * ts))
            if new_w > page_img.shape[1] or new_h > page_img.shape[0]:
                continue
            resized = cv2.resize(ref, (new_w, new_h), interpolation=cv2.INTER_AREA)

            result = cv2.matchTemplate(page_img, resized, cv2.TM_CCOEFF_NORMED)
            _, max_val, _, max_loc = cv2.minMaxLoc(result)

            print(f"[Page {page_index+1}] Testing scale {ts:.2f}x "
                  f"(template resized to {new_w}x{new_h} px) → match score: {max_val:.3f}")

            if max_val > best["score"]:
                best["score"] = max_val
                best["page"] = page_index
                best["x"] = max_loc[0] / scale   # pixels → PDF points
                best["y"] = max_loc[1] / scale
                best["w"] = new_w / scale
                best["h"] = new_h / scale

    if best["score"] < 0.6:
        print(f"Error: reference crop not found in PDF (best match score: {best['score']:.2f})", file=sys.stderr)
        sys.exit(1)

    print(f"Match found on page {best['page'] + 1} at ({best['x']:.1f}, {best['y']:.1f}) "
          f"size {best['w']:.1f}x{best['h']:.1f} pt  [score={best['score']:.2f}]")
    return best


def place_signature(input_pdf, signature_image, reference_crop, output_pdf):
    doc = fitz.open(input_pdf)
    region = find_region_in_pdf(doc, reference_crop)

    page = doc[region["page"]]
    rect = fitz.Rect(region["x"], region["y"],
                     region["x"] + region["w"], region["y"] + region["h"])
    page.insert_image(rect, filename=signature_image)

    doc.save(output_pdf)
    doc.close()
    print(f"Saved: {output_pdf}")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print("Usage: sign_pdf.py <input.pdf> <signature.png> <reference_crop.png>", file=sys.stderr)
        sys.exit(1)

    input_pdf      = sys.argv[1]
    signature_img  = sys.argv[2]
    reference_crop = sys.argv[3]
    output_pdf     = input_pdf.rsplit(".", 1)[0] + "_signed.pdf"

    place_signature(input_pdf, signature_img, reference_crop, output_pdf)
