import math
import os
import time

def clear():
    print("\033[H", end='')  # ANSI code to move cursor to top-left

def project(x, y, z, fov=60, viewer_distance=8, screen_width=80, screen_height=24):
    factor = fov / (viewer_distance + z)
    px = int(x * factor + screen_width // 2)
    py = int(y * factor + screen_height // 2)
    return px, py

def rotate(vertex, ax, ay, az):
    x, y, z = vertex

    # X axis
    cosx, sinx = math.cos(ax), math.sin(ax)
    y, z = y * cosx - z * sinx, y * sinx + z * cosx

    # Y axis
    cosy, siny = math.cos(ay), math.sin(ay)
    x, z = x * cosy + z * siny, -x * siny + z * cosy

    # Z axis
    cosz, sinz = math.cos(az), math.sin(az)
    x, y = x * cosz - y * sinz, x * sinz + y * cosz

    return x, y, z

def draw_line(x1, y1, x2, y2, buffer):
    dx = abs(x2 - x1)
    dy = abs(y2 - y1)
    sx = 1 if x2 > x1 else -1
    sy = 1 if y2 > y1 else -1
    err = dx - dy

    while True:
        if 0 <= y1 < len(buffer) and 0 <= x1 < len(buffer[0]):
            buffer[y1][x1] = '#'
        if x1 == x2 and y1 == y2:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x1 += sx
        if e2 < dx:
            err += dx
            y1 += sy

def draw_cube(projected_vertices, edges, width=80, height=24):
    buffer = [[' ' for _ in range(width)] for _ in range(height)]
    for start, end in edges:
        x1, y1 = projected_vertices[start]
        x2, y2 = projected_vertices[end]
        draw_line(x1, y1, x2, y2, buffer)
    return '\n'.join(''.join(row) for row in buffer)

def main():
    vertices = [(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1),
                (-1, -1,  1), (1, -1,  1), (1, 1,  1), (-1, 1,  1)]

    edges = [(0,1), (1,2), (2,3), (3,0),
             (4,5), (5,6), (6,7), (7,4),
             (0,4), (1,5), (2,6), (3,7)]

    ax = ay = az = 0

    try:
        while True:
            clear()
            rotated = [rotate(v, ax, ay, az) for v in vertices]
            projected = [project(x, y, z) for x, y, z in rotated]
            print(draw_cube(projected, edges))
            time.sleep(0.05)
            ax += 0.05
            ay += 0.03
            az += 0.02
    except KeyboardInterrupt:
        print("\nAnimation stopped.")

if __name__ == "__main__":
    main()
