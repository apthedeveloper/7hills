import subprocess
import os
import time
import paramiko

def run_winpeas():
    script_path = os.path.join("dependencies", "winPEAS.bat")
    subprocess.run(["cmd.exe", "/c", script_path], shell=True)


def run_linpeas(remote_host, username, password):
    script_path = "./dependencies/linpeas.sh"

    try:
        # SSH Connection
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(remote_host, username=username, password=password, look_for_keys=False)

        # Start interactive shell session
        shell = ssh.invoke_shell()
        time.sleep(2)
        print(shell.recv(5000).decode(errors="ignore"))  # Print initial banner

        # Interactive user input for setup commands
        print("\nEnter the necessary setup commands (one per line). Type 'RUN' to start the script.")
        setup_commands = []
        while True:
            cmd = input("Enter command (or type 'RUN' to execute script): ").strip()
            if cmd.upper() == "RUN":
                break
            setup_commands.append(cmd)

        # Send setup commands dynamically
        for cmd in setup_commands:
            shell.send(cmd + "\n")
            time.sleep(2)
            print(shell.recv(5000).decode(errors="ignore"))  # Print device response

        # Use SFTP to transfer script
        sftp = ssh.open_sftp()
        remote_script_path = "/tmp/remote_script.sh"
        sftp.put(script_path, remote_script_path)
        sftp.close()
        print(f"Uploaded {script_path} to {remote_script_path}")

        # Make script executable & execute it
        shell.send(f"chmod +x {remote_script_path} && sh {remote_script_path}\n")
        time.sleep(2)

        # Read output continuously until finished
        output = ""
        last_output_time = time.time()
        timeout = 30  # Seconds of inactivity before assuming script is finished

        while True:
            if shell.recv_ready():
                chunk = shell.recv(4096).decode(errors="ignore")
                output += chunk
                print(chunk, end="")  # Print live output
                
                last_output_time = time.time()  # Reset timeout counter when output is received
            
            elif time.time() - last_output_time > timeout:
                print("\n✅ No new output detected for 30 seconds. Assuming linpeas.sh execution is complete.")
                break
            
            time.sleep(1)  # Prevent CPU overuse

        ssh.close()
    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    # run_winpeas()
    run_linpeas("192.168.50.1", "admin", "pfsense")