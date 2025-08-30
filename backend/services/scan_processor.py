import numpy as np
import pandas as pd
import os
import cv2

def process_scan(file_path, threshold=2.0, output_dir="data/output", flip_transparency_slices=[]):
    # Read CSV into numpy
    rawscan = pd.read_csv(file_path, header=None).values

    # Extract dimensions
    row = int(rawscan[-1, 0])
    col = int(rawscan[-1, 1])
    pts = rawscan.shape[1] - 2
    cscan = np.zeros((row, col, pts))

    # Build cscan matrix (absolute value, skip first 2 cols)
    for j in range(col):
        for i in range(row):
            cscan[i, j, :] = np.abs(rawscan[i + (j * row), 2:])

    # Ensure output dir exists
    os.makedirs(output_dir, exist_ok=True)
    rows, cols, depth = cscan.shape
    output_files = []

    # Process each slice
    for k in range(depth):
        slice_img = cscan[:, :, k]
        slice_img[slice_img < threshold] = 0

        # Create transparency mask
        if (k+1) in flip_transparency_slices:  # MATLAB slices are 1-indexed
            alpha = np.where(slice_img == 0, 255, 0).astype(np.uint8)  # flipped
        else:
            alpha = np.where(slice_img > 0, 255, 0).astype(np.uint8)

        # Create blank RGB image
        img = np.zeros((rows, cols, 3), dtype=np.uint8)

        # Combine RGB + alpha into RGBA
        rgba = np.dstack((img, alpha))

        # Save as PNG with alpha
        filename = os.path.join(output_dir, f"slice_{k+1}.png")  # 1-based naming like MATLAB
        cv2.imwrite(filename, rgba)

        output_files.append(filename)

    return output_files
