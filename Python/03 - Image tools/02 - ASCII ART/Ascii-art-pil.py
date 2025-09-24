from PIL import Image

ASCII_CHARS = "@%#*+=-:. "

def resize(image, new_width=100):
    w, h = image.size
    ratio = h / w / 1.65
    return image.resize((new_width, int(new_width * ratio)))

def grayify(image):
    return image.convert("L")

def pixels_to_ascii(image):
    pixels = image.getdata()
    return ''.join(ASCII_CHARS[pixel // 25] for pixel in pixels)

def main(path):
    try:
        image = Image.open(path)
    except:
        print("Could not open image.")
        return

    image = resize(grayify(image))
    ascii_str = pixels_to_ascii(image)
    width = image.width
    print("\n".join(ascii_str[i:i+width] for i in range(0, len(ascii_str), width)))

if __name__ == "__main__":
    import sys
    if len(sys.argv) != 2:
        print("Usage: python ascii_art.py <image_path>")
    else:
        main(sys.argv[1])
