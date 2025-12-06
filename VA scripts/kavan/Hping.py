import subprocess
import time
import statistics
import re
import socket

# Function to read hostnames from the file
def read_hostnames(filename):
    with open(filename, 'r') as file:
        content = file.read().strip()
    # Split hostnames by commas or newlines
    hostnames = [hostname.strip() for hostname in content.replace(',', '\n').split()]
    return hostnames

# Function to resolve hostname to IP address
def resolve_hostname_to_ip(hostname):
    try:
        ip = socket.gethostbyname(hostname)
        return ip
    except socket.gaierror:
        return None

# Function to ping an IP and calculate the average response time
def ping_ip(ip, timeout=5, count=10):
    response_times = []
    try:
        for _ in range(count):
            # Use subprocess to ping the IP with a timeout for each ping
            response = subprocess.run(
                ["ping", "-c", "1", "-W", str(timeout), ip],  # "-c 1" for 1 packet, "-W {timeout}" for timeout in seconds
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                timeout=timeout
            )

            if response.returncode == 0:  # Successful ping response
                output = response.stdout.decode()
                # Look for the response time in the output using regular expressions
                match = re.search(r"time=(\d+\.?\d*)\s?ms", output)
                if match:
                    response_times.append(float(match.group(1)))
                time.sleep(0.2)  # 0.2 second delay between pings

    except subprocess.TimeoutExpired:
        # Timeout expired: if no response after the timeout period
        return None
    except Exception as e:
        print(f"Error pinging {ip}: {e}")
    
    # If we got any successful pings, return the average response time
    if response_times:
        return statistics.mean(response_times)
    else:
        return None

# Main function to process the hostnames
def process_hostnames(hostname_file):
    hostnames = read_hostnames(hostname_file)
    total_hostnames = len(hostnames)
    up_hosts = []
    down_hosts = []
    merged_hosts = []

    # Stats counters
    total_scanned = 0
    total_up = 0
    total_down = 0

    # Print out the number of hostnames to be scanned
    print(f"Total Hostnames to be scanned: {total_hostnames}")

    # Process each hostname
    for hostname in hostnames:
        total_scanned += 1
        print(f"\nScanning Host: {hostname}")

        # Resolve hostname to IP
        ip = resolve_hostname_to_ip(hostname)
        if ip is None:
            print(f"Cannot resolve IP for Host: {hostname}")
            continue  # Skip this hostname if no IP could be resolved

        # Ping the IP
        avg_response = ping_ip(ip)

        if avg_response is not None:
            # If response is received, consider it "up"
            print(f"Host {hostname} - {ip} is UP. Avg Response Time: {avg_response:.2f} ms")
            up_hosts.append(f"{hostname} - {ip}")
            merged_hosts.append(f"{hostname} {ip} UP")
            total_up += 1
        else:
            # If no response, consider it "down"
            print(f"Host {hostname} - {ip} is DOWN")
            down_hosts.append(f"{hostname} - {ip}")
            merged_hosts.append(f"{hostname} {ip} DOWN")
            total_down += 1

    # Show final stats
    print("\nScan Complete!")
    print(f"Total Hostnames scanned: {total_scanned}")
    print(f"Total UP Hosts: {total_up}")
    print(f"Total DOWN Hosts: {total_down}")

    # Save the UP and DOWN Hosts into separate files
    with open("UP.txt", "w") as up_file:
        up_file.write('\n'.join(up_hosts))

    with open("DOWN.txt", "w") as down_file:
        down_file.write('\n'.join(down_hosts))

    # Save the merged result to a new file
    with open("merged_status.txt", "w") as merged_file:
        merged_file.write('\n'.join(merged_hosts))

    print("\nResults saved in UP.txt, DOWN.txt, and merged_status.txt")

# Example usage
if __name__ == "__main__":
    hostname_file = input("Enter the path to the hostnames file: ")
    process_hostnames(hostname_file)