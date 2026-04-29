"""
Force kill old agent, upload fixed rpi_agent.py, and clean restart.
"""
import paramiko
from scp import SCPClient
import time, os, sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

HOST      = 'raspberrypi'
USER      = 'pi'
PASS      = 'raspberry'
SERVER_IP = '10.58.215.254'
ROOT      = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, username=USER, password=PASS, timeout=10)
print("Connected to Pi\n")

def run(cmd, wait=2):
    _, o, e = ssh.exec_command(cmd)
    time.sleep(wait)
    o_txt = o.read().decode(errors='replace').strip()
    e_txt = e.read().decode(errors='replace').strip()
    if o_txt: print(o_txt)
    # Only print stderr if it's not a common harmless warning
    if e_txt and 'WARNING' not in e_txt and 'hint' not in e_txt.lower():
        print('  [err]', e_txt[:200])

# 1. Force kill all rpi_agent processes
print("=== [1] Force killing all rpi_agent processes ===")
run('sudo pkill -9 -f rpi_agent.py; sleep 2; echo "all killed"', wait=3)

# 2. Upload fixed agent
print("=== [2] Uploading fixed rpi_agent.py ===")
scp = SCPClient(ssh.get_transport())
scp.put(os.path.join(ROOT, 'rpi_agent', 'rpi_agent.py'), '/home/pi/rpi_monitor/rpi_agent.py')
scp.close()
print("Uploaded OK")

# 3. Verify fix is in file on Pi
print("\n=== [3] Verifying fix in deployed file ===")
run("grep -n 'data_packet.get' /home/pi/rpi_monitor/rpi_agent.py || echo 'FIX NOT FOUND'", wait=1)

# 4. Clear old log
run("echo '' > /home/pi/rpi_monitor/agent.log", wait=1)

# 5. Start fresh
print("\n=== [4] Starting agent ===")
run("cd /home/pi/rpi_monitor && nohup sudo python3 rpi_agent.py --server " + SERVER_IP + " > /home/pi/rpi_monitor/agent.log 2>&1 &", wait=3)
time.sleep(5)

# 6. Check log
print("\n=== [5] Agent log ===")
run("tail -20 /home/pi/rpi_monitor/agent.log", wait=1)

# 7. Process status
print("\n=== [6] Process status ===")
run("ps aux | grep rpi_agent | grep -v grep || echo 'NOT RUNNING'", wait=1)

ssh.close()
print("\nDone.")
