import random
import shutil
import time
import os

columns, _ = shutil.get_terminal_size()
chars = "abcdefghijklmnopqrstuvwxyz0123456789"
GREEN = "\033[32m"

def matrix_rain():
    drops = [0 for _ in range(columns)]
    try:
        while True:
            print("".join(random.choice(chars) if i % 5 == 0 else " " for i in range(columns)))
            drops = [drop + 1 if random.random() > 0.975 else drop for drop in drops]
            time.sleep(0.05)
    except KeyboardInterrupt:
        os.system('clear')

matrix_rain()