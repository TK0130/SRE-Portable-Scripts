import random
import time
import os
from collections import deque

def clear():
    print("\033[H", end='')

def print_maze(maze):
    clear()
    for row in maze:
        print("".join(row))
    time.sleep(0.02)

def generate_maze(width, height, animate=True):
    maze = [['#'] * (2 * width + 1) for _ in range(2 * height + 1)]

    def carve(x, y):
        directions = [(0, -1), (1, 0), (0, 1), (-1, 0)]
        random.shuffle(directions)
        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            if 0 <= nx < width and 0 <= ny < height and maze[2 * ny + 1][2 * nx + 1] == '#':
                maze[2 * y + 1 + dy][2 * x + 1 + dx] = ' '
                maze[2 * ny + 1][2 * nx + 1] = ' '
                if animate:
                    print_maze(maze)
                carve(nx, ny)

    maze[1][1] = ' '
    carve(0, 0)
    maze[2 * height - 1][2 * width] = ' '
    return maze

def solve_maze(maze, animate=True):
    height = len(maze)
    width = len(maze[0])
    start = (1, 1)
    end = (height - 2, width - 1)
    visited = set()
    prev = {}

    queue = deque([start])
    visited.add(start)

    while queue:
        y, x = queue.popleft()
        if (y, x) == end:
            break
        for dy, dx in [(-1,0),(1,0),(0,-1),(0,1)]:
            ny, nx = y + dy, x + dx
            if 0 <= ny < height and 0 <= nx < width and maze[ny][nx] == ' ' and (ny, nx) not in visited:
                visited.add((ny, nx))
                prev[(ny, nx)] = (y, x)
                queue.append((ny, nx))
                if animate:
                    maze[ny][nx] = '*'
                    print_maze(maze)
                    maze[ny][nx] = ' '

    # Reconstruct path
    cur = end
    while cur in prev and cur != start:
        y, x = cur
        maze[y][x] = '.'
        print_maze(maze)
        time.sleep(0.01)
        cur = prev[cur]

def main():
    width, height = 20, 10  # Adjust for desired size
    print("Generating maze...")
    time.sleep(1)
    maze = generate_maze(width, height, animate=True)

    print("\nMaze generation complete!")
    input("Press Enter to solve the maze...")

    solve_maze(maze, animate=True)

    print("\nSolved maze:")
    print_maze(maze)
    input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()
