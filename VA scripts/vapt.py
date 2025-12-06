import time
import subprocess

# Function to run commands
def run_command(command):
    print(f"Running command: {command}")
    process = subprocess.Popen(command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    stdout, stderr = process.communicate()  # Wait for the command to finish
    if process.returncode == 0:
        print(stdout.decode())  # Print the command output
    else:
        print(f"Error: {stderr.decode()}")  # Print any error

# Function to read IP addresses from a file
def get_ips_from_file(file_path):
    with open(file_path, 'r') as file:
        # Read all content and remove spaces and line breaks
        content = file.read().strip()
        # Handle comma-separated or space-separated IPs
        ips = content.replace(",", " ").split()
    return ips

# Main script
def main():
    # Get the file name from the user
    file_name = input("Enter the path to the IP address file: ")
    
    try:
        ips = get_ips_from_file(file_name)
    except FileNotFoundError:
        print(f"File not found: {file_name}")
        return
    
    # List of nmap commands
    commands = [
        "sudo nmap -sV {ip}",
        "sudo nmap -A {ip}",
        "sudo nmap -Pn {ip}",
        "sudo nmap --script smb-enum-shares -p 445 {ip}",
        "sudo nmap --script smb-vuln-ms17-010 {ip}"
    ]
    
    # Loop through the IPs and commands
    for ip in ips:
        print(f"Scanning IP: {ip}")
        for i, command in enumerate(commands):
            run_command(command.format(ip=ip))
            # Check if it's the last command
            if i != len(commands) - 1:
                print("Waiting for 5 seconds before running the next command...\n")
                time.sleep(5)
            else:
                print("#################################FINISHED#################################\n\n")

if __name__ == "__main__":
    main()
