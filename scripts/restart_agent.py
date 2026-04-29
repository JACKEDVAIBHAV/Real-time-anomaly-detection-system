"""
Start the RPi agent properly (pi has NOPASSWD sudo).
Uses setsid to fully detach from the SSH session.
"""
import paramiko, time, os
from scp import SCPClient

ROOT      = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SERVER_IP = '10.58.215.254'
PI_HOST   = '10.58.215.87'  # Pi IP (from ARP: b8-27-eb MAC = RPi)

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(PI_HOST, username='pi', password='raspberry', timeout=10)
print("Connected")

def r(cmd, wait=2):
    _, o, e = ssh.exec_command(cmd)
    time.sleep(wait)
    out = o.read().decode(errors='replace').strip()
    err = e.read().decode(errors='replace').strip()
    combined = '\n'.join(filter(None, [out, err]))
    if combined: print(combined)
    return out

# Kill old agents
print("\n=== Kill stale agents ===")
r('sudo pkill -9 -f rpi_agent.py 2>/dev/null; sleep 2; echo done', wait=3)

# Upload latest rpi_agent.py
print("\n=== Uploading rpi_agent.py ===")
scp = SCPClient(ssh.get_transport())
scp.put(os.path.join(ROOT, 'rpi_agent', 'rpi_agent.py'), '/home/pi/rpi_monitor/rpi_agent.py')
scp.close()
print("Uploaded OK")

# Clear log
r('truncate -s 0 /home/pi/rpi_monitor/agent.log', wait=1)

# Use setsid to fully detach (works with exec_command, no pty)
# setsid creates a new session so closing SSH doesn't kill the process
cmd = (
    f'setsid sudo python3 /home/pi/rpi_monitor/rpi_agent.py '
    f'--server {SERVER_IP} '
    f'>> /home/pi/rpi_monitor/agent.log 2>&1 < /dev/null &'
)
print(f"\n=== Starting agent ===\n{cmd}")
_, o, e = ssh.exec_command(cmd)
time.sleep(6)  # Let it initialize

# Check results
print("\n=== Process status ===")
r('ps aux | grep rpi_agent | grep -v grep || echo NOT_RUNNING', wait=2)
print("\n=== Agent log ===")
r('cat /home/pi/rpi_monitor/agent.log', wait=2)

ssh.close()
print("\nDone.")
