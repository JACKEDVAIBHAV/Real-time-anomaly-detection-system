#!/bin/bash
# Quick setup script to run on Raspberry Pi
# This will check SSH status and provide next steps

echo "=========================================="
echo "  Raspberry Pi Monitoring Agent Setup"
echo "=========================================="
echo ""

# Check SSH status
echo "1. Checking SSH service..."
sudo systemctl status ssh | grep "Active:"
echo ""

# Get IP address
echo "2. Raspberry Pi IP addresses:"
hostname -I
echo ""

# Check if SSH is listening
echo "3. Checking SSH port 22..."
sudo netstat -tlnp | grep :22 || ss -tlnp | grep :22
echo ""

# Python version
echo "4. Python version:"
python3 --version
echo ""

# Network interface
echo "5. Network interfaces:"
ip addr show | grep "inet " | grep -v "127.0.0.1"
echo ""

echo "=========================================="
echo "  Next Steps:"
echo "=========================================="
echo ""
echo "If SSH is running, from your laptop run:"
echo "  python deploy_to_rpi.py --server-ip 10.160.106.254"
echo ""
echo "Or manually install on this Raspberry Pi:"
echo "  1. Create directory: mkdir -p ~/rpi_monitor"
echo "  2. Transfer files from laptop to ~/rpi_monitor/"
echo "  3. Install deps: pip3 install scapy psutil numpy pyyaml"
echo "  4. Run agent: sudo python3 ~/rpi_monitor/rpi_agent.py --server 10.160.106.254"
echo ""
