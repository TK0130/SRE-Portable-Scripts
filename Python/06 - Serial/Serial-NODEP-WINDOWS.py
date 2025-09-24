import ctypes
import ctypes.wintypes as wintypes
import msvcrt
import time
import sys
import subprocess

# === Constants ===
BAUD_RATES = {
    '1200': 1200,
    '9600': 9600,
    '19200': 19200,
    '38400': 38400,
    '57600': 57600,
    '115200': 115200,
    '230400': 230400
}

CLSID_SWbemLocator = "{76A64158-CB41-11D1-8B02-00600806D9B6}"
IID_ISWbemLocator = "{76A6415B-CB41-11D1-8B02-00600806D9B6}"

# === COM Port Detection via ctypes + WMI ===
def list_com_ports():
    ports = []

    ole32 = ctypes.windll.ole32
    ole32.CoInitialize(None)

    try:
        output = subprocess.check_output(
            'wmic path Win32_PnPEntity where "Name like \'%COM%\'" get Name',
            shell=True,
            stderr=subprocess.DEVNULL,
            stdin=subprocess.DEVNULL
        ).decode(errors='ignore').splitlines()

        for line in output:
            if "COM" in line:
                start = line.find("COM")
                end = line.find(")", start)
                if start != -1 and end != -1:
                    port = line[start:end]
                    ports.append((port, line.strip()))
    except Exception:
        pass

    ole32.CoUninitialize()
    return ports

# === Serial Port Handling ===

def open_serial_port(port_name, baudrate):
    port_str = f"\\\\.\\{port_name}"
    GENERIC_READ = 0x80000000
    GENERIC_WRITE = 0x40000000
    OPEN_EXISTING = 3
    INVALID_HANDLE_VALUE = ctypes.c_void_p(-1).value

    handle = ctypes.windll.kernel32.CreateFileW(
        port_str,
        GENERIC_READ | GENERIC_WRITE,
        0, None,
        OPEN_EXISTING,
        0, None
    )

    if handle == INVALID_HANDLE_VALUE:
        return None

    class DCB(ctypes.Structure):
        _fields_ = [
            ("DCBlength", wintypes.DWORD),
            ("BaudRate", wintypes.DWORD),
            ("fFlags", wintypes.DWORD),
            ("wReserved", wintypes.WORD),
            ("XonLim", wintypes.WORD),
            ("XoffLim", wintypes.WORD),
            ("ByteSize", ctypes.c_ubyte),
            ("Parity", ctypes.c_ubyte),
            ("StopBits", ctypes.c_ubyte),
            ("XonChar", ctypes.c_char),
            ("XoffChar", ctypes.c_char),
            ("ErrorChar", ctypes.c_char),
            ("EofChar", ctypes.c_char),
            ("EvtChar", ctypes.c_char),
            ("wReserved1", wintypes.WORD)
        ]

    class COMMTIMEOUTS(ctypes.Structure):
        _fields_ = [
            ("ReadIntervalTimeout", wintypes.DWORD),
            ("ReadTotalTimeoutMultiplier", wintypes.DWORD),
            ("ReadTotalTimeoutConstant", wintypes.DWORD),
            ("WriteTotalTimeoutMultiplier", wintypes.DWORD),
            ("WriteTotalTimeoutConstant", wintypes.DWORD)
        ]

    dcb = DCB()
    dcb.DCBlength = ctypes.sizeof(DCB)
    ctypes.windll.kernel32.GetCommState(handle, ctypes.byref(dcb))

    dcb.BaudRate = baudrate
    dcb.ByteSize = 8
    dcb.Parity = 0
    dcb.StopBits = 0
    dcb.fFlags = 1  # CBR

    if not ctypes.windll.kernel32.SetCommState(handle, ctypes.byref(dcb)):
        ctypes.windll.kernel32.CloseHandle(handle)
        return None

    timeouts = COMMTIMEOUTS(0, 0, 1, 0, 0)
    ctypes.windll.kernel32.SetCommTimeouts(handle, ctypes.byref(timeouts))

    return handle

def read_serial(handle):
    buf = ctypes.create_string_buffer(1024)
    read = wintypes.DWORD()
    success = ctypes.windll.kernel32.ReadFile(handle, buf, 1024, ctypes.byref(read), None)
    if success and read.value:
        return buf.raw[:read.value].decode(errors='ignore')
    return ''

def write_serial(handle, data):
    buf = data.encode()
    written = wintypes.DWORD()
    ctypes.windll.kernel32.WriteFile(handle, buf, len(buf), ctypes.byref(written), None)

# === Prompt and Terminal ===

def prompt_user_selection():
    ports = list_com_ports()
    if not ports:
        print("No COM ports found.")
        sys.exit(1)

    print("Available COM Ports:")
    for i, (com, desc) in enumerate(ports):
        print(f"{i}: {com} - {desc}")
    port = ports[int(input("Select port index: "))][0]

    print("Available Baud Rates:")
    keys = list(BAUD_RATES.keys())
    for i, rate in enumerate(keys):
        print(f"{i}: {rate}")
    baudrate = BAUD_RATES[keys[int(input("Select baud rate index: "))]]

    return port, baudrate

def serial_terminal(port, baudrate):
    print(f"Connecting to {port} @ {baudrate}...")
    while True:
        handle = open_serial_port(port, baudrate)
        if handle:
            print("Connected. Press Ctrl+C to exit.")
            try:
                input_buffer = ""  # <== Buffer for user input
                while True:
                    # --- Handle input ---
                    if msvcrt.kbhit():
                        ch = msvcrt.getwch()
                        if ch == '\x03':
                            raise KeyboardInterrupt  # Ctrl+C
                        elif ch in ('\r', '\n'):
                            write_serial(handle, input_buffer + '\r\n')
                            input_buffer = ""
                            print()  # Echo newline locally
                        elif ch == '\b':  # Backspace
                            if input_buffer:
                                input_buffer = input_buffer[:-1]
                                sys.stdout.write('\b \b')
                                sys.stdout.flush()
                        else:
                            input_buffer += ch
                            print(ch, end='', flush=True)  # Echo character

                    # --- Handle output from serial ---
                    data = read_serial(handle)
                    if data:
                        print(data, end='', flush=True)
                    time.sleep(0.01)
            except KeyboardInterrupt:
                print("\nExiting.")
                ctypes.windll.kernel32.CloseHandle(handle)
                break
            except Exception as e:
                print(f"\nError: {e}")
                ctypes.windll.kernel32.CloseHandle(handle)
        else:
            print(f"{port} not found. Retrying in 2s...")
            time.sleep(2)

# === Main Entry ===
if __name__ == "__main__":
    port, baudrate = prompt_user_selection()
    serial_terminal(port, baudrate)
