import subprocess

def check_secure_boot():
    """Checks if Secure Boot is enabled."""
    try:
        result = subprocess.run(["mokutil", "--sb-state"], capture_output=True, text=True)
        print("[+] Secure Boot Status:", result.stdout.strip())
    except Exception as e:
        print("[-] Secure Boot check failed:", str(e))

if __name__ == "__main__":
    check_secure_boot()
