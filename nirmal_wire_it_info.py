import socket
import uuid
import platform
import subprocess
import os
import json
import winreg
from datetime import datetime

def get_laptop_name():
    return socket.gethostname()

def get_mac_address():
    mac = uuid.getnode()
    mac_str = ':'.join(f'{(mac >> i) & 0xff:02X}' for i in reversed(range(0, 48, 8)))
    return mac_str

def get_ip_address():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return socket.gethostbyname(socket.gethostname())

def get_processor():
    try:
        import winreg
        key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                             r"HARDWARE\DESCRIPTION\System\CentralProcessor\0")
        proc_name = winreg.QueryValueEx(key, "ProcessorNameString")[0]
        return proc_name.strip()
    except:
        return platform.processor()

def get_ram():
    try:
        result = subprocess.check_output(
            ["wmic", "OS", "get", "TotalVisibleMemorySize", "/Value"],
            text=True, creationflags=subprocess.CREATE_NO_WINDOW
        )
        for line in result.strip().splitlines():
            if "=" in line:
                kb = int(line.split("=")[1].strip())
                gb = round(kb / (1024 * 1024), 1)
                return f"{gb} GB"
    except:
        pass
    return "Unknown"

def get_storage():
    try:
        result = subprocess.check_output(
            ["wmic", "diskdrive", "get", "Model,Size,MediaType", "/format:csv"],
            text=True, creationflags=subprocess.CREATE_NO_WINDOW
        )
        drives = []
        lines = [l.strip() for l in result.strip().splitlines() if l.strip() and "Node" not in l]
        for line in lines:
            parts = line.split(",")
            if len(parts) >= 4:
                media = parts[1].strip() if parts[1].strip() else "Unknown"
                model = parts[2].strip()
                size_bytes = parts[3].strip()
                try:
                    size_gb = round(int(size_bytes) / (1024**3), 0)
                    size_str = f"{int(size_gb)} GB"
                except:
                    size_str = "Unknown"
                drive_type = "SSD" if "SSD" in model.upper() or "SOLID" in media.upper() else "HDD"
                drives.append(f"{model} | {size_str} ({drive_type})")
        return "\n                    ".join(drives) if drives else "Unknown"
    except:
        return "Unknown"

def get_os_version():
    try:
        ver = platform.version()
        rel = platform.release()
        name = "Windows"
        build = platform.version()
        # Try to get friendly name
        result = subprocess.check_output(
            ["wmic", "os", "get", "Caption", "/Value"],
            text=True, creationflags=subprocess.CREATE_NO_WINDOW
        )
        for line in result.strip().splitlines():
            if "Caption=" in line:
                return line.split("=", 1)[1].strip() + f" (Build {build})"
    except:
        pass
    return f"Windows {platform.release()} ({platform.version()})"

def get_installed_software():
    software_list = []
    reg_paths = [
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"),
        (winreg.HKEY_CURRENT_USER,  r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
    ]
    seen = set()
    for hive, path in reg_paths:
        try:
            key = winreg.OpenKey(hive, path)
            for i in range(winreg.QueryInfoKey(key)[0]):
                try:
                    sub_key_name = winreg.EnumKey(key, i)
                    sub_key = winreg.OpenKey(key, sub_key_name)
                    try:
                        name = winreg.QueryValueEx(sub_key, "DisplayName")[0].strip()
                        try:
                            version = winreg.QueryValueEx(sub_key, "DisplayVersion")[0].strip()
                        except:
                            version = "N/A"
                        if name and name not in seen:
                            seen.add(name)
                            software_list.append(f"{name} (v{version})")
                    except:
                        pass
                    winreg.CloseKey(sub_key)
                except:
                    pass
            winreg.CloseKey(key)
        except:
            pass
    return sorted(software_list)

def save_report(info, software):
    desktop = os.path.join(os.path.expanduser("~"), "Desktop")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = os.path.join(desktop, f"IT_Report_{info['Laptop Name']}_{timestamp}.txt")
    with open(filename, "w", encoding="utf-8") as f:
        f.write("=" * 65 + "\n")
        f.write("   NIRMAL WIRE PRIVATE LIMITED — IT Asset Report\n")
        f.write("=" * 65 + "\n")
        f.write(f"  Generated On : {datetime.now().strftime('%d %B %Y, %I:%M %p')}\n")
        f.write("=" * 65 + "\n\n")
        for k, v in info.items():
            f.write(f"  {k:<22}: {v}\n")
        f.write("\n  Installed Software:\n")
        f.write("  " + "-" * 55 + "\n")
        for idx, sw in enumerate(software, 1):
            f.write(f"    {idx:>3}. {sw}\n")
        f.write("\n" + "=" * 65 + "\n")
    return filename

def display_report(info, software):
    os.system("cls")
    print("=" * 65)
    print("   NIRMAL WIRE PRIVATE LIMITED — IT Asset Report")
    print("=" * 65)
    print(f"  Generated On : {datetime.now().strftime('%d %B %Y, %I:%M %p')}")
    print("=" * 65)
    print()
    for k, v in info.items():
        if "\n" in str(v):
            lines = str(v).split("\n")
            print(f"  {k:<22}: {lines[0]}")
            for line in lines[1:]:
                print(f"  {'':22}  {line}")
        else:
            print(f"  {k:<22}: {v}")
    print()
    print(f"  Installed Software       : {len(software)} applications found")
    print("  " + "-" * 55)
    for idx, sw in enumerate(software, 1):
        print(f"    {idx:>3}. {sw}")
    print()
    print("=" * 65)

def main():
    os.system("cls")
    print("=" * 65)
    print("   NIRMAL WIRE PRIVATE LIMITED")
    print("   IT Asset Information Collector")
    print("=" * 65)
    print("\n  Collecting system information, please wait...\n")

    info = {
        "Laptop Name"       : get_laptop_name(),
        "MAC Address"       : get_mac_address(),
        "IP Address"        : get_ip_address(),
        "Processor"         : get_processor(),
        "RAM"               : get_ram(),
        "Storage Capacity"  : get_storage(),
        "OS Version"        : get_os_version(),
    }

    print("  Scanning installed software (this may take a moment)...")
    software = get_installed_software()

    display_report(info, software)

    print("\n  OPTIONS:")
    print("  [1] Save report as .txt file on Desktop")
    print("  [2] Exit")
    print()
    choice = input("  Enter your choice (1 or 2): ").strip()

    if choice == "1":
        saved_path = save_report(info, software)
        print(f"\n  ✓ Report saved to:\n    {saved_path}")
        print("\n  Press Enter to exit...")
        input()
    else:
        print("\n  Exiting. Goodbye!")

if __name__ == "__main__":
    main()
