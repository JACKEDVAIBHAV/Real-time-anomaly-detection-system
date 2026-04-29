"""
Find Raspberry Pi on Network
Scans the local network to find Raspberry Pi devices
"""

import socket
import subprocess
import re
import ipaddress

def get_local_network():
    """Get local network range"""
    try:
        # Get local IP
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
        
        # Get network range (assume /24)
        network = ipaddress.IPv4Network(f"{local_ip}/24", strict=False)
        return str(network), local_ip
    except Exception as e:
        print(f"Error getting local network: {e}")
        return None, None

def scan_network_arp():
    """Use ARP to find devices on network"""
    print("Scanning network using ARP...")
    
    try:
        # Run arp -a command
        result = subprocess.run(['arp', '-a'], capture_output=True, text=True)
        output = result.stdout
        
        devices = []
        for line in output.split('\n'):
            # Look for IP addresses
            ip_match = re.search(r'(\d+\.\d+\.\d+\.\d+)', line)
            if ip_match:
                ip = ip_match.group(1)
                # Skip broadcast and gateway
                if not ip.endswith('.255') and not ip.endswith('.1'):
                    devices.append(ip)
        
        return devices
    except Exception as e:
        print(f"Error scanning network: {e}")
        return []

def test_ssh_port(ip, timeout=1):
    """Test if SSH port is open"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        result = sock.connect_ex((ip, 22))
        sock.close()
        return result == 0
    except:
        return False

def main():
    print("=" * 70)
    print("  FIND RASPBERRY PI ON NETWORK")
    print("=" * 70)
    print()
    
    network, local_ip = get_local_network()
    
    if not network:
        print("Could not determine local network")
        return
    
    print(f"Your laptop IP: {local_ip}")
    print(f"Network range: {network}")
    print()
    
    # Scan network
    devices = scan_network_arp()
    
    if not devices:
        print("No devices found. Try running: arp -a")
        return
    
    print(f"Found {len(devices)} devices on network")
    print()
    print("Testing for SSH access (port 22)...")
    print()
    
    ssh_devices = []
    for ip in devices:
        if test_ssh_port(ip):
            ssh_devices.append(ip)
            print(f"  ✓ {ip} - SSH port open")
    
    if not ssh_devices:
        print("  No devices with SSH found")
        print()
        print("Manual steps:")
        print("  1. On Raspberry Pi, run: hostname -I")
        print("  2. Update config.yaml with the IP address")
    else:
        print()
        print("=" * 70)
        print(f"  Found {len(ssh_devices)} device(s) with SSH open")
        print("=" * 70)
        print()
        
        if len(ssh_devices) == 1:
            print(f"Likely Raspberry Pi IP: {ssh_devices[0]}")
            print()
            print(f"Update config.yaml:")
            print(f'  host: "{ssh_devices[0]}"')
        else:
            print("Multiple devices with SSH found:")
            for ip in ssh_devices:
                print(f"  - {ip}")
            print()
            print("Try connecting to each one to find your Raspberry Pi")
    
    print()
    print("=" * 70)

if __name__ == '__main__':
    main()
