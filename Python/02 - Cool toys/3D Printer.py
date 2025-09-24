import os
import time

def clear():
    os.system('cls' if os.name == 'nt' else 'clear')

# Objects to print
OBJECTS_TO_PRINT = {
    "Car": [
	"           "
        "     ______",
        " ___/[] [] \\__",
        "|_   CAR     _|",
        "  O--------O"
    ],
    "Benchy": [
        "     __/___",
        " ___/______|",
        " \\_______  \\",
        "  \\______/__]",
        "   |_| |_|"
    ],
    "Airplane": [
        "         |",
        "--@--@--(_)--@--@--",
        "        / \\",
        "       /___\\"
    ]
}

def render_frame(build_area, head_x, head_y, status=None):
    width = len(build_area[0])
    height = len(build_area)
    frame = []

    # Top border
    frame.append("╔" + "═" * width + "╗")

    total_rows = height + 1  # +1 for blank space above top layer
    for row in reversed(range(-1, height)):
        if row == head_y:
            # Gantry row
            gantry = "".join("⬇" if x == head_x else "═" for x in range(width))
            frame.append("║" + gantry + "║")
        elif 0 <= row < height:
            frame.append("║" + "".join(build_area[row]) + "║")
        else:
            frame.append("║" + " " * width + "║")  # Top blank row

    # Bottom border
    frame.append("╚" + "═" * width + "╝")

    if status:
        frame.append(status)
    return frame

def heating_animation(build_area, message="Heating..."):
    stages = [
        ("[░░░░░░░░░░] Starting Heater", 0.4),
        ("[▒░░░░░░░░░] Heating Bed", 0.4),
        ("[▒▒░░░░░░░░] Heating Nozzle", 0.4),
        ("[▒▒▒▒▒▒▒▒▒▒] Ready!", 0.8)
    ]

    for status, delay in stages:
        clear()
        frame = render_frame(build_area, head_x=-1, head_y=-2, status=message + " " + status)
        for line in frame:
            print(line)
        time.sleep(delay)

def prepare_object(object_lines):
    max_width = max(len(line) for line in object_lines)
    padded_lines = [line.ljust(max_width) for line in object_lines]
    return padded_lines[::-1]  # bottom to top

def animate_print(object_name, object_lines):
    build_lines = prepare_object(object_lines)
    height = len(build_lines)
    width = len(build_lines[0])
    build_area = [[" " for _ in range(width)] for _ in range(height)]

    heating_animation(build_area, message=f"Preparing {object_name}...")

    for y in range(height):
        nozzle_y = y + 1  # nozzle always 1 row above printed row

        # Zig-zag head movement
        direction = range(width) if y % 2 == 0 else reversed(range(width))

        for x in direction:
            clear()

            # Show nozzle BEFORE placing pixel
            frame = render_frame(build_area, head_x=x, head_y=nozzle_y)
            for line in frame:
                print(line)
            time.sleep(0.05)

            # Deposit material
            build_area[y][x] = build_lines[y][x]

            # Show updated pixel
            clear()
            frame = render_frame(build_area, head_x=x, head_y=nozzle_y)
            for line in frame:
                print(line)
            time.sleep(0.05)

    clear()
    frame = render_frame(build_area, head_x=-1, head_y=height, status=f"✅ {object_name} print complete!")
    for line in frame:
        print(line)
    time.sleep(2)

def main():
    while True:
        for name, obj in OBJECTS_TO_PRINT.items():
            animate_print(name, obj)

if __name__ == "__main__":
    main()
