"""
Start Monitoring System
Main launcher for the complete monitoring system
"""

import subprocess
import sys
import time
import socket
import argparse
import webbrowser
import yaml
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('Launcher')


def get_local_ip():
    """Get local IP address"""
    try:
        # Create a socket to determine local IP
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
        return local_ip
    except Exception as e:
        logger.error(f"Could not determine local IP: {e}")
        return "127.0.0.1"


def start_server():
    """Start the detection server"""
    logger.info("Starting detection server...")
    
    try:
        server_process = subprocess.Popen(
            [sys.executable, "detection_server.py"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        # Wait a bit for server to start
        time.sleep(3)
        
        if server_process.poll() is None:
            logger.info("✓ Detection server started")
            return server_process
        else:
            logger.error("✗ Detection server failed to start")
            return None
            
    except Exception as e:
        logger.error(f"Failed to start server: {e}")
        return None


def deploy_to_rpi(server_ip, auto_deploy=False):
    """Deploy agent to Raspberry Pi"""
    logger.info("Deploying to Raspberry Pi...")
    
    try:
        if auto_deploy:
            subprocess.run(
                [sys.executable, "deploy_to_rpi.py", "--server-ip", server_ip],
                check=True
            )
            logger.info("✓ Deployed to Raspberry Pi")
        else:
            logger.info(f"\nTo deploy manually, run:")
            logger.info(f"  python deploy_to_rpi.py --server-ip {server_ip}")
            
    except Exception as e:
        logger.error(f"Deployment failed: {e}")
        logger.info("You can deploy manually later using deploy_to_rpi.py")


def open_dashboard(port=8080):
    """Open dashboard in browser"""
    time.sleep(2)
    url = f"http://localhost:{port}"
    logger.info(f"Opening dashboard: {url}")
    
    try:
        webbrowser.open(url)
    except Exception as e:
        logger.error(f"Could not open browser: {e}")
        logger.info(f"Please open manually: {url}")


def main():
    parser = argparse.ArgumentParser(description='Start Real-Time Attack Detection System')
    parser.add_argument('--no-deploy', action='store_true', help='Do not deploy to Raspberry Pi')
    parser.add_argument('--auto-deploy', action='store_true', help='Automatically deploy to RPi')
    parser.add_argument('--no-browser', action='store_true', help='Do not open browser')
    parser.add_argument('--server-ip', help='Override server IP address')
    
    args = parser.parse_args()
    
    # Load config
    with open('config.yaml', 'r') as f:
        config = yaml.safe_load(f)
    
    dashboard_port = config['server']['dashboard_port']
    
    # Get local IP
    server_ip = args.server_ip or get_local_ip()
    
    print("=" * 70)
    print("  🛡️  RASPBERRY PI REAL-TIME ATTACK DETECTION SYSTEM")
    print("=" * 70)
    print()
    print(f"Server IP: {server_ip}")
    print(f"Dashboard: http://localhost:{dashboard_port}")
    print()
    print("=" * 70)
    print()
    
    # Start detection server
    server_process = start_server()
    
    if not server_process:
        logger.error("Cannot continue without server. Exiting.")
        return
    
    # Deploy to Raspberry Pi
    if not args.no_deploy:
        deploy_to_rpi(server_ip, args.auto_deploy)
    
    # Open dashboard
    if not args.no_browser:
        open_dashboard(dashboard_port)
    
    print()
    print("=" * 70)
    print("  SYSTEM RUNNING")
    print("=" * 70)
    print()
    print("  • Detection Server: ACTIVE")
    print(f"  • Dashboard: http://localhost:{dashboard_port}")
    print(f"  • Waiting for Raspberry Pi connection...")
    print()
    print("  Press Ctrl+C to stop")
    print("=" * 70)
    print()
    
    try:
        # Wait for server process
        server_process.wait()
    except KeyboardInterrupt:
        logger.info("\nShutting down...")
        server_process.terminate()
        server_process.wait()
        logger.info("System stopped")


if __name__ == '__main__':
    main()
