import os
import glob
import sys
import termios
import tty
import select
import time

BAUD_RATES = {
    '9600': termios.B9600,
    '19200': termios.B19200,
    '38400': termios.B38400,
    '57600': termios.B57600,
    '115200': termios.B115200,
    '230400': termios.B230400,
}

def list_serial_ports():
    return glob.glob('/dev/ttyUSB*') + glob.glob('/dev/ttyACM*') + glob.glob('/dev/tty.*')

def prompt_user_selection():
    ports = list_serial_ports()
    if not ports:
        print("No serial ports found.")
        sys.exit(1)

    print("Available Serial Ports:")
    for i, port in enumerate(ports):
        print(f"{i}: {port}")
    port = ports[int(input("Select port index: "))]

    print("Available Baud Rates:")
    keys = list(BAUD_RATES.keys())
    for i, rate in enumerate(keys):
        print(f"{i}: {rate}")
    baud_str = keys[int(input("Select baud rate index: "))]

    return port, BAUD_RATES[baud_str]

def open_serial(port_path, baud_rate):
    fd = os.open(port_path, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
    attrs = termios.tcgetattr(fd)
    attrs[2] = attrs[2] | termios.CLOCAL | termios.CREAD
    attrs[3] = attrs[3] & ~(termios.ICANON | termios.ECHO)
    attrs[4] = baud_rate  # ispeed
    attrs[5] = baud_rate  # ospeed
    termios.tcsetattr(fd, termios.TCSANOW, attrs)
    return fd

def serial_terminal(port_path, baud_rate):
    print(f"Connecting to {port_path}...")
    while True:
        try:
            fd = open_serial(port_path, baud_rate)
            print(f"Connected. Press Ctrl+C to exit.")
            while True:
                rlist, _, _ = select.select([fd, sys.stdin], [], [], 0.1)
                if fd in rlist:
                    try:
                        data = os.read(fd, 1024)
                        if data:
                            print(data.decode(errors='ignore'), end='', flush=True)
                    except OSError:
                        break
                if sys.stdin in rlist:
                    ch = sys.stdin.read(1)
                    os.write(fd, ch.encode())
        except FileNotFoundError:
            print(f"Device {port_path} not found. Waiting to reconnect...")
            time.sleep(2)
            continue
        except KeyboardInterrupt:
            print("\nExiting.")
            break
        finally:
            try:
                os.close(fd)
            except:
                pass

if __name__ == "__main__":
    tty.setcbreak(sys.stdin.fileno())
    port_path, baud_rate = prompt_user_selection()
    serial_terminal(port_path, baud_rate)
