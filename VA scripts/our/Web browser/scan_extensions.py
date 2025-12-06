import os
import csv
import json
import winreg
import subprocess
from fpdf import FPDF

# Dictionary for storing risk levels, descriptions, and solutions
EXTENSION_RISKS = {
    "lmjegmlicamnimmfhcmpkclmigmmcb": {
        "Risk Level": "Medium",
        "Description": "This extension collects browsing data and may pose privacy risks.",
        "Solution": "Review permissions and remove if not needed."
    },
    "lmjegmlicamnimmfhcmpkclmigmmcbeh": {  # New entry
        "Risk Level": "Low",
        "Description": "This extension is a verified Chrome Web Store extension.",
        "Solution": "No action needed if trusted."
    }
}

def get_chrome_version():
    """Retrieve the installed Google Chrome version using PowerShell."""
    try:
        command = r'(Get-Command "C:\Program Files\Google\Chrome\Application\chrome.exe").FileVersionInfo.ProductVersion'
        result = subprocess.run(["powershell", "-Command", command], capture_output=True, text=True)
        
        if result.stdout.strip():
            return result.stdout.strip()
        else:
            return "Google Chrome Not Installed"
    except Exception as e:
        return f"Error retrieving Chrome version: {e}"
    
def get_firefox_version():
    """Retrieve the installed Mozilla Firefox version."""
    try:
        result = subprocess.run(
            [r"C:\Program Files\Mozilla Firefox\firefox.exe", "--version"],
            capture_output=True,
            text=True
        )
        return result.stdout.strip()
    except FileNotFoundError:
        return "Firefox Not Installed"
    except Exception as e:
        return f"Error retrieving Firefox version: {e}"

def get_chrome_extensions():
    """Retrieve installed Chrome extensions from registry (both HKLM and HKCU)."""
    extensions = []
    registry_paths = [
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Google\Chrome\Extensions"),
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Google\Chrome\Extensions"),
        (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Google\Chrome\Extensions")
    ]

    for hive, reg_path in registry_paths:
        try:
            with winreg.OpenKey(hive, reg_path, 0, winreg.KEY_READ) as key:
                i = 0
                while True:
                    try:
                        ext_id = winreg.EnumKey(key, i)
                        risk_info = EXTENSION_RISKS.get(ext_id, {
                            "Risk Level": "Unknown",
                            "Description": "No information available.",
                            "Solution": "Research before using."
                        })
                        extensions.append({
                            "Extension ID": ext_id,
                            "Risk Level": risk_info["Risk Level"],
                            "Description": risk_info["Description"],
                            "Solution": risk_info["Solution"]
                        })
                        i += 1
                    except OSError:
                        break  # No more keys
        except FileNotFoundError:
            continue  # Skip if the registry path doesn't exist
        except Exception as e:
            print(f"Error retrieving Chrome extensions from {reg_path}: {e}")

    return extensions

def save_results_to_csv(chrome_version, firefox_version, extensions, filename="browser_extension_scan.csv"):
    """Save scan results to a CSV file."""
    with open(filename, mode="w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["Browser", "Version", "Extension ID", "Risk Level", "Description", "Solution"])
        for ext in extensions:
            writer.writerow(["Google Chrome", chrome_version, ext["Extension ID"], ext["Risk Level"], ext["Description"], ext["Solution"]])
        writer.writerow(["Mozilla Firefox", firefox_version, "N/A", "N/A", "N/A", "N/A"])
    print(f"[+] CSV report saved to {filename}")

def save_results_to_json(chrome_version, firefox_version, extensions, filename="browser_extension_scan.json"):
    """Save scan results to a JSON file."""
    data = {
        "Google Chrome": {"Version": chrome_version, "Extensions": extensions},
        "Mozilla Firefox": {"Version": firefox_version, "Extensions": []}
    }
    with open(filename, "w") as file:
        json.dump(data, file, indent=4)
    print(f"[+] JSON report saved to {filename}")

def save_results_to_pdf(chrome_version, firefox_version, extensions, filename="browser_extension_scan.pdf"):
    """Save scan results to a PDF file."""
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Arial", "B", 16)
    pdf.cell(200, 10, "Browser Extension Scan Report", ln=True, align="C")
    pdf.ln(10)

    pdf.set_font("Arial", "B", 12)
    pdf.cell(200, 10, f"Google Chrome Version: {chrome_version}", ln=True)
    pdf.cell(200, 10, f"Mozilla Firefox Version: {firefox_version}", ln=True)
    pdf.ln(5)

    pdf.set_font("Arial", "B", 12)
    pdf.cell(200, 10, "Detected Chrome Extensions:", ln=True)
    pdf.set_font("Arial", "", 10)

    if extensions:
        for ext in extensions:
            pdf.cell(200, 10, f"Extension ID: {ext['Extension ID']}", ln=True)
            pdf.cell(200, 10, f"Risk Level: {ext['Risk Level']}", ln=True)
            pdf.cell(200, 10, f"Description: {ext['Description']}", ln=True)
            pdf.cell(200, 10, f"Solution: {ext['Solution']}", ln=True)
            pdf.ln(5)
    else:
        pdf.cell(200, 10, "No extensions found.", ln=True)

    pdf.output(filename)
    print(f"[+] PDF report saved to {filename}")

def main():
    print("\n[+] Scanning browser extensions...\n")

    chrome_version = get_chrome_version()
    firefox_version = get_firefox_version()
    chrome_extensions = get_chrome_extensions()

    print(f"Google Chrome Version: {chrome_version}")
    print(f"Mozilla Firefox Version: {firefox_version}\n")

    if chrome_extensions:
        print("[+] Chrome Extensions Found:")
        for ext in chrome_extensions:
            print(f"   - {ext['Extension ID']} (Risk: {ext['Risk Level']})")
    else:
        print("No Chrome extensions found.")

    save_results_to_csv(chrome_version, firefox_version, chrome_extensions)
    save_results_to_json(chrome_version, firefox_version, chrome_extensions)
    save_results_to_pdf(chrome_version, firefox_version, chrome_extensions)

    print("\n[+] Scan Complete.")

if __name__ == "__main__":
    main()
