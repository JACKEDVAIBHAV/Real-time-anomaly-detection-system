#!/usr/bin/env python3
"""
Manual Deployment Helper
Creates a single-file package that can be easily transferred to Raspberry Pi
"""

import base64
import os

def create_deployment_package():
    """Create a self-extracting deployment script"""
    
    files_to_package = [
        'rpi_agent.py',
        'rpi_monitor.py',
        'feature_extractor.py',
        'config.yaml'
    ]
    
    print("Creating deployment package...")
    
    # Read all files
    file_contents = {}
    for filename in files_to_package:
        if os.path.exists(filename):
            with open(filename, 'r', encoding='utf-8') as f:
                file_contents[filename] = f.read()
            print(f"  ✓ Packed {filename}")
        else:
            print(f"  ✗ Missing {filename}")
    
    # Create self-extracting script
    script = '''#!/usr/bin/env python3
"""
Self-Extracting Raspberry Pi Monitoring Agent
Run this script on your Raspberry Pi to deploy the monitoring agent
"""

import os
import base64

FILES = {
'''
    
    for filename, content in file_contents.items():
        encoded = base64.b64encode(content.encode('utf-8')).decode('ascii')
        script += f'    "{filename}": """{encoded}""",\n'
    
    script += '''}

def extract_files():
    """Extract files to current directory"""
    print("Extracting monitoring agent files...")
    
    # Create directory
    os.makedirs("rpi_monitor", exist_ok=True)
    os.chdir("rpi_monitor")
    
    for filename, encoded_content in FILES.items():
        content = base64.b64decode(encoded_content).decode('utf-8')
        with open(filename, 'w') as f:
            f.write(content)
        print(f"  ✓ Extracted {filename}")
    
    print("\\nFiles extracted to: ~/rpi_monitor/")
    print("\\nNext steps:")
    print("  1. Install dependencies:")
    print("     pip3 install scapy psutil numpy pyyaml")
    print("\\n  2. Start the agent:")
    print("     sudo python3 rpi_agent.py --server 10.160.106.254")

if __name__ == '__main__':
    extract_files()
'''
    
    # Write deployment script
    with open('deploy_package.py', 'w', encoding='utf-8') as f:
        f.write(script)
    
    print("\n✓ Created deploy_package.py")
    print("\nHow to use:")
    print("  1. Copy deploy_package.py to Raspberry Pi (USB drive, email, etc.)")
    print("  2. On Raspberry Pi, run: python3 deploy_package.py")
    print("  3. Follow the instructions shown")

if __name__ == '__main__':
    create_deployment_package()
