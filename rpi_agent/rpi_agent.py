"""
Raspberry Pi Agent - Main monitoring agent
Runs on Raspberry Pi to collect network traffic and system metrics
"""

import socket
import json
import time
import yaml
import logging
import argparse
from datetime import datetime
import threading
import queue

try:
    from scapy.all import sniff, IP, TCP, UDP
    SCAPY_AVAILABLE = True
except ImportError:
    SCAPY_AVAILABLE = False
    print("WARNING: scapy not available. Install with: pip install scapy")

from feature_extractor import FlowFeatureExtractor
from rpi_monitor import SSHMonitor, PortScanDetector, SystemMetricsCollector, DDoSDetector

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('RPiAgent')


class RaspberryPiAgent:
    """Main agent running on Raspberry Pi"""
    
    def __init__(self, config_path='config.yaml'):
        # Load configuration
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
            
        self.server_host = self.config['server']['host']
        self.server_port = self.config['server']['port']
        self.network_interface = self.config['raspberry_pi']['network_interface']
        self.monitoring_interval = self.config['raspberry_pi']['monitoring_interval']
        
        # Initialize components
        self.feature_extractor = FlowFeatureExtractor()
        self.ssh_monitor = SSHMonitor()
        self.port_scan_detector = PortScanDetector()
        self.system_metrics = SystemMetricsCollector()
        self.ddos_detector = DDoSDetector()
        
        # Data queue for sending to server
        self.data_queue = queue.Queue(maxsize=1000)
        
        # Connection
        self.socket = None
        self.running = False
        
    def connect_to_server(self):
        """Establish connection to laptop server"""
        max_retries = 5
        retry_delay = 5
        
        for attempt in range(max_retries):
            try:
                logger.info(f"Connecting to server {self.server_host}:{self.server_port}...")
                self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                self.socket.connect((self.server_host, self.server_port))
                logger.info("Connected to server successfully!")
                return True
            except Exception as e:
                logger.error(f"Connection attempt {attempt + 1} failed: {e}")
                if attempt < max_retries - 1:
                    time.sleep(retry_delay)
                else:
                    logger.error("Failed to connect to server after all retries")
                    return False
                    
    def packet_callback(self, packet):
        """Callback for each captured packet"""
        try:
            if IP in packet:
                # Extract packet information
                packet_info = {
                    'timestamp': time.time(),
                    'src_ip': packet[IP].src,
                    'dst_ip': packet[IP].dst,
                    'length': len(packet),
                    'protocol': packet[IP].proto,
                    'flags': {},
                    'direction': 'fwd',  # Simplified
                    'header_length': packet[IP].ihl * 4
                }
                
                # Extract TCP/UDP info
                if TCP in packet:
                    packet_info['src_port'] = packet[TCP].sport
                    packet_info['dst_port'] = packet[TCP].dport
                    packet_info['protocol'] = 'TCP'
                    
                    # TCP flags
                    flags = packet[TCP].flags
                    packet_info['flags'] = {
                        'SYN': bool(flags & 0x02),
                        'ACK': bool(flags & 0x10),
                        'PSH': bool(flags & 0x08),
                        'RST': bool(flags & 0x04),
                        'URG': bool(flags & 0x20),
                        'FIN': bool(flags & 0x01)
                    }
                    
                    # Port scan detection
                    self.port_scan_detector.add_connection(
                        packet_info['src_ip'],
                        packet_info['dst_port']
                    )
                    
                elif UDP in packet:
                    packet_info['src_port'] = packet[UDP].sport
                    packet_info['dst_port'] = packet[UDP].dport
                    packet_info['protocol'] = 'UDP'
                    
                # Add to feature extractor
                self.feature_extractor.add_packet(packet_info)
                
                # DDoS detection
                self.ddos_detector.add_packet(packet_info['src_ip'])
                
        except Exception as e:
            logger.error(f"Error processing packet: {e}")
            
    def start_packet_capture(self):
        """Start capturing network packets"""
        if not SCAPY_AVAILABLE:
            logger.error("Scapy not available. Cannot capture packets.")
            return
            
        logger.info(f"Starting packet capture on {self.network_interface}...")
        
        try:
            # Capture packets (this blocks)
            sniff(
                iface=self.network_interface,
                prn=self.packet_callback,
                store=False,
                stop_filter=lambda x: not self.running
            )
        except Exception as e:
            logger.error(f"Error in packet capture: {e}")
            
    def collect_and_send_data(self):
        """Periodically collect features and send to server"""
        while self.running:
            try:
                # Collect system metrics
                metrics = self.system_metrics.collect_metrics()
                
                # Extract flow features
                flow_features = self.feature_extractor.get_all_features()
                
                # Check for alerts
                alerts = []
                alerts.extend(self.ssh_monitor.check_brute_force())
                alerts.extend(self.port_scan_detector.check_port_scan())
                alerts.extend(self.system_metrics.check_anomalies())
                alerts.extend(self.ddos_detector.check_ddos())
                
                # Prepare data packet
                data_packet = {
                    'timestamp': time.time(),
                    'type': 'monitoring_data',
                    'system_metrics': metrics,
                    'flow_features': flow_features,
                    'alerts': alerts
                }
                
                # Add to queue
                try:
                    self.data_queue.put_nowait(data_packet)
                except queue.Full:
                    logger.warning("Data queue full, dropping packet")
                    
            except Exception as e:
                logger.error(f"Error collecting data: {e}")
                
            time.sleep(self.monitoring_interval)
            
    def send_data_to_server(self):
        """Send data from queue to server"""
        while self.running:
            try:
                # Get data from queue (with timeout)
                data_packet = self.data_queue.get(timeout=1)
                
                # Serialize and send
                json_data = json.dumps(data_packet)
                message = json_data.encode('utf-8')
                
                # Send length prefix
                length = len(message)
                self.socket.sendall(length.to_bytes(4, byteorder='big'))
                self.socket.sendall(message)
                
                logger.debug(f"Sent data packet: {len(data_packet.get('flow_features', []))} flows, {len(data_packet.get('alerts', []))} alerts")

                
            except queue.Empty:
                continue
            except Exception as e:
                logger.error(f"Error sending data: {e}")
                # Try to reconnect
                if not self.connect_to_server():
                    logger.error("Failed to reconnect. Stopping agent.")
                    self.running = False
                    
    def start(self):
        """Start the monitoring agent"""
        logger.info("Starting Raspberry Pi Monitoring Agent...")
        
        # Connect to server
        if not self.connect_to_server():
            logger.error("Cannot start without server connection")
            return
            
        self.running = True
        
        # Start threads
        threads = [
            threading.Thread(target=self.collect_and_send_data, daemon=True),
            threading.Thread(target=self.send_data_to_server, daemon=True)
        ]
        
        for thread in threads:
            thread.start()
            
        # Start packet capture (blocking)
        if SCAPY_AVAILABLE:
            self.start_packet_capture()
        else:
            logger.warning("Running without packet capture")
            # Just keep running
            try:
                while self.running:
                    time.sleep(1)
            except KeyboardInterrupt:
                pass
                
    def stop(self):
        """Stop the agent"""
        logger.info("Stopping agent...")
        self.running = False
        
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
                

def main():
    parser = argparse.ArgumentParser(description='Raspberry Pi Monitoring Agent')
    parser.add_argument('--config', default='config.yaml', help='Configuration file path')
    parser.add_argument('--server', help='Server host (overrides config)')
    parser.add_argument('--port', type=int, help='Server port (overrides config)')
    args = parser.parse_args()
    
    # Create agent
    agent = RaspberryPiAgent(args.config)
    
    # Override config if specified
    if args.server:
        agent.server_host = args.server
    if args.port:
        agent.server_port = args.port
        
    # Start agent
    try:
        agent.start()
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
    finally:
        agent.stop()
        

if __name__ == '__main__':
    main()
