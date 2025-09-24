def main():
    try:
        max_iter = int(input("Enter number of iterations (e.g., 40): "))
    except ValueError:
        print("Invalid input. Using default: 40")
        max_iter = 40

    charset = " .,-:;i+hHM$*#@"
    for y in range(-20, 20):
        for x in range(-40, 20):
            a = x / 10.0
            b = y / 10.0
            c = a + b * 1j
            z = 0
            for i in range(max_iter):
                z = z * z + c
                if abs(z) > 2:
                    break
            print(charset[i % len(charset)], end='')
        print()

    input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()
