"""
Diagnostic script - SSH into RPi and check agent status, logs, and connectivity
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import paramiko
import socket

HOST = 'raspberrypi'
USER = 'pi'
PASS = 'raspberry'
SERVER_PORT = 5555

print("=" * 55)
print("  RPi Agent Diagnostic")
print("=" * 55)

# 1. Check server listening
print(f"\n[1] Checking if detection server is listening on port {SERVER_PORT}...")
try:
    s = socket.socket()
    s.settimeout(2)
    s.bind(('', 0))
    # Just try to connect to ourselves
    s.close()
    print(f"    (Server check done via SSH from Pi side)")
except Exception as e:
    print(f"    Warning: {e}")

# 2. SSH in and check agent
print(f"\n[2] SSHing into {HOST} as {USER}...")
ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
try:
    ssh.connect(HOST, username=USER, password=PASS, timeout=10)
    print("    Connected!\n")
except Exception as e:
    print(f"    SSH FAILED: {e}")
    sys.exit(1)

def run(cmd, label):
    stdin, stdout, stderr = ssh.exec_command(cmd)
    out = stdout.read().decode().strip()
    err = stderr.read().decode().strip()
    print(f"--- {label} ---")
    if out: print(out)
    if err: print(f"[stderr] {err}")
    print()
    return out

# Check if agent process is running
run("ps aux | grep rpi_agent | grep -v grep || echo 'NOT RUNNING'", "Agent process")

# Show last 30 lines of agent log
run("tail -30 ~/rpi_monitor/agent.log 2>/dev/null || echo 'No agent.log found'", "Agent log (last 30 lines)")

# Check if server port is reachable from Pi
run(f"timeout 3 bash -c 'cat < /dev/null > /dev/tcp/$(hostname -I | awk \"{{print $1}}\" | sed \"s/[^ ]*$//\")/{SERVER_PORT}' 2>&1 && echo 'Port reachable' || nc -zv -w3 $(ip route | grep default | awk '{{print $3}}') {SERVER_PORT} 2>&1 || echo 'Cannot reach server port {SERVER_PORT}'", "Server port reachability from Pi")

# Try to find the laptop IP from Pi's perspective
run("ip route | grep default", "Pi default gateway (laptop should be on same subnet)")
run("hostname -I", "Pi IP address")
run("pip3 show scapy 2>/dev/null | grep Version || echo 'scapy not installed'", "Scapy version")
run("pip3 show psutil 2>/dev/null | grep Version || echo 'psutil not installed'", "psutil version")

ssh.close()
print("=" * 55)
print("Diagnostic complete.")
