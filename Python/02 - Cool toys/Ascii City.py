import random
import os
import time

# Terminal dimensions
WIDTH = 80
HEIGHT = 24

# Define city elements
BUILDING_CHARS = ['█', '▓', '▒', '░']
ROAD_CHAR = ' '
VEHICLE_CHAR = '▶'
INTERVAL = 0.1

def clear():
    print("\033[H", end='')

def generate_city_map(width, height):
    grid = [[' ' for _ in range(width)] for _ in range(height)]

    # Place roads and buildings
    for y in range(height):
        for x in range(width):
            if y % 6 == 2 or x % 10 == 5:
                grid[y][x] = ROAD_CHAR
            else:
                grid[y][x] = random.choice(BUILDING_CHARS)
    return grid

def place_vehicles(grid, count=10):
    vehicles = []
    height = len(grid)
    width = len(grid[0])

    for _ in range(count):
        while True:
            y = random.randint(0, height - 1)
            x = random.randint(0, width - 1)
            if grid[y][x] == ROAD_CHAR:
                vehicles.append({'x': x, 'y': y, 'dir': random.choice(['right', 'left', 'up', 'down'])})
                break
    return vehicles

def move_vehicles(vehicles, grid):
    width = len(grid[0])
    height = len(grid)
    for v in vehicles:
        dx, dy = 0, 0
        if v['dir'] == 'right':
            dx = 1
        elif v['dir'] == 'left':
            dx = -1
        elif v['dir'] == 'up':
            dy = -1
        elif v['dir'] == 'down':
            dy = 1

        new_x = v['x'] + dx
        new_y = v['y'] + dy

        if 0 <= new_x < width and 0 <= new_y < height and grid[new_y][new_x] == ROAD_CHAR:
            v['x'], v['y'] = new_x, new_y
        else:
            # Change direction randomly
            v['dir'] = random.choice(['right', 'left', 'up', 'down'])

def render(grid, vehicles):
    frame = [row[:] for row in grid]
    for v in vehicles:
        frame[v['y']][v['x']] = VEHICLE_CHAR
    return '\n'.join(''.join(row) for row in frame)

def main():
    try:
        grid = generate_city_map(WIDTH, HEIGHT)
        vehicles = place_vehicles(grid, count=15)

        while True:
            clear()
            print(render(grid, vehicles))
            move_vehicles(vehicles, grid)
            time.sleep(INTERVAL)
    except KeyboardInterrupt:
        print("\nExiting ASCII City.")

main()

