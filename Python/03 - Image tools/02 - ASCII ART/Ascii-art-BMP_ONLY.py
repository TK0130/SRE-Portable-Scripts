# Define the characters from darkest to lightest
ASCII_CHARS = "@%#*+=-:. "

def read_bmp_grayscale(path="image.bmp"):
    with open(path, 'rb') as f:
        bmp = f.read()

    # Basic BMP header validation
    if bmp[0:2] != b'BM':
        raise ValueError("Not a valid BMP file.")

    pixel_data_offset = int.from_bytes(bmp[10:14], 'little')
    width = int.from_bytes(bmp[18:22], 'little')
    height = int.from_bytes(bmp[22:26], 'little')
    bits_per_pixel = int.from_bytes(bmp[28:30], 'little')
    compression = int.from_bytes(bmp[30:34], 'little')

    if bits_per_pixel != 24 or compression != 0:
        raise ValueError("Only uncompressed 24-bit BMP files are supported.")

    # Read pixel data (BMP stores rows bottom-up)
    row_size = (width * 3 + 3) & ~3  # Row padding to 4 bytes
    pixels = []
    for y in range(height):
        row = []
        row_start = pixel_data_offset + (height - 1 - y) * row_size
        for x in range(width):
            offset = row_start + x * 3
            b, g, r = bmp[offset], bmp[offset + 1], bmp[offset + 2]
            gray = int(0.3 * r + 0.59 * g + 0.11 * b)
            row.append(gray)
        pixels.append(row)
    return pixels, width, height

def resize(pixels, old_w, old_h, new_width=100):
    ratio = old_h / old_w / 1.65
    new_height = int(new_width * ratio)
    scaled = []
    for y in range(new_height):
        row = []
        for x in range(new_width):
            src_x = int(x * old_w / new_width)
            src_y = int(y * old_h / new_height)
            row.append(pixels[src_y][src_x])
        scaled.append(row)
    return scaled

def pixels_to_ascii(pixels):
    scale = len(ASCII_CHARS) - 1
    return [
        ''.join(ASCII_CHARS[int(pixel * scale / 255)] for pixel in row)
        for row in pixels
    ]

def main():
    try:
        pixels, width, height = read_bmp_grayscale("image.bmp")
    except Exception as e:
        print("Error:", e)
        return

    resized = resize(pixels, width, height)
    ascii_art = pixels_to_ascii(resized)
    print('\n'.join(ascii_art))

    input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()
