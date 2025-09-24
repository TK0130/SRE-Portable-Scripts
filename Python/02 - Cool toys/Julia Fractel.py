def main():
    try:
        max_iter = int(input("Enter number of iterations (e.g., 40): "))
    except ValueError:
        print("Invalid input. Using default: 40")
        max_iter = 40

    charset = " .,-:;i+hHM$*#@"
    width, height = 80, 40  # Characters
    zoom = 1.5
    cx, cy = 0.0, 0.0  # Center of view
    c = complex(-0.8, 0.156)  # Julia set constant

    for y in range(-height // 2, height // 2):
        for x in range(-width // 2, width // 2):
            zx = x / (width / zoom) + cx
            zy = y / (height / zoom) + cy
            z = complex(zx, zy)

            for i in range(max_iter):
                z = z * z + c
                if abs(z) > 2:
                    break

            char = charset[i % len(charset)]
            print(char, end="")
        print()

    input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()
