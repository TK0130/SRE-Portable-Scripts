import math
import time
import os

# Clears the screen using ANSI escape
def clear():
    print("\033[H", end='')

def plasma(width=80, height=40, speed=0.1):
    charset = " .,-~:;=!*#$@"
    t = 0

    try:
        while True:
            clear()
            for y in range(height):
                row = ""
                for x in range(width):
                    val = (
                        math.sin(x * 0.1 + t) +
                        math.sin(y * 0.1 + t) +
                        math.sin((x + y) * 0.1 + t)
                    )
                    idx = int((val + 3) / 6 * (len(charset) - 1))  # Map value to character index
                    row += charset[idx]
                print(row)
            time.sleep(speed)
            t += 0.1
    except KeyboardInterrupt:
        print("\nAnimation stopped.")

if __name__ == "__main__":
    plasma()
