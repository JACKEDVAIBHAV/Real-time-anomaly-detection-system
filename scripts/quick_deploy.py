"""
Quick deploy: SCP files to RPi and start the agent.
Uses paramiko so no interactive password prompt is needed.
"""

import paramiko
from scp import SCPClient
import os, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PI_HOST = "10.178.16.87"
PI_USER = "pi"
PI_PASS = "raspberry"
SERVER_IP = "10.178.16.254"
REMOTE_DIR = "/home/pi/rpi_monitor"

# Files to upload: (local_path_relative_to_ROOT, remote_filename)
FILES = [
    ("rpi_agent/rpi_agent.py",     "rpi_agent.py"),
    ("rpi_agent/rpi_monitor.py",   "rpi_monitor.py"),
    ("ml/feature_extractor.py",    "feature_extractor.py"),
    ("config.yaml",                "config.yaml"),
    ("requirements_rpi.txt",       "requirements_rpi.txt"),
]

def main():
    print(f"Connecting to Raspberry Pi at {PI_HOST}...")
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(PI_HOST, username=PI_USER, password=PI_PASS, timeout=15)
    print("Connected!")

    # Create remote directory
    ssh.exec_command(f"mkdir -p {REMOTE_DIR}")
    time.sleep(1)

    # Upload files
    scp = SCPClient(ssh.get_transport())
    for local_rel, remote_name in FILES:
        local_path = os.path.join(ROOT, local_rel)
        if os.path.exists(local_path):
            remote_path = f"{REMOTE_DIR}/{remote_name}"
            print(f"  Uploading {local_rel} -> {remote_path}")
            scp.put(local_path, remote_path)
        else:
            print(f"  [SKIP] {local_rel} not found")
    scp.close()
    print("Files uploaded!")

    # Install deps
    print("Installing dependencies on Pi...")
    stdin, stdout, stderr = ssh.exec_command(
        f"cd {REMOTE_DIR} && pip3 install scapy psutil numpy pyyaml 2>&1"
    )
    print(stdout.read().decode()[-500:])  # Last 500 chars

    # Kill any existing agent
    print("Stopping any existing agent...")
    ssh.exec_command("sudo pkill -f rpi_agent.py 2>/dev/null")
    time.sleep(2)

    # Start agent
    print(f"Starting agent (server={SERVER_IP})...")
    cmd = f"cd {REMOTE_DIR} && sudo nohup python3 rpi_agent.py --server {SERVER_IP} > agent.log 2>&1 &"
    ssh.exec_command(cmd)
    time.sleep(3)

    # Check if running
    stdin, stdout, stderr = ssh.exec_command("ps aux | grep rpi_agent | grep -v grep")
    result = stdout.read().decode()
    if result:
        print(f"Agent is RUNNING!")
        print(f"  {result.strip()}")
    else:
        print("Agent may not have started. Checking log...")
        stdin, stdout, stderr = ssh.exec_command(f"tail -20 {REMOTE_DIR}/agent.log")
        print(stdout.read().decode())

    ssh.close()
    print("\nDone! Check the server for incoming connections.")

if __name__ == "__main__":
    main()
