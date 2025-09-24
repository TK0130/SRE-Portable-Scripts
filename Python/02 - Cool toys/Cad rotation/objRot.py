import os
import math
import time

def clear():
    print("\033[H", end='')  # Move cursor to top-left (no flicker)

def find_obj_files(base_dir='.'):
    obj_files = []
    for root, dirs, files in os.walk(base_dir):
        for file in files:
            if file.lower().endswith('.obj'):
                obj_files.append(os.path.join(root, file))
    return sorted(obj_files)

def load_obj(filename):
    vertices = []
    faces = []
    with open(filename, 'r') as f:
        for line in f:
            if line.startswith('v '):
                parts = line.strip().split()
                vertex = tuple(float(p) for p in parts[1:4])
                vertices.append(vertex)
            elif line.startswith('f '):
                parts = line.strip().split()
                face = [int(p.split('/')[0]) - 1 for p in parts[1:]]
                faces.append(face)
    return vertices, faces

def normalize_model(vertices, target_size=1.5):
    min_x = min(v[0] for v in vertices)
    max_x = max(v[0] for v in vertices)
    min_y = min(v[1] for v in vertices)
    max_y = max(v[1] for v in vertices)
    min_z = min(v[2] for v in vertices)
    max_z = max(v[2] for v in vertices)

    cx = (min_x + max_x) / 2
    cy = (min_y + max_y) / 2
    cz = (min_z + max_z) / 2

    scale = target_size / max(
        max_x - min_x,
        max_y - min_y,
        max_z - min_z
    )

    return [((x - cx) * scale, (y - cy) * scale, (z - cz) * scale) for x, y, z in vertices]

def rotate(v, ax, ay, az):
    x, y, z = v
    # Rotate around X
    cosx, sinx = math.cos(ax), math.sin(ax)
    y, z = y * cosx - z * sinx, y * sinx + z * cosx
    # Rotate around Y
    cosy, siny = math.cos(ay), math.sin(ay)
    x, z = x * cosy + z * siny, -x * siny + z * cosy
    # Rotate around Z
    cosz, sinz = math.cos(az), math.sin(az)
    x, y = x * cosz - y * sinz, x * sinz + y * cosz
    return x, y, z

def project(x, y, z, fov, distance, width, height):
    factor = fov / (distance + z)
    px = int(x * factor + width / 2)
    py = int(y * factor + height / 2)
    return px, py

def draw_line(x1, y1, x2, y2, buffer, char='#'):
    dx = abs(x2 - x1)
    dy = abs(y2 - y1)
    sx = 1 if x2 > x1 else -1
    sy = 1 if y2 > y1 else -1
    err = dx - dy

    while True:
        if 0 <= y1 < len(buffer) and 0 <= x1 < len(buffer[0]):
            buffer[y1][x1] = char
        if x1 == x2 and y1 == y2:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x1 += sx
        if e2 < dx:
            err += dx
            y1 += sy


def draw_obj(vertices, faces, ax, ay, az, width, height, fov=60, distance=3):
    rotated = [rotate(v, ax, ay, az) for v in vertices]
    projected = [project(x, y, z, fov, distance, width, height) for x, y, z in rotated]
    screen = [[' ' for _ in range(width)] for _ in range(height)]
    shading_charset = " .:-=+*#%@"
    light_dir = (0, 0, -1)  # From viewer into screen

    def normalize(v):
        mag = math.sqrt(sum(c * c for c in v))
        return tuple(c / mag for c in v)

    def cross(a, b):
        return (
            a[1]*b[2] - a[2]*b[1],
            a[2]*b[0] - a[0]*b[2],
            a[0]*b[1] - a[1]*b[0]
        )

    for face in faces:
        v0 = rotated[face[0]]
        v1 = rotated[face[1]]
        v2 = rotated[face[2]]

        # Compute face normal
        u = (v1[0] - v0[0], v1[1] - v0[1], v1[2] - v0[2])
        v = (v2[0] - v0[0], v2[1] - v0[1], v2[2] - v0[2])
        normal = normalize(cross(u, v))
        brightness = max(0, sum(a * b for a, b in zip(normal, light_dir)))
        shade_index = int(brightness * (len(shading_charset) - 1))
        shade = shading_charset[shade_index]

        # Draw outline of face using shade
        for i in range(len(face)):
            x1, y1 = projected[face[i]]
            x2, y2 = projected[face[(i + 1) % len(face)]]
            draw_line(x1, y1, x2, y2, screen, char=shade)

    return "\n".join("".join(row) for row in screen)

def choose_obj_file():
    obj_files = find_obj_files()
    if not obj_files:
        print("No .obj files found in this folder.")
        return None

    print("\nAvailable OBJ files:")
    for i, path in enumerate(obj_files, 1):
        print(f"{i}. {path}")

    while True:
        choice = input("Select a file number to load: ").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(obj_files):
            return obj_files[int(choice) - 1]
        print("Invalid selection. Try again.")

def main():
    path = choose_obj_file()
    if not path:
        return

    try:
        term_w, term_h = os.get_terminal_size()
    except OSError:
        term_w, term_h = 80, 40  # fallback

    vertices_raw, faces = load_obj(path)
    vertices = normalize_model(vertices_raw, target_size=1.5)

    print(f"\nLoaded {len(vertices)} vertices and {len(faces)} faces from:\n{path}")
    time.sleep(1)

    ax = ay = az = 0

    try:
        while True:
            clear()
            frame = draw_obj(vertices, faces, ax, ay, az, term_w, term_h)
            print(frame)
            time.sleep(0.05)
            ax += 0.03
            ay += 0.02
            az += 0.01
    except KeyboardInterrupt:
        print("\nViewer stopped.")

if __name__ == "__main__":
    main()
