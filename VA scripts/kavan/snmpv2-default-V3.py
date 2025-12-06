import subprocess

# Initialize counters
run_count = 0
total_scanned = 0
accessible_count = 0
no_access_count = 0

def check_snmp(ip):
    global accessible_count, no_access_count

    # Run snmpget to query specific OIDs: sysName and sysLocation
    result = subprocess.run(
        ['snmpget', '-v', '2c', '-c', 'public', ip, 'iso.3.6.1.2.1.1.5.0', 'iso.3.6.1.2.1.1.6.0'],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )

    # Get the output from the command
    output = result.stdout.decode('utf-8')
    error_output = result.stderr.decode('utf-8')

    # If the output contains the sysName and sysLocation, it's considered accessible
    if 'iso.3.6.1.2.1.1.5.0' in output and 'iso.3.6.1.2.1.1.6.0' in output:
        # Extract the sysName and sysLocation values
        sysname = extract_value(output, 'iso.3.6.1.2.1.1.5.0')
        syslocation = extract_value(output, 'iso.3.6.1.2.1.1.6.0')
        accessible_count += 1
        return "ACCESSIBLE", sysname, syslocation
    elif 'Timeout' in error_output or 'No Response' in error_output:
        no_access_count += 1
        return "NO ACCESS", None, None
    else:
        return "UNKNOWN", None, None

def extract_value(output, oid):
    # Extract the value for the specified OID from the snmpget output
    start = output.find(oid)
    if start != -1:
        # The value is after the '=' sign and may have "STRING:" prefix, remove that
        value = output[start:].split('=')[1].strip()
        if 'STRING:' in value:
            value = value.split('STRING:')[1].strip().replace('"', '')
        return value
    return None

def scan_ips(ip_list):
    global total_scanned
    accessible_ips = []
    no_access_ips = []

    # Iterate over the provided list of IPs
    for ip in ip_list:
        total_scanned += 1
        print(f"Checking IP: {ip}")
        status, sysname, syslocation = check_snmp(ip)
        if status == "ACCESSIBLE":
            print(f"Result for {ip}: Name={sysname}, Location={syslocation}\n")
            accessible_ips.append(f"{ip} - Name: {sysname} and Location: {syslocation}")
        else:
            print(f"Result for {ip}: No SNMP access\n")
            no_access_ips.append(ip)

    # Write the IPs and their sysName and sysLocation to 'accessible.txt'
    with open('accessible.txt', 'w') as accessible_file:
        for ip_info in accessible_ips:
            accessible_file.write(f"{ip_info}\n\n")  # Adding a new line after each entry
    
    # Write the IPs that do not have SNMP access to 'no_access.txt'
    with open('no_access.txt', 'w') as no_access_file:
        for ip in no_access_ips:
            no_access_file.write(f"{ip}\n")

def print_statistics():
    global run_count, total_scanned, accessible_count, no_access_count
    print("\nStatistics:")
    print(f"Script run count: {run_count}")
    print(f"Total IPs scanned: {total_scanned}")
    print(f"Accessible IPs: {accessible_count}")
    print(f"IPs with no access: {no_access_count}")

def load_ips_from_file(file_path):
    # Load IPs from a file
    with open(file_path, 'r') as file:
        ip_list = [line.strip() for line in file.readlines() if line.strip()]
    return ip_list

if __name__ == '__main__':
    # Increment the run count
    run_count += 1
    
    # Define the path to your IP file
    file_path = 'FILATEX/IPs.txt'  # Change this to your file's path
    
    # Load the IPs from the file
    ip_list = load_ips_from_file(file_path)
    
    # Print the total number of IPs loaded
    print(f"Total IPs in the list: {len(ip_list)}")
    
    # Scan the IPs
    scan_ips(ip_list)
    
    # Print the statistics
    print_statistics()
