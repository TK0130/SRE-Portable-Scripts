import subprocess

def run_netsh(args):
    """Run netsh with the given args list and return stdout (text)."""
    result = subprocess.run(["netsh"] + args, capture_output=True, text=True)
    return result.stdout

def get_saved_wifi_profiles():
    result = run_netsh(["wlan", "show", "profiles"])
    profiles = []
    for line in result.splitlines():
        if "All User Profile" in line:
            # netsh output:    All User Profile     : ProfileName
            parts = line.split(":", 1)
            if len(parts) > 1:
                name = parts[1].strip()
                if name:
                    profiles.append(name)
    return profiles

def get_wifi_password(profile_name):
    result = run_netsh(["wlan", "show", "profile", profile_name, "key=clear"])
    for line in result.splitlines():
        if "Key Content" in line:
            parts = line.split(":", 1)
            if len(parts) > 1:
                return parts[1].strip()
    return "N/A"

def parse_colon_key_values(text):
    """
    Parse lines like '    Key : Value' into an ordered list of (key, value).
    We return a list to preserve ordering and allow duplicates.
    """
    kv = []
    for line in text.splitlines():
        if ":" in line:
            parts = line.split(":", 1)
            key = parts[0].strip()
            val = parts[1].strip()
            if key:
                kv.append((key, val))
    return kv

def get_current_interface_info():
    """
    Returns a dict of fields from `netsh wlan show interfaces`.
    If multiple interfaces exist, returns the one whose State is 'connected'.
    If none connected, returns None.
    """
    text = run_netsh(["wlan", "show", "interfaces"])
    # Split into blocks for interfaces (there can be multiple). Each block starts with "There is" or "Name" or "Interface name".
    # Simpler: parse all key: value pairs and detect 'State' == 'connected'
    blocks = []
    current_block = []
    for line in text.splitlines():
        if line.strip().startswith("Name") and current_block:
            blocks.append("\n".join(current_block))
            current_block = [line]
        else:
            current_block.append(line)
    if current_block:
        blocks.append("\n".join(current_block))

    for block in blocks:
        kv = parse_colon_key_values(block)
        info = {k: v for k, v in kv}
        state = info.get("State", "").lower()
        if state == "connected":
            return info
    # If no explicit 'connected' state found, try first block
    if blocks:
        kv = parse_colon_key_values(blocks[0])
        info = {k: v for k, v in kv}
        return info if info else None
    return None

def get_profile_details(profile_name):
    """
    Get full profile details (parsed as ordered list of key/value pairs).
    Returns list of (key, value) tuples so we preserve ordering and repeated keys.
    """
    text = run_netsh(["wlan", "show", "profile", profile_name, "key=clear"])
    return parse_colon_key_values(text)

def print_key_value_rows(kv_list, indent=0, key_width=32):
    pad = " " * indent
    for k, v in kv_list:
        # If very long value, keep it but don't break into multiple lines here.
        print(f"{pad}{k:<{key_width}} : {v}")

def main():
    print("Fetching saved Wi-Fi profiles and passwords...\n")
    profiles = get_saved_wifi_profiles()
    if not profiles:
        print("No saved Wi-Fi profiles found.")
    else:
        for profile in profiles:
            password = get_wifi_password(profile)
            print(f"{profile:<30} : {password}")
    print("\n---\n")

    # Current connection details
    print("Currently connected Wi-Fi network details:\n")
    iface = get_current_interface_info()
    if not iface:
        print("Not connected to any Wi-Fi network (or unable to read interface info).")
    else:
        # Print main interface info
        print("Interface information:")
        # Sort/display some important fields first if present
        priority_fields = ["Name", "State", "SSID", "BSSID", "Network type", "Radio type",
                           "Authentication", "Cipher", "Signal", "Receive rate (Mbps)", "Transmit rate (Mbps)"]
        for field in priority_fields:
            if field in iface:
                print(f"  {field:<22}: {iface[field]}")
        # Print any remaining fields
        for k, v in sorted(iface.items()):
            if k not in priority_fields:
                print(f"  {k:<22}: {v}")

        # If we have SSID, show profile details for that SSID
        ssid = iface.get("SSID") or iface.get("SSID name") or iface.get("Profile")
        if ssid:
            print("\nProfile details (from `netsh wlan show profile`):")
            profile_kv = get_profile_details(ssid)
            if profile_kv:
                print_key_value_rows(profile_kv, indent=2, key_width=30)
            else:
                print("  Unable to fetch profile details.")
        else:
            print("\nNo SSID/profile name found in interface info; cannot fetch profile details.")

    input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()
