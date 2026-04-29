"""
Attack Simulator - Simulates multiple attack types against the Raspberry Pi
to trigger real alerts on the dashboard.

Attack types:
  1. SSH Brute Force   - Multiple failed SSH login attempts
  2. CPU Stress        - Spikes Pi CPU to trigger high_cpu alert
  3. Connection Spike  - Opens many TCP connections to trigger connection_spike
  4. Port Scan Sim     - Injects into auth.log to trigger port scan alert

Usage:
  python scripts/simulate_attacks.py [--all | --ssh | --cpu | --connections | --ddos]
"""

import paramiko
import socket
import time
import argparse
import threading
import sys
import os

PI_HOST   = '10.58.215.87'
PI_USER   = 'pi'
PI_PASS   = 'raspberry'
PI_PORT   = 22
PI_TCP_PORT = 5555  # Detection server port (on laptop, but we'll use 22 for Pi)

# ----- Helpers -----

def ssh_connect():
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(PI_HOST, username=PI_USER, password=PI_PASS, timeout=10)
    return ssh

def run_on_pi(ssh, cmd, wait=2):
    _, o, e = ssh.exec_command(cmd)
    time.sleep(wait)
    return o.read().decode(errors='replace').strip()

# ===========================
# ATTACK 1: SSH Brute Force
# ===========================
def simulate_ssh_brute_force(attempts=8):
    """
    Attempt SSH logins with wrong passwords.
    This writes to /var/log/auth.log which SSHMonitor reads.
    """
    print(f"\n[ATTACK 1] SSH Brute Force — {attempts} failed login attempts")
    print(f"           Targeting: {PI_HOST}:22")

    for i in range(attempts):
        try:
            ssh = paramiko.SSHClient()
            ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            # Attempt with wrong password
            ssh.connect(
                PI_HOST, username='admin',
                password=f'wrongpassword{i}',
                timeout=3, allow_agent=False, look_for_keys=False
            )
            ssh.close()
        except paramiko.AuthenticationException:
            print(f"  [{i+1}/{attempts}] Failed auth (expected) ✓")
        except Exception as e:
            print(f"  [{i+1}/{attempts}] Error: {e}")
        time.sleep(0.3)

    print("  → SSH brute force complete. Check dashboard for 'ssh_brute_force' alert.\n")

# ===========================
# ATTACK 2: CPU Stress
# ===========================
def simulate_cpu_stress(duration=30):
    """
    Run a CPU stress test on the Pi using Python to spike CPU > 90%.
    """
    print(f"\n[ATTACK 2] CPU Stress — running for {duration}s on Pi")
    print(f"           Targeting: {PI_HOST}")

    ssh = ssh_connect()

    # Python-based stress (no 'stress' package needed)
    cmd = (
        f"python3 -c \""
        f"import time, threading; "
        f"stop=[False]; "
        f"[threading.Thread(target=lambda: [None for _ in iter(int, 1) if stop[0]], daemon=True).start() for _ in range(4)]; "
        f"t=time.time(); "
        f"[None for _ in iter(lambda: time.time()-t < {duration} or stop.__setitem__(0,True), True)]; "
        f"\" &"
    )

    # Simpler approach: just run a tight loop
    stress_cmd = (
        f"python3 -c \""
        f"import time; t=time.time(); "
        f"x=0; "
        f"[(x:=x+1) for _ in range(10**8) if time.time()-t<{duration}]"
        f"\" > /dev/null 2>&1 &"
    )

    print(f"  Running CPU stress for {duration}s...")
    run_on_pi(ssh, stress_cmd, wait=2)

    # Also run multiple cores
    for _ in range(3):
        run_on_pi(ssh, stress_cmd, wait=0)

    print(f"  → CPU stress started. Dashboard should show spike in ~{duration//2}s.")
    print(f"    Waiting {duration}s for alert trigger...\n")
    ssh.close()

# ===========================
# ATTACK 3: Connection Spike
# ===========================
def simulate_connection_spike(num_connections=80):
    """
    Open many simultaneous TCP connections to the Pi's SSH port.
    SystemMetricsCollector watches net_connections count.
    """
    print(f"\n[ATTACK 3] Connection Spike — {num_connections} simultaneous connections")
    print(f"           Targeting: {PI_HOST}:22")

    sockets = []
    connected = 0

    def open_conn():
        nonlocal connected
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(10)
            s.connect((PI_HOST, PI_PORT))
            sockets.append(s)
            connected += 1
        except Exception:
            pass

    threads = []
    for i in range(num_connections):
        t = threading.Thread(target=open_conn)
        t.start()
        threads.append(t)
        if i % 10 == 0:
            print(f"  Opening connections... {i}/{num_connections}")

    for t in threads:
        t.join(timeout=5)

    print(f"  Opened {connected}/{num_connections} connections")
    print(f"  Holding for 15s to let detection trigger...")
    time.sleep(15)

    # Close all
    for s in sockets:
        try: s.close()
        except: pass

    print(f"  → Connection spike complete.\n")

# ===========================
# ATTACK 4: Inject Auth Log
# ===========================
def inject_auth_log_entries(source_ip='192.168.1.100', count=10):
    """
    Directly inject fake SSH failure entries into auth.log on Pi.
    This guarantees SSHMonitor detects it even without real failed logins.
    """
    print(f"\n[ATTACK 4] Auth Log Injection — {count} entries from {source_ip}")

    ssh = ssh_connect()
    timestamp = time.strftime('%b %d %H:%M:%S')

    for i in range(count):
        entry = (
            f"{timestamp} raspberrypi sshd[{9999+i}]: "
            f"Failed password for invalid user admin from {source_ip} port {40000+i} ssh2"
        )
        run_on_pi(ssh, f'echo "{entry}" | sudo tee -a /var/log/auth.log > /dev/null', wait=0.5)
        print(f"  [{i+1}/{count}] Injected: Failed password from {source_ip}")

    print(f"  → Log injection complete. SSHMonitor will detect on next collection cycle.\n")
    ssh.close()


# ===========================
# ATTACK 5: UDP Flood (DDoS Sim)
# ===========================
def simulate_ddos(duration=15, thread_count=10):
    """
    Simulate a DDoS attack by flooding the target with UDP packets.
    """
    print(f"\n[ATTACK 5] DDoS Simulation (UDP Flood) — running for {duration}s")
    print(f"           Targeting: {PI_HOST}:80")
    
    stop_attack = False

    def udp_flood():
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        bytes_to_send = b"X" * 1024 # 1KB payload
        while not stop_attack:
            try:
                sock.sendto(bytes_to_send, (PI_HOST, 80))
            except Exception:
                pass

    threads = []
    for _ in range(thread_count):
        t = threading.Thread(target=udp_flood)
        t.daemon = True
        t.start()
        threads.append(t)

    print(f"  Flooding started with {thread_count} threads...")
    for i in range(duration, 0, -1):
        if i % 5 == 0 or i == duration:
            print(f"  ... continuing attack ({i}s remaining)")
        time.sleep(1)

    stop_attack = True
    print("  → DDoS simulation complete. Check dashboard for traffic spike alerts.\n")

# ===========================
# Main
# ===========================
def main():
    parser = argparse.ArgumentParser(
        description='Simulate attacks against Raspberry Pi to test detection'
    )
    parser.add_argument('--all',         action='store_true', help='Run all simulations')
    parser.add_argument('--ssh',         action='store_true', help='SSH brute force (real failed logins)')
    parser.add_argument('--inject',      action='store_true', help='Inject fake entries into auth.log')
    parser.add_argument('--cpu',         action='store_true', help='CPU stress test')
    parser.add_argument('--connections', action='store_true', help='Connection spike')
    parser.add_argument('--ddos',        action='store_true', help='DDoS Simulation (UDP Flood)')
    args = parser.parse_args()

    if not any(vars(args).values()):
        parser.print_help()
        print("\n[TIP] Run --all to trigger all attack types at once!\n")
        sys.exit(0)

    print("=" * 55)
    print("  Real-Time Anomaly Detection — Attack Simulator")
    print(f"  Target Pi: {PI_HOST}")
    print(f"  Watch the dashboard: http://localhost:8080")
    print("=" * 55)

    if args.all or args.inject:
        inject_auth_log_entries(source_ip='10.20.30.40', count=10)
        time.sleep(2)

    if args.all or args.ssh:
        simulate_ssh_brute_force(attempts=8)
        time.sleep(2)

    if args.all or args.connections:
        simulate_connection_spike(num_connections=80)
        time.sleep(2)

    if args.all or args.ddos:
        simulate_ddos(duration=15)
        time.sleep(2)

    if args.all or args.cpu:
        simulate_cpu_stress(duration=25)
        time.sleep(30)  # Wait for alert to trigger

    print("=" * 55)
    print("  All simulations complete!")
    print("  Check http://localhost:8080 for triggered alerts.")
    print("=" * 55)


if __name__ == '__main__':
    main()
