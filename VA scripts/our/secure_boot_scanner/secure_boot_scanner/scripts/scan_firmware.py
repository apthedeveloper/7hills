import subprocess
import hashlib
import os

FIRMWARE_IMAGE = "firmware.bin"

def extract_firmware(firmware_path):
    """Extracts firmware using binwalk."""
    cmd = f"binwalk -e {firmware_path}"
    subprocess.run(cmd, shell=True, check=True)
    print("[+] Firmware extracted successfully.")

def calculate_hash(file_path):
    """Calculates SHA-256 hash of a file."""
    with open(file_path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()

def scan_firmware():
    """Scans firmware for modifications."""
    if not os.path.exists(FIRMWARE_IMAGE):
        print("[-] Firmware image not found!")
        return

    extract_firmware(FIRMWARE_IMAGE)
    hash_value = calculate_hash(FIRMWARE_IMAGE)
    print(f"[+] Firmware SHA-256: {hash_value}")

if __name__ == "__main__":
    scan_firmware()
