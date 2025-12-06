import pexpect

# Initialize counters
run_count = 0
total_scanned = 0
accessible_count = 0
no_access_count = 0

# Define groups of IPs and their respective credentials (username:password)
# Example: 'group_name': (username, password, [list_of_ips])
ip_groups = {
    'group1': ('administrator', 'Pa$$w0rd', ['10.205.12.249','10.205.12.252','10.205.12.253','10.205.12.241','10.205.12.240','10.205.12.210','10.205.12.201','10.205.12.235','10.205.12.223','10.205.12.251','10.205.12.221','10.205.12.211','10.205.12.204','10.205.12.205','10.205.12.144'])
    #'group2': ('admin', 'password2', ['10.205.37.100', '10.205.37.101']),
    #'group3': ('user', 'password3', ['10.205.38.100', '10.205.38.101', '10.205.38.102']),
    # Add more groups with respective IPs here
}

def check_wmi(ip, username, password):
    global accessible_count, no_access_count

    try:
        # Run rpcclient and handle the password prompt interactively using pexpect
        child = pexpect.spawn(f'rpcclient -U {username} {ip} -c "srvinfo"')
        
        # Wait for the password prompt
        child.expect('Password:')
        
        # Send the password
        child.sendline(password)
        
        # Wait for the command to complete
        child.expect(pexpect.EOF)
        
        # Get the output from rpcclient
        output = child.before.decode('utf-8')
        
        # Check if the output contains "srvinfo", which indicates successful connection
        if "srvinfo" in output:
            accessible_count += 1
            return "ACCESSIBLE", output
        else:
            no_access_count += 1
            return "NO ACCESS", None

    except pexpect.exceptions.TIMEOUT:
        no_access_count += 1
        return "TIMEOUT", None
    except Exception as e:
        no_access_count += 1
        print(f"Error with IP {ip}: {str(e)}")
        return "ERROR", None

def scan_ip_group(group_name, username, password, ip_list):
    global total_scanned
    accessible_ips = []
    no_access_ips = []

    # Iterate over the list of IPs in the current group
    for ip in ip_list:
        total_scanned += 1
        print(f"Checking IP: {ip} in group {group_name}")
        status, output = check_wmi(ip, username, password)
        if status == "ACCESSIBLE":
            print(f"Result for {ip}: WMI is available\n")
            accessible_ips.append(f"{ip} - WMI is accessible")
        else:
            print(f"Result for {ip}: No WMI access\n")
            no_access_ips.append(ip)

    # Write the IPs with accessible WMI to 'accessible.txt'
    with open('accessible.txt', 'a') as accessible_file:
        for ip_info in accessible_ips:
            accessible_file.write(f"{ip_info}\n\n")  # Adding a new line after each entry
    
    # Write the IPs that do not have WMI access to 'no_access.txt'
    with open('no_access.txt', 'a') as no_access_file:
        for ip in no_access_ips:
            no_access_file.write(f"{ip}\n")

def scan_ip_groups(ip_groups):
    global run_count
    run_count += 1

    # Iterate through each group and scan the corresponding IPs
    for group_name, (username, password, ip_list) in ip_groups.items():
        scan_ip_group(group_name, username, password, ip_list)

def print_statistics():
    global run_count, total_scanned, accessible_count, no_access_count
    print("\nStatistics:")
    print(f"Script run count: {run_count}")
    print(f"Total IPs scanned: {total_scanned}")
    print(f"Accessible IPs: {accessible_count}")
    print(f"IPs with no access: {no_access_count}")

if __name__ == '__main__':
    # Print the total number of IPs loaded
    total_ips = sum(len(ips) for _, _, ips in ip_groups.values())
    print(f"Total IPs in all groups: {total_ips}")
    
    # Scan the IPs in all groups
    scan_ip_groups(ip_groups)
    
    # Print the statistics
    print_statistics()
