import os
import time
import math
import sys

def clear_smooth():
    # ANSI escape to move cursor to top-left without clearing screen
    print("\033[H", end='')

def enable_ansi_windows():
    # Enable ANSI escape codes on Windows (for legacy terminals)
    if os.name == "nt":
        import ctypes
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(-11)  # STD_OUTPUT_HANDLE = -11
        mode = ctypes.c_ulong()
        kernel32.GetConsoleMode(handle, ctypes.byref(mode))
        kernel32.SetConsoleMode(handle, mode.value | 0x0004)  # ENABLE_VIRTUAL_TERMINAL_PROCESSING = 0x0004

def julia_frame(c, width=80, height=40, max_iter=20, zoom=1.5, charset=" .,-:;i+hHM$*#@"):
    output = []
    for y in range(-height // 2, height // 2):
        row = ""
        for x in range(-width // 2, width // 2):
            zx = x / (width / zoom)
            zy = y / (height / zoom)
            z = complex(zx, zy)

            for i in range(max_iter):
                z = z * z + c
                if abs(z) > 2:
                    break
            row += charset[i % len(charset)]
        output.append(row)
    return "\n".join(output)

def main():
    enable_ansi_windows()
    print("Press Ctrl+C to stop the animation.")
    time.sleep(1)

    t = 0
    try:
        while True:
            real = math.cos(t) * 0.7885
            imag = math.sin(t) * 0.7885
            c = complex(real, imag)

            frame = julia_frame(c)
            clear_smooth()
            print(f"Animated Julia Set | c = {real:.4f} + {imag:.4f}i\n")
            print(frame)

            time.sleep(0.05)
            t += 0.05
    except KeyboardInterrupt:
        print("\nAnimation stopped.")

if __name__ == "__main__":
    main()
