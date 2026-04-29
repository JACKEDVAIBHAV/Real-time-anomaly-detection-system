import paramiko
import os, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PI_HOST = "10.178.16.87"
PI_USER = "pi"
PI_PASS = "raspberry"
SERVER_IP = "10.178.16.254"
REMOTE_DIR = "/home/pi/rpi_monitor"

def main():
    print(f"Connecting to Raspberry Pi at {PI_HOST}...")
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(PI_HOST, username=PI_USER, password=PI_PASS, timeout=15)
    print("Connected!")

    # Install deps using apt to avoid compilation times and sudo issues
    print("Installing dependencies on Pi via apt...")
    stdin, stdout, stderr = ssh.exec_command(
        f"sudo apt update && sudo apt install -y python3-scapy python3-psutil python3-numpy python3-yaml"
    )
    print(stdout.read().decode())

    # Kill any existing agent
    print("Stopping any existing agent...")
    ssh.exec_command("sudo pkill -f rpi_agent.py 2>/dev/null")
    time.sleep(2)

    # Start agent
    print(f"Starting agent (server={SERVER_IP})...")
    cmd = f"cd {REMOTE_DIR} && sudo nohup python3 rpi_agent.py --server {SERVER_IP} > agent.log 2>&1 &"
    ssh.exec_command(cmd)
    time.sleep(3)
    
    # Check log
    stdin, stdout, stderr = ssh.exec_command(f"tail -n 10 {REMOTE_DIR}/agent.log")
    print(stdout.read().decode())

    ssh.close()
    print("\nDone!")

if __name__ == "__main__":
    main()
