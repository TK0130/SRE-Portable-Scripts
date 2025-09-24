import time
import os
import random

# Grid size
WIDTH = 40
HEIGHT = 20

# Fluid grid
grid = [[0.0 for _ in range(WIDTH)] for _ in range(HEIGHT)]

def draw():
    print('\x1b[H', end='')  # Move cursor to top-left
    for row in grid:
        print(''.join('~' if cell > 0.1 else '.' for cell in row))
    print("Water dropping... Ctrl+C to stop.")

def drop_water():
    center = WIDTH // 2
    grid[0][center] += 1.0  # Drop water at the top center

def update():
    new_grid = [[0.0 for _ in range(WIDTH)] for _ in range(HEIGHT)]
    for y in range(HEIGHT - 1, -1, -1):  # bottom to top
        for x in range(WIDTH):
            amount = grid[y][x]
            if amount <= 0:
                continue

            # Try to move down
            if y + 1 < HEIGHT and grid[y + 1][x] < 1.0:
                flow = min(amount, 1.0 - grid[y + 1][x])
                new_grid[y + 1][x] += flow
                amount -= flow

            # Try to move sideways (splash)
            if amount > 0:
                directions = [-1, 1]
                random.shuffle(directions)  # randomness makes it feel splashy
                for dx in directions:
                    nx = x + dx
                    if 0 <= nx < WIDTH and grid[y][nx] < 1.0:
                        flow = min(amount, (1.0 - grid[y][nx]) * 0.5)
                        new_grid[y][nx] += flow
                        amount -= flow
                        if amount <= 0:
                            break

            # What remains stays
            new_grid[y][x] += amount

    # Clamp values
    for y in range(HEIGHT):
        for x in range(WIDTH):
            new_grid[y][x] = max(0.0, min(1.0, new_grid[y][x]))
    return new_grid

def main():
    print('\x1b[2J')  # Clear screen once
    try:
        while True:
            drop_water()
            draw()
            global grid
            grid = update()
            time.sleep(0.05)
    except KeyboardInterrupt:
        print("\nSimulation ended.")

if __name__ == "__main__":
    main()
