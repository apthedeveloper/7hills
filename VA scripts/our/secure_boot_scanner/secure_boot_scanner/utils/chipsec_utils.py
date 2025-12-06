import os
import platform

def check_secure_boot():
    try:
        if platform.system() == "Windows":
            import winreg
            key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\\CurrentControlSet\\Control\\SecureBoot\\State")
            value, _ = winreg.QueryValueEx(key, "UEFISecureBootEnabled")
            winreg.CloseKey(key)
            return value == 1
        return False
    except Exception as e:
        print(f"[-] Error checking Secure Boot: {e}")
        return False

def analyze_firmware(firmware_path):
    if not os.path.exists(firmware_path):
        print("[-] Firmware file not found.")
        return False
    try:
        print(f"[+] Analyzing firmware: {firmware_path}")
        # Simulate analysis
        print("[+] (Simulated) Firmware integrity check passed.")
        return True
    except Exception as e:
        print(f"[-] Firmware analysis failed: {e}")
        return False
