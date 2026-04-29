"""
Deployment Script - Deploy agent to Raspberry Pi
"""

import paramiko
from scp import SCPClient
import os
import yaml
import logging
import argparse
import sys


sys.path.append(os.path.dirname(os.path.abspath(__file__)))

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('Deployer')


class RPiDeployer:
    """Deploy monitoring agent to Raspberry Pi"""
    
    def __init__(self, config_path='config.yaml'):
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
            
        self.host = self.config['raspberry_pi']['host']
        self.username = self.config['raspberry_pi']['username']
        self.password = self.config['raspberry_pi']['password']
        
        self.ssh = None
        self.scp = None
        
    def connect(self):
        """Connect to Raspberry Pi via SSH"""
        try:
            logger.info(f"Connecting to {self.host}...")
            self.ssh = paramiko.SSHClient()
            self.ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            self.ssh.connect(
                hostname=self.host,
                username=self.username,
                password=self.password,
                timeout=10
            )
            self.scp = SCPClient(self.ssh.get_transport())
            logger.info("Connected successfully!")
            return True
        except Exception as e:
            logger.error(f"Connection failed: {e}")
            return False
            
    def execute_command(self, command):
        """Execute command on Raspberry Pi"""
        try:
            stdin, stdout, stderr = self.ssh.exec_command(command)
            output = stdout.read().decode()
            error = stderr.read().decode()
            
            if output:
                logger.info(f"Output: {output}")
            if error:
                logger.warning(f"Error: {error}")
                
            return output, error
        except Exception as e:
            logger.error(f"Command execution failed: {e}")
            return None, str(e)
            
    def create_remote_directory(self):
        """Create directory on Raspberry Pi"""
        logger.info("Creating remote directory...")
        self.execute_command("mkdir -p ~/rpi_monitor")
        
    def upload_files(self):
        """Upload necessary files to Raspberry Pi"""
        logger.info("Uploading files...")
        
     
        files_to_upload = [
            'agent/rpi_agent.py',
            'agent/rpi_monitor.py',
            'agent/feature_extractor.py',
            'config.yaml', 
            'agent/requirements_rpi.txt'
        ]
        
        for local_path in files_to_upload:
            if os.path.exists(local_path):
                try:
                    filename = os.path.basename(local_path)
                    logger.info(f"Uploading {local_path} to ~/rpi_monitor/{filename}...")
                    self.scp.put(local_path, f'~/rpi_monitor/{filename}')
                except Exception as e:
                    logger.error(f"Failed to upload {local_path}: {e}")
            else:
                logger.warning(f"File not found: {local_path}")
                
    def install_dependencies(self):
        """Install Python dependencies on Raspberry Pi"""
        logger.info("Installing dependencies...")
        
        commands = [
            "cd ~/rpi_monitor",
            "python3 -m pip install --upgrade pip",
            "python3 -m pip install -r requirements_rpi.txt"
        ]
        
        for cmd in commands:
            logger.info(f"Running: {cmd}")
            self.execute_command(cmd)
            
    def start_agent(self, server_ip):
        """Start the monitoring agent"""
        logger.info("Starting monitoring agent...")
        
        # Update config with server IP
        logger.info(f"Configuring server IP: {server_ip}")
        
        # Start agent in background
        command = f"cd ~/rpi_monitor && nohup sudo python3 rpi_agent.py --server {server_ip} > agent.log 2>&1 &"
        logger.info(f"Running: {command}")
        self.execute_command(command)
        
        logger.info("Agent started! Check ~/rpi_monitor/agent.log for output")
        
    def stop_agent(self):
        """Stop the monitoring agent"""
        logger.info("Stopping agent...")
        self.execute_command("sudo pkill -f rpi_agent.py")
        
    def check_status(self):
        """Check if agent is running"""
        logger.info("Checking agent status...")
        output, _ = self.execute_command("ps aux | grep rpi_agent.py | grep -v grep")
        
        if output:
            logger.info("Agent is running:")
            logger.info(output)
        else:
            logger.info("Agent is not running")
            
    def deploy(self, server_ip, start=True):
        """Full deployment process"""
        if not self.connect():
            return False
            
        try:
            self.create_remote_directory()
            self.upload_files()
            self.install_dependencies()
            
            if start:
                self.start_agent(server_ip)
                
            logger.info("Deployment complete!")
            return True
            
        except Exception as e:
            logger.error(f"Deployment failed: {e}")
            return False
        finally:
            self.cleanup()
            
    def cleanup(self):
        """Close connections"""
        if self.scp:
            self.scp.close()
        if self.ssh:
            self.ssh.close()


def main():
    parser = argparse.ArgumentParser(description='Deploy monitoring agent to Raspberry Pi')
    parser.add_argument('--server-ip', required=True, help='IP address of laptop server')
    parser.add_argument('--config', default='config.yaml', help='Configuration file')
    parser.add_argument('--no-start', action='store_true', help='Do not start agent after deployment')
    parser.add_argument('--stop', action='store_true', help='Stop running agent')
    parser.add_argument('--status', action='store_true', help='Check agent status')
    
    args = parser.parse_args()
    
    deployer = RPiDeployer(args.config)
    
    if args.status:
        if deployer.connect():
            deployer.check_status()
            deployer.cleanup()
    elif args.stop:
        if deployer.connect():
            deployer.stop_agent()
            deployer.cleanup()
    else:
        deployer.deploy(args.server_ip, start=not args.no_start)


if __name__ == '__main__':
    main()
