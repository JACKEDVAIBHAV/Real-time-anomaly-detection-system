"""
Test Connection to Raspberry Pi
Verify SSH connectivity and network setup
"""

import paramiko
import yaml
import socket
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('ConnectionTest')


def get_local_ip():
    """Get local IP address"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
        return local_ip
    except Exception as e:
        logger.error(f"Could not determine local IP: {e}")
        return None


def test_ssh_connection(host, username, password):
    """Test SSH connection to Raspberry Pi"""
    try:
        logger.info(f"Testing SSH connection to {host}...")
        
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(
            hostname=host,
            username=username,
            password=password,
            timeout=10
        )
        
        # Test command execution
        stdin, stdout, stderr = ssh.exec_command('uname -a')
        output = stdout.read().decode()
        
        logger.info(f"✓ SSH connection successful!")
        logger.info(f"  System: {output.strip()}")
        
        # Check Python version
        stdin, stdout, stderr = ssh.exec_command('python3 --version')
        python_version = stdout.read().decode().strip()
        logger.info(f"  Python: {python_version}")
        
        # Check network interface
        stdin, stdout, stderr = ssh.exec_command('ip addr show')
        network_info = stdout.read().decode()
        logger.info(f"  Network interfaces available")
        
        ssh.close()
        return True
        
    except Exception as e:
        logger.error(f"✗ SSH connection failed: {e}")
        return False


def test_network_connectivity(host):
    """Test network connectivity"""
    try:
        logger.info(f"Testing network connectivity to {host}...")
        
        # Try to resolve hostname
        ip = socket.gethostbyname(host)
        logger.info(f"✓ Hostname resolved to: {ip}")
        
        # Try to connect to SSH port
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        result = sock.connect_ex((host, 22))
        sock.close()
        
        if result == 0:
            logger.info(f"✓ SSH port (22) is open")
            return True
        else:
            logger.error(f"✗ SSH port (22) is not accessible")
            return False
            
    except Exception as e:
        logger.error(f"✗ Network connectivity test failed: {e}")
        return False


def main():
    print("=" * 70)
    print("  RASPBERRY PI CONNECTION TEST")
    print("=" * 70)
    print()
    
    # Load config
    try:
        with open('config.yaml', 'r') as f:
            config = yaml.safe_load(f)
    except Exception as e:
        logger.error(f"Failed to load config.yaml: {e}")
        return
    
    rpi_config = config['raspberry_pi']
    host = rpi_config['host']
    username = rpi_config['username']
    password = rpi_config['password']
    
    # Get local IP
    local_ip = get_local_ip()
    if local_ip:
        logger.info(f"Your laptop IP: {local_ip}")
        logger.info(f"Use this IP in deployment: {local_ip}")
    print()
    
    # Test network connectivity
    network_ok = test_network_connectivity(host)
    print()
    
    # Test SSH connection
    if network_ok:
        ssh_ok = test_ssh_connection(host, username, password)
        print()
        
        if ssh_ok:
            print("=" * 70)
            print("  ✓ ALL TESTS PASSED")
            print("=" * 70)
            print()
            print("  You can now deploy the monitoring agent:")
            print(f"    python deploy_to_rpi.py --server-ip {local_ip}")
            print()
            print("  Or start the complete system:")
            print(f"    python start_monitoring.py")
            print()
        else:
            print("=" * 70)
            print("  ✗ SSH CONNECTION FAILED")
            print("=" * 70)
            print()
            print("  Troubleshooting:")
            print("  1. Verify SSH is enabled on Raspberry Pi")
            print("  2. Check username and password in config.yaml")
            print("  3. Try connecting manually: ssh root@raspberrypi.local")
            print()
    else:
        print("=" * 70)
        print("  ✗ NETWORK CONNECTION FAILED")
        print("=" * 70)
        print()
        print("  Troubleshooting:")
        print("  1. Verify Raspberry Pi is powered on")
        print("  2. Check network connection (same network as laptop)")
        print("  3. Try pinging: ping raspberrypi.local")
        print("  4. Update 'host' in config.yaml with RPi IP address")
        print()


if __name__ == '__main__':
    main()
