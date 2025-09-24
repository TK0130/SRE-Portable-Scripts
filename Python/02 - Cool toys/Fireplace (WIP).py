import os
import random
import time

WIDTH = 40
HEIGHT = 25
FLAME_TOP = 4
FLAME_HEIGHT = 10

FLAME_CENTER = WIDTH // 2
FLAME_WIDTH = 12  # narrower than before

FIRE_CHARS = [' ', '.', '^', '*', '!', '|']
SMOKE_CHARS = [' ', '.', '`', '\'']
LOG_CHAR = '='

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def generate_smoke_frame():
    smoke = []
    for _ in range(FLAME_TOP):
        row = ''
        for x in range(WIDTH):
            row += random.choice(SMOKE_CHARS) if random.random() < 0.02 else ' '
        smoke.append(row)
    return smoke

def generate_flame_frame():
    flame = []
    for y in range(FLAME_HEIGHT):
        row = [' '] * WIDTH
        flame_span = int(FLAME_WIDTH * (1 - y / FLAME_HEIGHT) ** 1.5)
        center_shift = random.choice([-1, 0, 1])
        flame_start = FLAME_CENTER - flame_span // 2 + center_shift
        flame_end = flame_start + flame_span

        for x in range(max(1, flame_start), min(WIDTH - 1, flame_end)):
            char = random.choices(FIRE_CHARS, weights=[1, 3, 5, 4, 2, 1, 1])[0]
            if random.random() < 0.08:
                char = ' '
            row[x] = char

        flame.append(''.join(row))
    return flame


def generate_log_row():
    return '|' + ' ' * 8 + LOG_CHAR * 24 + ' ' * 6 + '|'

def generate_brick_surround():
    surround = []
    for y in range(HEIGHT):
        if y == 0 or y == HEIGHT - 1:
            surround.append('+' + '-' * (WIDTH - 2) + '+')
        elif y % 2 == 0 and y > FLAME_TOP + FLAME_HEIGHT:
            surround.append('+' + '-' * (WIDTH - 2) + '+')
        else:
            surround.append('|' + ' ' * (WIDTH - 2) + '|')
    return surround

def merge_layers(smoke, flame, log_row, surround):
    frame = []
    for i in range(FLAME_TOP):
        line = list(surround[i])
        smoke_line = smoke[i]
        for j in range(WIDTH):
            if smoke_line[j] != ' ':
                line[j] = smoke_line[j]
        frame.append(''.join(line))

    for i in range(FLAME_HEIGHT):
        line = list(surround[FLAME_TOP + i])
        flame_line = flame[i]
        for j in range(WIDTH):
            if flame_line[j] != ' ':
                line[j] = flame_line[j]
        frame.append(''.join(line))

    frame.append(log_row)

    for i in range(FLAME_TOP + FLAME_HEIGHT + 1, HEIGHT):
        frame.append(surround[i])

    return frame

def main():
    try:
        while True:
            clear_screen()
            smoke = generate_smoke_frame()
            flame = generate_flame_frame()
            log_row = generate_log_row()
            surround = generate_brick_surround()
            frame = merge_layers(smoke, flame, log_row, surround)
            for line in frame:
                print(line)
            time.sleep(0.15)
    except KeyboardInterrupt:
        clear_screen()
        print("🔥 Fireplace animation stopped.")

if __name__ == "__main__":
    main()
