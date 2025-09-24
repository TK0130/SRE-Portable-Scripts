import sys
import os
import struct

# Setup for portable import of qrcode from local libs
script_dir = os.path.dirname(os.path.abspath(__file__))
libs_path = os.path.join(script_dir, 'libs')
sys.path.insert(0, libs_path)

import qrcode
from qrcode.constants import ERROR_CORRECT_L, ERROR_CORRECT_M, ERROR_CORRECT_Q, ERROR_CORRECT_H

def save_as_bmp(matrix, filename="qr_output.bmp", scale=10):
    height = len(matrix)
    width = len(matrix[0])
    bmp_width = width * scale
    bmp_height = height * scale
    row_padding = (4 - (bmp_width % 4)) % 4

    # BMP header
    file_size = 54 + (bmp_width + row_padding) * bmp_height
    header = bytearray()

    # Bitmap file header
    header.extend(b'BM')
    header.extend(struct.pack('<I', file_size))  # File size
    header.extend(b'\x00\x00')  # Reserved
    header.extend(b'\x00\x00')  # Reserved
    header.extend(struct.pack('<I', 54))  # Offset to pixel data

    # DIB header (BITMAPINFOHEADER)
    header.extend(struct.pack('<I', 40))  # Header size
    header.extend(struct.pack('<i', bmp_width))   # Width
    header.extend(struct.pack('<i', bmp_height))  # Height (positive = bottom-up)
    header.extend(struct.pack('<H', 1))   # Planes
    header.extend(struct.pack('<H', 24))  # Bits per pixel
    header.extend(struct.pack('<I', 0))   # Compression (none)
    header.extend(struct.pack('<I', 0))   # Image size (can be 0 for BI_RGB)
    header.extend(struct.pack('<I', 2835))  # X pixels per meter (72 DPI)
    header.extend(struct.pack('<I', 2835))  # Y pixels per meter
    header.extend(struct.pack('<I', 0))  # Colors in palette
    header.extend(struct.pack('<I', 0))  # Important colors

    # Pixel data (bottom to top)
    pixels = bytearray()
    for row in reversed(matrix):
        for _ in range(scale):
            for pixel in row:
                color = b'\x00\x00\x00' if pixel else b'\xFF\xFF\xFF'  # black or white
                pixels.extend(color * scale)
            pixels.extend(b'\x00' * row_padding)

    # Write to file
    with open(filename, 'wb') as f:
        f.write(header)
        f.write(pixels)

def choose_error_correction():
    """
    Ask the user for an error-correction level and return the qrcode constant.
    Levels:
      L ≈ 7%    M ≈ 15%    Q ≈ 25%    H ≈ 30%
    """
    print("Choose error-correction (redundancy) level [L≈7%/M≈15%/Q≈25%/H≈30%]. Default: M (≈15%)")
    level = input("Level: ").strip().upper() or "M"

    mapping = {
        "L": ERROR_CORRECT_L,
        "M": ERROR_CORRECT_M,
        "Q": ERROR_CORRECT_Q,
        "H": ERROR_CORRECT_H,
    }
    if level not in mapping:
        print("Unrecognized level. Falling back to M.")
        level = "M"
    return mapping[level], level

def generate_qr():
    # --- Collect multi-line text ---
    print("Enter text for the QR code (multiple lines allowed).")
    print("Press Enter on an empty line to finish.\n")

    lines = []
    while True:
        try:
            line = input()
        except EOFError:
            break
        if line == "":
            break
        lines.append(line)

    data = "\n".join(lines)

    # --- Choose redundancy level ---
    ec_value, ec_label = choose_error_correction()

    # Create and build the QR
    qr = qrcode.QRCode(
        version=None,            # let library pick best version
        error_correction=ec_value,
        box_size=10,             # irrelevant for our BMP writer, but OK to keep
        border=2
    )
    qr.add_data(data)
    qr.make(fit=True)

    # ASCII preview
    print(f"\nUsing error-correction level: {ec_label}")
    qr.print_ascii(invert=True)

    # Save BMP image
    matrix = qr.get_matrix()
    save_as_bmp(matrix, "qr_output.bmp", scale=10)

    print("\nQR Code saved as qr_output.bmp")

if __name__ == "__main__":
    generate_qr()
    input("\nPress Enter to exit...")
